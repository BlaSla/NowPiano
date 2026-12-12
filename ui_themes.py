from PyQt6.QtCore import QSettings, QTimer
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMainWindow, QMenuBar, QLabel, QWidget

IOS_QSS = (
    "QMainWindow,QWidget{background:#F2F2F7;color:#1C1C1E;font-family:'Segoe UI';}"
    "QMenuBar{background:#FFF;border-bottom:1px solid #E5E5EA;padding:3px;}"
    "QMenuBar::item{padding:5px 10px;border-radius:8px;}"
    "QMenuBar::item:selected{background:#E5E5EA;}"
    "QMenu{background:#FFF;border:1px solid #D1D1D6;border-radius:10px;padding:4px;}"
    "QMenu::item{padding:6px 20px;border-radius:6px;}"
    "QMenu::item:selected{background:#007AFF;color:#FFF;}"
    "QToolBar{background:#F8F8FC;border-bottom:1px solid #E5E5EA;spacing:8px;padding:6px 12px;}"
    "QToolButton,QPushButton{background:#FFF;color:#1C1C1E;border:1px solid #D1D1D6;"
    "border-radius:12px;padding:6px 14px;font-weight:600;}"
    "QToolButton:hover,QPushButton:hover{background:#F2F2F7;border-color:#007AFF;}"
    "QToolButton:checked,QPushButton:checked{background:#007AFF;color:#FFF;border-color:#007AFF;}"
    "QSpinBox,QComboBox{background:#FFF;border:1px solid #D1D1D6;border-radius:9px;padding:4px 8px;}"
    "QSlider::groove:horizontal{height:4px;background:#D1D1D6;border-radius:2px;}"
    "QSlider::sub-page:horizontal{background:#007AFF;border-radius:2px;}"
    "QSlider::handle:horizontal{background:#FFF;border:1px solid #C7C7CC;width:18px;height:18px;margin:-7px 0;border-radius:9px;}"
    "QStatusBar{background:#F8F8FC;color:#636366;border-top:1px solid #E5E5EA;}"
)

DARK_QSS = (
    "QMainWindow{background-color:#FFFFFF;color:#1C1C1E;font-family:'Segoe UI';}"
    "QDialog{background-color:#11141C;color:#F1F5F9;font-family:'Segoe UI';}"
    "QMenuBar{background-color:#181C26;color:#F1F5F9;border-bottom:1px solid #2D3548;padding:3px;}"
    "QMenuBar::item{background:transparent;color:#F1F5F9;padding:5px 10px;border-radius:8px;}"
    "QMenuBar::item:selected{background-color:#262D3D;color:#FFFFFF;}"
    "QMenu{background-color:#1E2433;color:#F1F5F9;border:1px solid #475569;border-radius:10px;padding:6px;}"
    "QMenu::item{background-color:transparent;color:#F1F5F9;padding:7px 26px 7px 28px;border-radius:6px;}"
    "QMenu::item:selected{background-color:#0284C7;color:#FFFFFF;}"
    "QMenu::item:disabled{color:#64748B;}"
    "QMenu::separator{height:1px;background:#334155;margin:4px 8px;}"
    "QToolBar{background-color:#1A1F2B;color:#F1F5F9;border-bottom:1px solid #2D3548;spacing:8px;padding:6px 12px;}"
    "QToolButton,QPushButton{background-color:#252C3C;color:#F1F5F9;border:1px solid #3B465E;"
    "border-radius:11px;padding:6px 14px;font-weight:600;}"
    "QToolButton:hover,QPushButton:hover{background-color:#313B52;color:#FFFFFF;border-color:#38BDF8;}"
    "QToolButton:checked,QPushButton:checked{background-color:#0284C7;color:#FFFFFF;border-color:#38BDF8;}"
    "QDialog QLabel,QDialog QCheckBox,QDialog QRadioButton{color:#F1F5F9;background:transparent;}"
    "QSpinBox,QComboBox{background-color:#1E2433;color:#F1F5F9;border:1px solid #3B465E;border-radius:9px;padding:4px 8px;}"
    "QSlider::groove:horizontal{height:4px;background:#2D3548;border-radius:2px;}"
    "QSlider::sub-page:horizontal{background:#38BDF8;border-radius:2px;}"
    "QSlider::handle:horizontal{background:#38BDF8;border:2px solid #0F172A;width:16px;height:16px;margin:-6px 0;border-radius:8px;}"
    "QStatusBar{background-color:#181C26;color:#CBD5E1;border-top:1px solid #2D3548;}"
)

def _fix_mojibake_str(s):
    if not isinstance(s, str) or ":" not in s:
        return s
    head, tail = s.split(":", 1)
    if head.startswith("\u0420\u203a"):
        head = "ЛЕВАЯ РУКА"
    elif head.startswith("\u0420\u045f"):
        head = "ПРАВАЯ РУКА"
    if "\u0432\u0402" in tail:
        tail = " —"
    return f"{head}:{tail}"

_orig_label_set_text = QLabel.setText
def _patched_label_set_text(self, text):
    return _orig_label_set_text(self, _fix_mojibake_str(text))
QLabel.setText = _patched_label_set_text

def _style_white_score_area(win):
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QPalette, QColor
    for ch in win.findChildren(QWidget):
        cname = type(ch).__name__.lower()
        if any(k in cname for k in ("staff", "roll", "score", "canvas", "view")) and "keyboard" not in cname:
            ch.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            ch.setAutoFillBackground(True)
            pal = ch.palette()
            pal.setColor(QPalette.ColorRole.Window, QColor("#FFFFFF"))
            pal.setColor(QPalette.ColorRole.Base, QColor("#FFFFFF"))
            ch.setPalette(pal)
            ch.setStyleSheet("background-color: #FFFFFF; color: #1C1C1E; border: 1px solid #CBD5E1; border-radius: 8px;")

def _set_plates_visible(win, visible):
    for attr in ("chord_left_label", "chord_right_label"):
        lbl = getattr(win, attr, None)
        if lbl is not None:
            lbl.setMaximumHeight(42 if visible else 0)
            lbl.setVisible(visible)

def _clear_old_score_widgets(win):
    _style_white_score_area(win)
    _set_plates_visible(win, False)
    for name in ("staff_view", "score_view", "pianoroll_view", "piano_roll", "roll_view"):
        w = getattr(win, name, None)
        if w is not None:
            for attr in ("events", "notes", "chords", "measures", "all_events"):
                if hasattr(w, attr) and isinstance(getattr(w, attr), list):
                    setattr(w, attr, [])
            if hasattr(w, "set_events"):
                try:
                    w.set_events([])
                except Exception:
                    pass
            w.update()
    for ch in win.findChildren(QWidget):
        cname = type(ch).__name__.lower()
        if any(k in cname for k in ("staff", "roll", "score")):
            for attr in ("events", "notes", "chords"):
                if hasattr(ch, attr) and isinstance(getattr(ch, attr), list):
                    setattr(ch, attr, [])
            ch.update()

def _hide_duplicate_loading_label(win):
    dup_markers = (
        "Идёт загрузка и распознавание файла",
        "Loading and recognizing file",
        "正在加载并识别文件",
    )
    for lbl in win.findChildren(QLabel):
        t = lbl.text()
        if any(m in t for m in dup_markers):
            lbl.hide()
            lbl.setMaximumWidth(0)
            lbl.setMaximumHeight(0)
def _watch_recognition_finish(win):
    _hide_duplicate_loading_label(win)
    _style_white_score_area(win)
    sb = win.statusBar()
    st = sb.currentMessage().lower() if sb else ""
    busy = any(k in st for k in ("распозна", "recogniz", "识别", "загруз"))
    if busy:
        _set_plates_visible(win, False)
    else:
        _set_plates_visible(win, True)

def _hook_file_open_clear(win):
    if getattr(win, "_v3_clear_hooked", False):
        return
    win._v3_clear_hooked = True
    for act in win.findChildren(QAction):
        t = act.text().replace("&", "").lower()
        if any(k in t for k in ("открыть", "open", "打开")):
            act.triggered.connect(lambda ch=False, w=win: _clear_old_score_widgets(w))
    orig_drop = getattr(win, "dropEvent", None)
    if callable(orig_drop):
        def patched_drop(ev):
            _clear_old_score_widgets(win)
            return orig_drop(ev)
        win.dropEvent = patched_drop
    t = QTimer(win)
    t.timeout.connect(lambda w=win: _watch_recognition_finish(w))
    t.start(200)
    win._v3_watch_timer = t

def apply_skin(win, tid):
    QSettings("NowPiano", "NowPianoV3").setValue("ui/theme", tid)
    for k, a in getattr(win, "_v3_skin_actions", {}).items():
        a.setChecked(k == tid)
    if tid == "ios":
        win.setStyleSheet(IOS_QSS)
        if hasattr(win, "chord_left_label"):
            win.chord_left_label.setStyleSheet("background:#E8F8EE;color:#248A3D;border:1px solid #B7EBC7;border-radius:11px;padding:6px 12px;font-weight:bold;")
        if hasattr(win, "chord_right_label"):
            win.chord_right_label.setStyleSheet("background:#E8F2FF;color:#0066CC;border:1px solid #B8D8FF;border-radius:11px;padding:6px 12px;font-weight:bold;")
    elif tid == "dark":
        win.setStyleSheet(DARK_QSS)
        if hasattr(win, "chord_left_label"):
            win.chord_left_label.setStyleSheet("background:#132A26;color:#34D399;border:1px solid #1E5245;border-radius:11px;padding:6px 12px;font-weight:bold;")
        if hasattr(win, "chord_right_label"):
            win.chord_right_label.setStyleSheet("background:#14273D;color:#38BDF8;border:1px solid #1F4773;border-radius:11px;padding:6px 12px;font-weight:bold;")
    else:
        win.setStyleSheet("")
        if hasattr(win, "chord_left_label"):
            win.chord_left_label.setStyleSheet("")
        if hasattr(win, "chord_right_label"):
            win.chord_right_label.setStyleSheet("")
    _style_white_score_area(win)

def _populate_theme_menu(menu, win):
    if getattr(menu, "_v3_theme_populated", False):
        return
    menu._v3_theme_populated = True
    lang_map = {"настройки": "ru", "settings": "en", "设置": "zh"}
    key = menu.title().replace("&", "").strip().lower()
    lang = lang_map.get(key, "en")
    titles = {"ru": "Тема оформления", "en": "Theme", "zh": "界面主题"}
    labels = {
        "classic": {"ru": "Классическая (Default)", "en": "Classic (Default)", "zh": "经典默认 (Classic)"},
        "ios": {"ru": "iOS Light (Стиль Apple)", "en": "iOS Light (Apple Style)", "zh": "iOS 浅色风格"},
        "dark": {"ru": "Dark Studio (Тёмная студия)", "en": "Dark Studio (Pro DAW)", "zh": "深色工作室 (Dark)"},
    }
    m_theme = menu.addMenu(titles[lang])
    win._v3_skin_actions = {}
    saved = QSettings("NowPiano", "NowPianoV3").value("ui/theme", "ios")
    for tid in ("classic", "ios", "dark"):
        a = QAction(labels[tid][lang], win)
        a.setCheckable(True)
        a.setChecked(tid == saved)
        a.triggered.connect(lambda ch, t=tid, w=win: apply_skin(w, t))
        m_theme.addAction(a)
        win._v3_skin_actions[tid] = a


def _hook_direct_musicxml(win):
    if getattr(win, "_v3_mxl_hooked", False):
        return
    win._v3_mxl_hooked = True
    orig_worker = getattr(win, "_load_pdf_worker", None)
    if not callable(orig_worker):
        return

    def _compact_events(events, bpm):
        if not events: return events
        sec_q = 60.0 / max(20.0, float(bpm or 72.0))
        evs = sorted(events, key=lambda e: (getattr(e, "offset_q", 0.0), getattr(e, "time_seconds", 0.0)))
        shift_q, prev_end = 0.0, 0.0
        for i, ev in enumerate(evs):
            rq = float(getattr(ev, "offset_q", 0.0))
            dq = max(0.125, float(getattr(ev, "duration", 0.25)) / sec_q)
            cq = max(0.0, rq - shift_q)
            if i > 0 and (cq - prev_end) > 0.25:
                ex = (cq - prev_end) - 0.125
                shift_q += ex; cq -= ex
            ev.offset_q = cq; ev.time_seconds = cq * sec_q
            if getattr(ev, "part", None) == 0: ev.hand = "R"
            elif getattr(ev, "part", None) == 1: ev.hand = "L"
            if cq + dq > prev_end: prev_end = cq + dq
        return evs

    def patched_pdf_worker(path, gen):
        low = str(path).lower()
        if low.endswith((".mxl", ".musicxml", ".xml", ".pdf", ".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")):
            if gen != getattr(win, "_load_gen", gen): return
            try:
                import os, sys, pathlib, qt_audio
                sp = str(path)
                if not low.endswith((".mxl", ".musicxml", ".xml")):
                    if r"C:\NowPiano_Release_5" not in sys.path: sys.path.insert(0, r"C:\NowPiano_Release_5")
                    from tools.omr_batch_validator import recognize_sheet
                    import shutil, hashlib; h = hashlib.md5(sp.encode("utf-8", errors="replace")).hexdigest(); od = os.path.join(os.environ.get("PUBLIC") or r"C:\Users\Public", "NowPiano_OMR_Cache", h); os.makedirs(od, exist_ok=True); safe_sp = os.path.join(od, "input_sheet" + pathlib.Path(sp).suffix.lower()); shutil.copy2(sp, safe_sp)
                    sp = recognize_sheet(safe_sp, od)["output_file"]
                win._last_mxl = sp; win._last_pdf_path = str(path)
                res = qt_audio.musicxml_to_events(sp)
                evs = _compact_events(res[0], res[1])
                if gen == getattr(win, "_load_gen", gen): win.sig_load_done.emit(evs, res[1], "")
            except Exception as exc:
                if gen == getattr(win, "_load_gen", gen): win.sig_load_done.emit(None, 120.0, str(exc))
            return
        return orig_worker(path, gen)
    win._load_pdf_worker = patched_pdf_worker
def hook_qmainwindow():
    orig_add_menu = QMenuBar.addMenu
    def patched_add_menu(self, *args, **kwargs):
        menu = orig_add_menu(self, *args, **kwargs)
        if menu:
            t = menu.title().replace("&", "").strip().lower()
            if t in ("настройки", "settings", "设置"):
                win = self.window()
                QTimer.singleShot(10, lambda m=menu, w=win: _populate_theme_menu(m, w))
        return menu
    QMenuBar.addMenu = patched_add_menu

    orig_show = QMainWindow.show
    def patched_show(self, *args, **kwargs):
        orig_show(self, *args, **kwargs)
        self.setWindowTitle("NowPiano V3")
        from pathlib import Path
        from PyQt6.QtGui import QIcon
        _ico_p = Path(__file__).resolve().parent / "resources" / "app_icon_v3.ico"
        if _ico_p.exists():
            self.setWindowIcon(QIcon(str(_ico_p)))
        saved = QSettings("NowPiano", "NowPianoV3").value("ui/theme", "ios")
        QTimer.singleShot(30, lambda: apply_skin(self, saved))
        QTimer.singleShot(40, lambda: _hook_file_open_clear(self))
        QTimer.singleShot(45, lambda: _hook_direct_musicxml(self))
        QTimer.singleShot(50, lambda: _hide_duplicate_loading_label(self))
    QMainWindow.show = patched_show


from PyQt6.QtCore import Qt, QRect, QRectF
from PyQt6.QtGui import QPainter

_orig_painter_draw_text = QPainter.drawText

def _patched_painter_draw_text(self, *args, **kwargs):
    if len(args) >= 3:
        a0, a1, txt = args[:3]
        if isinstance(txt, str):
            if any(k in txt for k in ("Идёт загрузка и распознавание файла", "Loading and recognizing file", "正在加载并识别文件")):
                return
            is_big_clef = (txt == "\U0001D11E" and self.font().pointSize() >= 36)
            is_wait_txt = any(k in txt for k in ("Ждите, идёт распознавание", "Please wait, recognizing", "请稍候，正在识别", "Файл не загружен", "Файл не загружен", "未加载文件"))
            if is_big_clef or is_wait_txt:
                if "Ждите" in txt or "Please wait" in txt or "请稍候" in txt or is_big_clef:
                    try:
                        from PyQt6.QtWidgets import QApplication, QFrame
                        app = QApplication.instance()
                        if app is not None and any(w.findChild(QFrame, "LiveArrangerBar") is not None and w.findChild(QFrame, "LiveArrangerBar").isVisible() for w in app.topLevelWidgets()):
                            return
                    except Exception:
                        pass
                dev = self.device()
                w = float(dev.width()) if hasattr(dev, "width") else 800.0
                if isinstance(a0, (QRect, QRectF)):
                    centered_rect = QRectF(0.0, float(a0.y()), w, float(a0.height()))
                    return _orig_painter_draw_text(self, centered_rect, int(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter), txt)
                elif isinstance(a0, (int, float)) and isinstance(a1, (int, float)):
                    fm = self.fontMetrics()
                    first_line = txt.splitlines().pop(0) if txt else ""
                    tw = fm.horizontalAdvance(first_line)
                    cx = max(20, int((w - tw) / 2))
                    return _orig_painter_draw_text(self, cx, int(a1), txt)
    return _orig_painter_draw_text(self, *args, **kwargs)

QPainter.drawText = _patched_painter_draw_text

try:
    import academy_mode
    academy_mode.hook_academy()
except Exception:
    pass

