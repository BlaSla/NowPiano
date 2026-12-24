# _v4_clean_pc_omr_fix
import os as _os, sys as _sys, subprocess as _sp
_os.environ.setdefault("HF_HUB_VERBOSITY", "error")

_app_bases = [
    getattr(_sys, "_MEIPASS", ""),
    _os.path.dirname(_os.path.abspath(__file__)),
    _os.path.dirname(_sys.executable),
    _os.path.join(_os.path.dirname(_sys.executable), "_internal"),
]
for _b in _app_bases:
    if _b and _os.path.isdir(_b):
        if _b not in _sys.path:
            _sys.path.insert(0, _b)
        for _sub in ("tools", os.path.join("tools", "poppler", "bin"), os.path.join("tools", "poppler", "Library", "bin"), os.path.join("tools", "fluidsynth", "bin")):
            _p = _os.path.join(_b, _sub)
            if _os.path.isdir(_p):
                _os.environ["PATH"] = _p + _os.pathsep + _os.environ.get("PATH", "")

# If OMR tries to spawn external python.exe (missing on clean PCs), run the script/module in-process
_orig_popen_v4 = _sp.Popen
class _CleanPcPopen(_orig_popen_v4):
    def __init__(self, args, *a, **kw):
        if isinstance(args, (list, tuple)) and len(args) >= 2:
            exe = str(args[0]).lower()
            if exe.endswith(("python.exe", "pythonw.exe")) and not _os.path.exists(str(args[0])):
                # Run target python command via embedded python thread/subprocess shim
                import threading
                cmd_args = [str(x) for x in args[1:]]
                class _DummyProc:
                    returncode = 0
                    stdout = None
                    stderr = None
                    def communicate(self, *ca, **ckw): return (b"", b"")
                    def wait(self, *wa, **wkw): return 0
                    def poll(self): return 0
                def _run_in_proc():
                    import runpy
                    old_argv = list(_sys.argv)
                    try:
                        if cmd_args[0] == "-m" and len(cmd_args) >= 2:
                            _sys.argv = cmd_args[1:]
                            runpy.run_module(cmd_args[1], run_name="__main__", alter_sys=True)
                        elif _os.path.isfile(cmd_args[0]):
                            _sys.argv = cmd_args
                            runpy.run_path(cmd_args[0], run_name="__main__")
                    except SystemExit:
                        pass
                    except Exception:
                        pass
                    finally:
                        _sys.argv = old_argv
                t = threading.Thread(target=_run_in_proc, daemon=True)
                t.start()
                t.join(timeout=120)
                self._dummy = _DummyProc()
                return
        if hasattr(_sp, "CREATE_NO_WINDOW"):
            kw.setdefault("creationflags", 0)
            kw["creationflags"] |= _sp.CREATE_NO_WINDOW
        super().__init__(args, *a, **kw)
    def communicate(self, *a, **kw):
        if hasattr(self, "_dummy"): return self._dummy.communicate(*a, **kw)
        return super().communicate(*a, **kw)
    def wait(self, *a, **kw):
        if hasattr(self, "_dummy"): return self._dummy.wait(*a, **kw)
        return super().wait(*a, **kw)
    def poll(self):
        if hasattr(self, "_dummy"): return self._dummy.poll()
        return super().poll()
_sp.Popen = _CleanPcPopen
# _v4_tools_syspath_fix
import os as _os, sys as _sys
for _base in (
    getattr(_sys, "_MEIPASS", ""),
    _os.path.dirname(_os.path.abspath(__file__)),
    _os.path.dirname(_sys.executable),
    _os.path.join(_os.path.dirname(_sys.executable), "_internal"),
):
    if _base and _os.path.isdir(_os.path.join(_base, "tools")) and _base not in _sys.path:
        _sys.path.insert(0, _base)
# _v4_poppler_and_taskbar_patched
try:
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("BlaSla.NowPiano.App.4.1")
except Exception:
    pass

import os, sys, subprocess as _sp
if hasattr(_sp, "CREATE_NO_WINDOW"):
    _orig_popen = _sp.Popen
    class _SilentPopen(_orig_popen):
        def __init__(self, *args, **kwargs):
            kwargs.setdefault("creationflags", 0)
            kwargs["creationflags"] |= _sp.CREATE_NO_WINDOW
            super().__init__(*args, **kwargs)
    _sp.Popen = _SilentPopen

_meipass = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
for _p in (_meipass, os.path.dirname(sys.executable), os.path.join(os.path.dirname(sys.executable), "_internal")):
    if _p and os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

try:
    _poppler_bin = None
    for _r in (_meipass, os.path.dirname(os.path.abspath(__file__)), os.path.dirname(sys.executable), os.path.join(os.path.dirname(sys.executable), "_internal")):
        if not _r or not os.path.isdir(_r):
            continue
        for _sub in (
            os.path.join("tools", "poppler", "Library", "bin"),
            os.path.join("tools", "poppler", "bin"),
            os.path.join("poppler", "Library", "bin"),
            os.path.join("poppler", "bin"),
        ):
            _cand = os.path.join(_r, _sub)
            if os.path.isfile(os.path.join(_cand, "pdfinfo.exe")):
                _poppler_bin = _cand
                break
        if _poppler_bin:
            break
    if _poppler_bin:
        os.environ["PATH"] = _poppler_bin + os.pathsep + os.environ.get("PATH", "")
        import pdf2image
        _orig_cfp = pdf2image.convert_from_path
        _orig_pifp = pdf2image.pdfinfo_from_path
        def _v4_cfp(*a, **kw):
            kw.setdefault("poppler_path", _poppler_bin)
            return _orig_cfp(*a, **kw)
        def _v4_pifp(*a, **kw):
            kw.setdefault("poppler_path", _poppler_bin)
            return _orig_pifp(*a, **kw)
        pdf2image.convert_from_path = _v4_cfp
        pdf2image.pdfinfo_from_path = _v4_pifp
except Exception:
    pass
import os, sys
if getattr(sys, "frozen", False):
    _meipass = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    for _d in (_meipass, os.path.join(_meipass, "PyQt6", "Qt6", "bin"), os.path.join(_meipass, "PyQt6")):
        if os.path.isdir(_d):
            os.environ["PATH"] = _d + os.pathsep + os.environ.get("PATH", "")
            try: os.add_dll_directory(_d)
            except Exception: pass
import mido, rtmidi
mido.set_backend('mido.backends.rtmidi')
import os, sys, runpy, shutil, tempfile
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"

for _s in ("stdout", "stderr"):
    _stream = getattr(sys, _s, None)
    if _stream is not None and hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    elif _stream is None:
        setattr(sys, _s, open(os.devnull, "w", encoding="utf-8", errors="replace"))

BASE_DIR = Path(__file__).resolve().parent
APP_DIR = BASE_DIR / "app"

if "--run-homr" in sys.argv:
    sys.argv.remove("--run-homr")
    from homr.main import main as _hm
    sys.exit(_hm())

sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(APP_DIR))

import qt_audio
_pub_omr = os.path.join(os.environ.get("PUBLIC") or r"C:\Users\Public", "NowPiano_OMR")
os.makedirs(_pub_omr, exist_ok=True)
qt_audio.OMR_OUTPUT_DIR = _pub_omr
os.chdir(str(BASE_DIR))
if not getattr(sys, 'frozen', False): sys.argv[0] = str(Path(__file__).resolve())

def _ascii_omr_wrap(fn):
    def _wrapped(path, *a, **kw):
        try:
            p_str = str(path)
            if p_str and os.path.isfile(p_str) and not p_str.isascii():
                ext = os.path.splitext(p_str)[1] or ".pdf"
                safe_p = os.path.join(_pub_omr, f"input_omr_{abs(hash(p_str)) % 1000000}{ext}")
                shutil.copy2(p_str, safe_p)
                return fn(safe_p, *a, **kw)
        except Exception:
            pass
        return fn(path, *a, **kw)
    return _wrapped

for _fn_name in ("run_omr", "recognize_score", "image_to_musicxml", "pdf_to_musicxml", "omr_to_musicxml"):
    if hasattr(qt_audio, _fn_name) and callable(getattr(qt_audio, _fn_name)):
        setattr(qt_audio, _fn_name, _ascii_omr_wrap(getattr(qt_audio, _fn_name)))

_orig_export_midi = qt_audio.export_midi

def _robust_export_midi(mxl_path: str, out_path: str, bpm=None) -> bool:
    if not out_path.lower().endswith((".mid", ".midi")):
        out_path += ".mid"
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    try:
        fd, tmp_mid = tempfile.mkstemp(suffix=".mid", prefix="np_exp_")
        os.close(fd)
        if _orig_export_midi(mxl_path, tmp_mid, bpm=bpm) and os.path.exists(tmp_mid) and os.path.getsize(tmp_mid) > 0:
            shutil.copy2(tmp_mid, out_path)
            os.remove(tmp_mid)
            return True
    except Exception:
        pass

    try:
        import mido
        parsed = qt_audio.musicxml_to_events(mxl_path)
        events = parsed[0] if isinstance(parsed, tuple) else parsed
        if not events:
            return False
        tempo_bpm = float(bpm) if (bpm and 20.0 < float(bpm) < 400.0) else 120.0
        tpb = 480
        tempo_us = mido.bpm2tempo(tempo_bpm)

        mid = mido.MidiFile(ticks_per_beat=tpb)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=tempo_us, time=0))

        raw_msgs = []
        for ev in events:
            note = max(0, min(127, int(getattr(ev, "midi", 60))))
            vel = max(1, min(127, int(getattr(ev, "velocity", 85))))
            ch = 0 if getattr(ev, "hand", "right") == "right" else 1
            t_on = max(0.0, float(getattr(ev, "start", 0.0)))
            dur = max(0.05, float(getattr(ev, "duration", 0.25)))
            tick_on = int(round(mido.second2tick(t_on, tpb, tempo_us)))
            tick_off = int(round(mido.second2tick(t_on + dur, tpb, tempo_us)))
            if tick_off <= tick_on:
                tick_off = tick_on + 10
            raw_msgs.append((tick_on, 1, note, vel, ch))
            raw_msgs.append((tick_off, 0, note, 0, ch))

        raw_msgs.sort(key=lambda x: (x[0], x[1]))
        last_tick = 0
        for tk, is_on, note, vel, ch in raw_msgs:
            delta = max(0, tk - last_tick)
            last_tick = tk
            if is_on:
                tr.append(mido.Message("note_on", note=note, velocity=vel, channel=ch, time=delta))
            else:
                tr.append(mido.Message("note_off", note=note, velocity=0, channel=ch, time=delta))
        tr.append(mido.MetaMessage("end_of_track", time=0))

        fd2, tmp_mid2 = tempfile.mkstemp(suffix=".mid", prefix="np_mido_")
        os.close(fd2)
        mid.save(tmp_mid2)
        shutil.copy2(tmp_mid2, out_path)
        os.remove(tmp_mid2)
        return True
    except Exception as e:
        print("[midi] fallback export error:", e)
        return False

qt_audio.export_midi = _robust_export_midi


def _safe_ascii_copy(path):
    try:
        s = str(path)
        if s and os.path.isfile(s) and (not s.isascii() or ' ' in s or '(' in s):
            ext = os.path.splitext(s)[1] or '.pdf'
            dst = os.path.join(_pub_omr, f'doc_{abs(hash(s)) % 1000000}{ext}')
            shutil.copy2(s, dst)
            return dst
    except Exception:
        pass
    return path

for _fn in ('run_homr', 'run_homr_image'):
    if hasattr(qt_audio, _fn):
        _orig_f = getattr(qt_audio, _fn)
        def _mk_wrap(f):
            def _w(path, *a, **kw):
                return f(_safe_ascii_copy(path), *a, **kw)
            return _w
        setattr(qt_audio, _fn, _mk_wrap(_orig_f))


import subprocess, glob

def _v3_clean_ascii_copy(src_path, default_ext='.pdf'):
    s = str(src_path)
    ext = os.path.splitext(s)[1] or default_ext
    dst = os.path.join(_pub_omr, f'in_{abs(hash(s)) % 999999}{ext}')
    shutil.copy2(s, dst)
    return dst

def _v3_render_pdf_pages(pdf_path, out_dir):
    pngs = []
    try:
        import fitz
        doc = fitz.open(pdf_path)
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=200)
            out_png = os.path.join(out_dir, f'page_{i+1:03d}.png')
            pix.save(out_png)
            pngs.append(out_png)
        doc.close()
        if pngs:
            return pngs
    except Exception as e:
        print('[homr-pdf] fitz:', e)
    pdftoppm = shutil.which('pdftoppm') or os.path.join(str(BASE_DIR), 'tools', 'poppler', 'bin', 'pdftoppm.exe')
    if os.path.exists(pdftoppm):
        prefix = os.path.join(out_dir, 'page')
        subprocess.run([pdftoppm, '-png', '-r', '200', pdf_path, prefix], check=False)
        pngs = sorted(glob.glob(os.path.join(out_dir, 'page*.png')))
    return pngs

def _v3_run_homr_image(img_path, *a, **kw):
    safe_img = _v3_clean_ascii_copy(img_path, '.png')
    work_dir = os.path.join(_pub_omr, f'homr_out_{abs(hash(safe_img)) % 999999}')
    os.makedirs(work_dir, exist_ok=True)
    local_img = os.path.join(work_dir, os.path.basename(safe_img))
    shutil.copy2(safe_img, local_img)
    old_cwd = os.getcwd()
    old_argv = list(sys.argv)
    try:
        os.chdir(work_dir)
        sys.argv = [sys.executable, local_img]
        import homr.main as _hm
        if hasattr(_hm, 'main'):
            _hm.main()
        elif hasattr(_hm, 'cli'):
            _hm.cli()
    except SystemExit:
        pass
    finally:
        sys.argv = old_argv
        try: os.chdir(old_cwd)
        except Exception: pass
    mxl_files = sorted(glob.glob(os.path.join(work_dir, '*.musicxml')) + glob.glob(os.path.join(work_dir, '*.mxl')) + glob.glob(os.path.join(work_dir, '*.xml')))
    if not mxl_files:
        raise RuntimeError('HOMR не создал MusicXML')
    return next(iter(mxl_files))
def _v3_run_homr_pdf(pdf_path, *a, **kw):
    safe_pdf = _v3_clean_ascii_copy(pdf_path, '.pdf')
    work_dir = os.path.join(_pub_omr, f'pdf_pages_{abs(hash(safe_pdf)) % 999999}')
    os.makedirs(work_dir, exist_ok=True)
    pngs = _v3_render_pdf_pages(safe_pdf, work_dir)
    if not pngs:
        raise RuntimeError('Не удалось отрендерить страницы PDF в PNG')
    mxl_list = []
    for pg in pngs:
        mxl_list.append(_v3_run_homr_image(pg))
    return next(iter(mxl_list)) if mxl_list else None

qt_audio.run_homr_image = _v3_run_homr_image
qt_audio.run_homr = _v3_run_homr_pdf

import ui_themes
ui_themes.hook_qmainwindow()
import v3_clear_btn
v3_clear_btn.hook_clear_button()


from PyQt6.QtCore import QTimer as _OnceTimer
from PyQt6.QtWidgets import QMenuBar as _OnceMB, QPushButton as _OncePB

_orig_mb_clear_once = _OnceMB.clear
def _v3_mb_clear_once(self, *a, **kw):
    _orig_mb_clear_once(self, *a, **kw)
    win = self.window()
    if win is not None:
        def _reattach_once():
            try:
                import v3_clear_btn
                if not any(getattr(b, "_v3_is_clear_btn", False) for b in win.findChildren(_OncePB)):
                    win._v3_clear_attached = False
                    v3_clear_btn._attach_clear_button(win)
            except Exception:
                pass
            try:
                import academy_mode
                p = getattr(win, "_academy_panel", None)
                if p is not None:
                    academy_mode._ensure_academy_menu(win, p)
            except Exception:
                pass
            try:
                import v3_music_school
                v3_music_school.attach_music_school(win)
            except Exception:
                pass
        _OnceTimer.singleShot(80, _reattach_once)

_OnceMB.clear = _v3_mb_clear_once
import os as _os_r, sys as _sys_r, subprocess as _sub_r
_orig_execv = _os_r.execv
def _v3_execv(path, args):
    new_args = [str(Path(__file__).resolve()) if "piano_qt.pyc" in str(a) else a for a in args]
    return _orig_execv(path, new_args)
_os_r.execv = _v3_execv

_orig_popen = _sub_r.Popen
class _V3Popen(_orig_popen):
    def __init__(self, args, *a, **kw):
        if isinstance(args, (list, tuple)):
            args = [str(Path(__file__).resolve()) if "piano_qt.pyc" in str(x) else x for x in args]
        if _os_r.name == "nt":
            kw["creationflags"] = int(kw.get("creationflags", 0)) | 0x08000000
            if kw.get("startupinfo") is None:
                si = _sub_r.STARTUPINFO()
                si.dwFlags |= _sub_r.STARTF_USESHOWWINDOW
                si.wShowWindow = 0
                kw["startupinfo"] = si
        super().__init__(args, *a, **kw)
_sub_r.Popen = _V3Popen
import os as _os_r, sys as _sys_r
from PyQt6.QtCore import QProcess as _QP_r

import subprocess as _sub_safe
_orig_execl = _os_r.execl
def _v3_execl(path, *args):
    new_args = [str(Path(__file__).resolve()) if "piano_qt.pyc" in str(a) else a for a in args]
    try:
        cmd = [path] + list(new_args[1:]) if len(new_args) > 1 else [path]
        _sub_safe.Popen(cmd, cwd=str(BASE_DIR), close_fds=True)
    except Exception:
        pass
    _os_r._exit(0)
_os_r.execl = _v3_execl

_orig_qp_sd = _QP_r.startDetached
@staticmethod
def _v3_qp_sd(*args, **kwargs):
    if args and len(args) >= 2 and isinstance(args[1], (list, tuple)):
        a_list = list(args)
        a_list[1] = [str(Path(__file__).resolve()) if "piano_qt.pyc" in str(x) else x for x in a_list[1]]
        return _orig_qp_sd(*a_list, **kwargs)
    return _orig_qp_sd(*args, **kwargs)
_QP_r.startDetached = _v3_qp_sd

try:
    import v4_pianoroll_polish
    v4_pianoroll_polish.install_pianoroll_polish()
except Exception:
    pass
runpy.run_path(str(APP_DIR / "piano_qt.pyc"), run_name="__main__")





try:
    import os, sys
    from PyQt6.QtGui import QIcon
    from PyQt6.QtWidgets import QApplication
    _base_ico = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    _p_ico = os.path.join(_base_ico, "nowpiano_v41.ico")
    if not os.path.exists(_p_ico):
        _p_ico = os.path.join(os.path.dirname(sys.executable), "nowpiano_v41.ico")
    if os.path.exists(_p_ico) and QApplication.instance() is not None:
        QApplication.instance().setWindowIcon(QIcon(_p_ico))
except Exception:
    pass
