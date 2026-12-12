import os
from PIL import Image, ImageOps, ImageStat

def _prepare_hd_sheet(img_path: str) -> str:
    try:
        if not img_path or not os.path.isfile(str(img_path)):
            return img_path
        ext = os.path.splitext(str(img_path)).__getitem__(1).lower()
        if ext not in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"):
            return img_path
        with Image.open(img_path) as raw_im:
            # Накладываем прозрачный PNG (RGBA / LA / P+transparency) на чисто-белый холст, чтобы прозрачный фон не превращался в чёрный!
            rgba = raw_im.convert("RGBA")
            white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            im = Image.alpha_composite(white_bg, rgba).convert("L")

            mean_val = ImageStat.Stat(im).mean.__getitem__(0)
            if mean_val < 110.0:
                im = ImageOps.invert(im)

            w, h = im.size
            if w < 1500:
                scale = max(1.5, min(2.6, 1800.0 / float(max(1, w))))
                im = im.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)

            im = ImageOps.expand(im, border=120, fill=255)
            out_dir = os.path.join(os.environ.get("PUBLIC") or r"C:\Users\Public", "NowPiano_OMR")
            os.makedirs(out_dir, exist_ok=True)
            base = os.path.splitext(os.path.basename(str(img_path))).__getitem__(0)
            out_png = os.path.join(out_dir, f"{base}_whitebg.png")
            im.save(out_png, "PNG", dpi=(220, 220))
            return out_png
    except Exception:
        return img_path

def hook_omr_upscaler():
    try:
        import qt_audio
    except Exception:
        return
    if getattr(qt_audio, "_v3_omr_hd_hooked", False):
        return
    qt_audio._v3_omr_hd_hooked = True

    if hasattr(qt_audio, "_image_to_pdf") and callable(qt_audio._image_to_pdf):
        _orig_i2p = qt_audio._image_to_pdf
        def _hd_image_to_pdf(img_path, *a, **kw):
            return _orig_i2p(_prepare_hd_sheet(img_path), *a, **kw)
        qt_audio._image_to_pdf = _hd_image_to_pdf

    if hasattr(qt_audio, "run_homr_image") and callable(qt_audio.run_homr_image):
        _orig_homr_img = qt_audio.run_homr_image
        def _hd_run_homr_image(img_path, *a, **kw):
            return _orig_homr_img(_prepare_hd_sheet(img_path), *a, **kw)
        qt_audio.run_homr_image = _hd_run_homr_image
