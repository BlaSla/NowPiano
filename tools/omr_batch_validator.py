import os, sys, glob, json, zipfile, subprocess, copy
import numpy as np
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageOps, ImageStat

AUDIVERIS_EXE = r"C:\NowPiano_Release_5\legacy_v32\dist\NowPianoV3\_internal\tools\audiveris\Audiveris.exe"
HOMR_EXE = r"C:\Users\blazh\AppData\Local\Programs\Python\Python311\Scripts\homr.exe"
POPPLER_BIN = r"C:\NowPiano_Release_5\legacy_v32\tools\poppler\Library\bin"

TYPE_QUARTERS = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125, "64th": 0.0625}

def split_spread_if_needed(img_path: str, work_dir: str) -> list[str]:
    ext = Path(img_path).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"): return [img_path]
    with Image.open(img_path) as raw_im:
        w, h = raw_im.size
        if w <= h * 1.15: return [img_path]
        os.makedirs(work_dir, exist_ok=True)
        arr = np.asarray(raw_im.convert("L"))
        c1, c2 = int(w * 0.44), int(w * 0.56)
        split_x = c1 + int(np.argmax((arr[:, c1:c2] > 230).sum(axis=0)))
        stem = Path(img_path).stem
        p1 = os.path.join(work_dir, f"{stem}_page1_left.png")
        p2 = os.path.join(work_dir, f"{stem}_page2_right.png")
        raw_im.crop((0, 0, split_x, h)).save(p1, "PNG")
        raw_im.crop((split_x, 0, w, h)).save(p2, "PNG")
        return [p1, p2]

def prepare_image(img_path: str, work_dir: str) -> str:
    ext = Path(img_path).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"): return img_path
    os.makedirs(work_dir, exist_ok=True)
    with Image.open(img_path) as raw_im:
        rgba = raw_im.convert("RGBA")
        white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        im = Image.alpha_composite(white_bg, rgba).convert("L")
        if ImageStat.Stat(im).mean[0] < 110.0: im = ImageOps.invert(im)
        w, h = im.size
        if w < 1500:
            scale = max(1.5, min(2.6, 1800.0 / float(max(1, w))))
            im = im.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)
        im = ImageOps.expand(im, border=120, fill=255)
        out_png = os.path.join(work_dir, f"{Path(img_path).stem}_prepared.png")
        im.save(out_png, "PNG", dpi=(220, 220))
        return out_png

def load_musicxml_root(path: str) -> ET.Element:
    p = str(path)
    if p.lower().endswith(".mxl"):
        with zipfile.ZipFile(p, "r") as z:
            xml_files = [n for n in z.namelist() if n.endswith(".xml") and not n.startswith("META-INF")]
            if not xml_files: raise ValueError(f"No score XML in {p}")
            return ET.fromstring(z.read(xml_files[0]))
    return ET.parse(p).getroot()

def normalize_xml_durations(xml_path: str, out_path: str) -> str:
    root = load_musicxml_root(xml_path)
    for part in root.findall(".//part"):
        div = 12
        for m in part.findall("measure"):
            d_el = m.find(".//attributes/divisions")
            if d_el is not None and d_el.text: div = int(d_el.text)
            staff_notes = {}
            attrs = [el for el in m if el.tag not in ("note", "backup", "forward")]
            for el in m:
                if el.tag == "note":
                    t_txt = el.findtext("type")
                    if t_txt in TYPE_QUARTERS and el.find("time-modification") is None:
                        q = TYPE_QUARTERS[t_txt]
                        dots = len(el.findall("dot"))
                        if dots == 1: q *= 1.5
                        elif dots == 2: q *= 1.75
                        dur_el = el.find("duration")
                        if dur_el is not None:
                            dur_el.text = str(max(1, int(round(q * div))))
                    st = el.findtext("staff") or "1"
                    staff_notes.setdefault(st, []).append(el)
            for child in list(m): m.remove(child)
            for a in attrs: m.append(a)
            st_keys = sorted(staff_notes.keys())
            for idx, st in enumerate(st_keys):
                st_dur = 0
                for n in staff_notes[st]:
                    m.append(n)
                    if n.find("chord") is None and n.find("grace") is None:
                        st_dur += int(n.findtext("duration") or 0)
                if idx < len(st_keys) - 1 and st_dur > 0:
                    bk = ET.Element("backup")
                    d_bk = ET.SubElement(bk, "duration")
                    d_bk.text = str(st_dur)
                    m.append(bk)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    ET.ElementTree(root).write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path

def merge_musicxml_pages(xml_paths: list[str], out_xml: str) -> str:
    base_root = load_musicxml_root(xml_paths[0])
    base_part = base_root.find(".//part")
    measure_idx = len(base_part.findall("measure"))
    for extra_path in xml_paths[1:]:
        extra_part = load_musicxml_root(extra_path).find(".//part")
        if extra_part is None: continue
        for i, m in enumerate(extra_part.findall("measure")):
            measure_idx += 1
            m_copy = copy.deepcopy(m)
            m_copy.set("number", str(measure_idx))
            if i == 0 and m_copy.find("print") is None:
                m_copy.insert(0, ET.Element("print", {"new-page": "yes"}))
            base_part.append(m_copy)
    os.makedirs(os.path.dirname(out_xml), exist_ok=True)
    ET.ElementTree(base_root).write(out_xml, encoding="utf-8", xml_declaration=True)
    return out_xml

def validate_rhythm(xml_paths: list[str]) -> dict:
    anomalies, total_measures, total_notes = [], 0, 0
    for page_idx, path in enumerate(xml_paths, 1):
        parts = load_musicxml_root(path).findall(".//part")
        if not parts: continue
        div, beats, beat_type = 1, 4, 4
        for m in parts[0].findall("measure"):
            total_measures += 1
            m_num = m.get("number") or str(total_measures)
            d_el = m.find(".//attributes/divisions")
            if d_el is not None and d_el.text: div = int(d_el.text)
            t_el = m.find(".//attributes/time")
            if t_el is not None:
                b_txt, bt_txt = t_el.findtext("beats"), t_el.findtext("beat-type")
                if b_txt and bt_txt: beats, beat_type = int(b_txt), int(bt_txt)
            expected_q = beats * (4.0 / beat_type)
            staff_durs = {}
            for el in m:
                if el.tag == "note":
                    if el.find("rest") is None: total_notes += 1
                    if el.find("chord") is not None or el.find("grace") is not None: continue
                    st = el.findtext("staff") or "1"
                    staff_durs[st] = staff_durs.get(st, 0) + int(el.findtext("duration") or 0)
            for st, raw_dur in sorted(staff_durs.items()):
                actual_q = round(raw_dur / max(1, div), 4)
                if abs(actual_q - expected_q) > 0.01:
                    anomalies.append({"file": os.path.basename(path), "page": page_idx, "measure": m_num, "global_measure": total_measures, "staff": st, "expected_quarters": expected_q, "actual_quarters": actual_q})
    return {"files": [os.path.basename(p) for p in xml_paths], "total_measures": total_measures, "total_notes": total_notes, "anomalies_count": len(anomalies), "anomalies": anomalies}

def run_audiveris_batch(input_path: str, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    subprocess.run([AUDIVERIS_EXE, "-batch", "-export", "-output", out_dir, input_path], check=True)
    mxl_path = os.path.join(out_dir, f"{Path(input_path).stem}.mxl")
    if not os.path.isfile(mxl_path): raise FileNotFoundError(mxl_path)
    return mxl_path

def recognize_sheet(input_path: str, out_dir: str, max_anomalies: int = 2) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    ext = Path(input_path).suffix.lower()
    if ext == ".pdf":
        page_sources = [input_path]
    else:
        split_pages = split_spread_if_needed(input_path, os.path.join(out_dir, "pages"))
        page_sources = [prepare_image(p, os.path.join(out_dir, "prepared")) for p in split_pages]
    aud_files, aud_ok, aud_report = [], True, None
    try:
        for p in page_sources:
            aud_files.append(run_audiveris_batch(p, os.path.join(out_dir, "audiveris")))
        aud_out = aud_files[0] if len(aud_files) == 1 else merge_musicxml_pages(aud_files, os.path.join(out_dir, "audiveris", f"{Path(input_path).stem}_audiveris_merged.musicxml"))
        aud_report = validate_rhythm([aud_out])
        if aud_report["total_notes"] > 0 and aud_report["anomalies_count"] <= max_anomalies:
            return {"engine": "audiveris", "output_file": aud_out, "pages_detected": len(page_sources), "fallback_used": False, "validation": aud_report}
    except Exception as e:
        aud_report = {"error": str(e)}
        aud_ok = False
    homr_dir = os.path.join(out_dir, "homr")
    os.makedirs(homr_dir, exist_ok=True)
    homr_imgs = []
    if ext == ".pdf":
        from pdf2image import convert_from_path
        for i, p in enumerate(convert_from_path(input_path, dpi=300, poppler_path=POPPLER_BIN), 1):
            png_p = os.path.join(homr_dir, f"page_{i}.png")
            p.save(png_p, "PNG")
            homr_imgs.append(png_p)
    else:
        homr_imgs = page_sources
    homr_xmls = []
    for img in homr_imgs:
        subprocess.run([HOMR_EXE, img], check=True)
        xml_p = str(Path(img).with_suffix(".musicxml"))
        if os.path.isfile(xml_p): homr_xmls.append(xml_p)
    if not homr_xmls: raise RuntimeError("HOMR produced no musicxml")
    raw_merged = homr_xmls[0] if len(homr_xmls) == 1 else merge_musicxml_pages(homr_xmls, os.path.join(homr_dir, f"{Path(input_path).stem}_homr_raw.musicxml"))
    homr_out = normalize_xml_durations(raw_merged, os.path.join(homr_dir, f"{Path(input_path).stem}_homr_fixed.musicxml"))
    homr_report = validate_rhythm([homr_out])
    if aud_ok and aud_files and isinstance(aud_report, dict) and aud_report.get("total_notes", 0) > 0 and aud_report["anomalies_count"] <= homr_report["anomalies_count"]:
        return {"engine": "audiveris", "output_file": aud_out, "pages_detected": len(page_sources), "fallback_used": True, "validation": aud_report, "homr_validation": homr_report}
    return {"engine": "homr", "output_file": homr_out, "pages_detected": len(page_sources), "fallback_used": True, "validation": homr_report, "audiveris_validation": aud_report}

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else r"C:\NowPiano_Release_5\logs\omr_printed_test_20261211\input\Numb.pdf"
    out = sys.argv[2] if len(sys.argv) > 2 else r"C:\NowPiano_Release_5\logs\omr_printed_test_20261211\pipeline_test"
    print(json.dumps(recognize_sheet(target, out), ensure_ascii=False, indent=2))
