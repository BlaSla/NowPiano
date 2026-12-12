from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QWidget, QAbstractButton, QMenu, QStatusBar

_NAV_ROLES = {
    "открыть": "open", "open": "open", "打开": "open",
    "партитура": "score", "score": "score", "乐谱": "score",
    "вид": "view", "view": "view", "视图": "view",
    "midi": "midi",
    "тренировка": "training", "training": "training", "训练": "training",
    "настройки": "settings", "settings": "settings", "设置": "settings",
    "о программе": "about", "about": "about", "关于": "about",
}

_ROLE_LABELS = {
    "open": ("Открыть", "Open", "打开"),
    "score": ("Партитура", "Score", "乐谱"),
    "view": ("Вид", "View", "视图"),
    "midi": ("MIDI", "MIDI", "MIDI"),
    "training": ("Тренировка", "Training", "训练"),
    "settings": ("Настройки", "Settings", "设置"),
    "about": ("О программе", "About", "关于"),
}

_DICT_RU_TO_ALL = {
    # Top bar & header
    "открыть": ("Открыть", "Open", "打开"),
    "открыть файл": ("Открыть файл", "Open File", "打开文件"),
    "партитура": ("Партитура", "Score", "乐谱"),
    "цифровая партитура": ("ЦИФРОВАЯ ПАРТИТУРА", "DIGITAL SCORE", "数字乐谱"),
    "вид": ("Вид", "View", "视图"),
    "тренировка": ("Тренировка", "Training", "训练"),
    "настройки": ("Настройки", "Settings", "设置"),
    "о программе": ("О программе", "About", "关于"),
    "учитесь. играйте. развивайтесь!": ("Учитесь. Играйте. Развивайтесь!", "Learn. Play. Grow!", "学习。演奏。进步！"),

    # Left sidebar buttons
    "свернуть": ("Свернуть", "Collapse", "收起"),
    "развернуть": ("Развернуть", "Expand", "展开"),
    "обучение": ("Обучение", "Learning", "教学"),
    "сольфеджио": ("Сольфеджио", "Solfeggio", "视唱练耳"),
    "школа": ("Школа", "School", "音乐学校"),
    "музыкальная школа": ("Музыкальная школа", "Music School", "音乐学院"),
    "игры": ("Игры", "Games", "音乐游戏"),
    "поиск вируса": ("Поиск вируса", "Virus Scan", "病毒扫描"),

    # Transport & tooltips
    "в начало": ("В начало", "To Start", "回到开头"),
    "воспроизвести": ("Воспроизвести", "Play", "播放"),
    "пауза": ("Пауза", "Pause", "暂停"),
    "стоп": ("Стоп", "Stop", "停止"),
    "запись": ("Запись", "Record", "录音"),
    "повтор": ("Повтор", "Loop", "循环"),
    "метроном": ("Метроном", "Metronome", "节拍器"),
    "очистить партитуру": ("Очистить партитуру", "Clear Score", "清空乐谱"),
    "очистить": ("Очистить", "Clear", "清空"),

    # Settings & menus
    "темп (bpm)": ("Темп (BPM)", "Tempo (BPM)", "速度 (BPM)"),
    "темп": ("Темп", "Tempo", "速度"),
    "размер клавиатуры": ("Размер клавиатуры", "Keyboard Size", "键盘尺寸"),
    "язык": ("Язык", "Language", "语言"),
    "61 клавиша": ("61 клавиша", "61 Keys", "61键"),
    "88 клавиш": ("88 клавиш", "88 Keys", "88键"),
    "русский": ("Русский", "Russian", "俄语"),
    "english": ("English", "English", "英语"),
    "английский": ("Английский", "English", "英语"),
    "中文": ("中文", "Chinese", "中文"),
    "китайский": ("Китайский", "Chinese", "中文"),

    # Hands & status
    "левая рука": ("ЛЕВАЯ РУКА", "LEFT HAND", "左手"),
    "правая рука": ("ПРАВАЯ РУКА", "RIGHT HAND", "右手"),
    "обе руки": ("Обе руки", "Both Hands", "双手"),
    "клавиатура: 61 клавиша": ("Клавиатура: 61 клавиша", "Keyboard: 61 keys", "键盘：61键"),
    "клавиатура: 88 клавиш": ("Клавиатура: 88 клавиш", "Keyboard: 88 keys", "键盘：88键"),
    "файл не загружен.": ("Файл не загружен.", "No file loaded.", "未加载文件。"),
    "нажми «открыть файл».": ("Нажми «Открыть файл».", "Click «Open file».", "请点击“打开文件”。"),
    "готово": ("Готово", "Ready", "就绪"),
    "воспроизведение": ("Воспроизведение", "Playing", "正在播放"),
    "запись...": ("Запись...", "Recording...", "正在录音..."),
}
_LOOKUP = {}
for k, triple in _DICT_RU_TO_ALL.items():
    _LOOKUP[k.lower()] = triple
    for item in triple:
        _LOOKUP[item.lower()] = triple

def _detect_lang_idx(win):
    for m in win.findChildren(QMenu):
        for act in m.actions():
            if act.isCheckable() and act.isChecked():
                at = (act.text() or "").lower()
                if "english" in at or "английск" in at:
                    win._v4_saved_lang_idx = 1
                    return 1
                if "中文" in at or "chinese" in at or "китайск" in at:
                    win._v4_saved_lang_idx = 2
                    return 2
                if "русск" in at or "russian" in at:
                    win._v4_saved_lang_idx = 0
                    return 0
    for attr in ("lang", "_lang", "language", "current_lang", "_current_lang"):
        val = str(getattr(win, attr, "") or "").lower()
        if "en" in val:
            win._v4_saved_lang_idx = 1
            return 1
        if "zh" in val or "cn" in val:
            win._v4_saved_lang_idx = 2
            return 2
    for w in win.findChildren(QWidget):
        try:
            if hasattr(w, "text"):
                tx = str(w.text() or "")
                if "No file loaded" in tx or "Click «Open" in tx:
                    win._v4_saved_lang_idx = 1
                    return 1
                if "未加载文件" in tx or "打开文件" in tx:
                    win._v4_saved_lang_idx = 2
                    return 2
        except Exception:
            pass
    return getattr(win, "_v4_saved_lang_idx", 0)
    # 2. Check window attributes
    for attr in ("lang", "_lang", "language", "current_lang", "_current_lang"):
        val = str(getattr(win, attr, "") or "").lower()
        if "en" in val:
            return 1
        if "zh" in val or "cn" in val:
            return 2
    # 3. Check native translated widgets (e.g. "No file loaded" / "未加载文件")
    for w in win.findChildren(QWidget):
        try:
            if hasattr(w, "text"):
                tx = str(w.text() or "")
                if "No file loaded" in tx or "Click «Open" in tx:
                    return 1
                if "未加载文件" in tx or "打开文件" in tx:
                    return 2
        except Exception:
            pass
    return 0

def translate_text(text: str, lang_idx: int) -> str:
    if not text or not isinstance(text, str):
        return text
    stripped = text.strip()
    if not stripped:
        return text

    if "\n" in stripped:
        return "\n".join(translate_text(line, lang_idx) for line in stripped.split("\n"))

    for prefix_key in ("левая рука", "правая рука", "клавиатура"):
        triple = _DICT_RU_TO_ALL[prefix_key]
        for variant in triple:
            if stripped.lower().startswith(variant.lower() + ":"):
                rest = stripped[len(variant) + 1:].strip()
                if prefix_key == "клавиатура":
                    if "61" in rest:
                        return _DICT_RU_TO_ALL["клавиатура: 61 клавиша"][lang_idx]
                    if "88" in rest:
                        return _DICT_RU_TO_ALL["клавиатура: 88 клавиш"][lang_idx]
                return f"{triple[lang_idx]}: {rest}" if rest else f"{triple[lang_idx]}:"

    low = stripped.replace("&", "").lower()
    if low in _LOOKUP:
        return _LOOKUP[low][lang_idx]

    # Partial / prefix replacements for sidebar items with arrows/icons and "Клавиши:" label
    _PARTIAL_MAP = (
        ("свернуть", "Collapse", "收起"),
        ("развернуть", "Expand", "展开"),
        ("обучение", "Learning", "教学"),
        ("сольфеджио", "Solfeggio", "视唱练耳"),
        ("школа", "School", "音乐学校"),
        ("игры", "Games", "音乐游戏"),
        ("поиск вируса", "Virus Scan", "病毒扫描"),
        ("пианист-виртуоз", "Virtuoso Pianist", "大师钢琴家"),
        ("клавиши:", "Keys:", "琴键："),
        ("стоп", "Stop", "停止"),
    )
    for triple in _PARTIAL_MAP:
        for variant in triple:
            if variant.lower() in low:
                import re as _re
                return _re.sub(_re.escape(variant), triple[lang_idx], text, flags=_re.I)
    return text

def _bind_nav_role_fallback(win, btn, role):
    if getattr(btn, "_v4_nav_bound", False):
        return
    btn._v4_nav_bound = True

    orig_mp = btn.mousePressEvent
    def _nav_mouse_press(ev):
        cur_txt = btn.text()
        ru_txt = _ROLE_LABELS[role][0]
        if cur_txt != ru_txt:
            btn.setText(ru_txt)
            QTimer.singleShot(150, lambda: btn.setText(_ROLE_LABELS[role][_detect_lang_idx(win)]))
        return orig_mp(ev)

    btn.mousePressEvent = _nav_mouse_press

    def _on_nav_click(_=False):
        if role == "open":
            return
        elif role in ("score", "view", "midi", "training"):
            if hasattr(btn, "menu") and btn.menu() is not None:
                from PyQt6.QtCore import QPoint
                btn.menu().popup(btn.mapToGlobal(QPoint(0, btn.height() + 4)))
                return
            kw_map = {
                "score": ("партитур", "score", "乐谱"),
                "view": ("вид", "view", "视图"),
                "midi": ("midi",),
                "training": ("трениров", "training", "обучен", "训练"),
            }
            kws = kw_map.get(role, ())
            from PyQt6.QtWidgets import QMenuBar
            mb = win.menuBar() if hasattr(win, "menuBar") else next(iter(win.findChildren(QMenuBar)), None)
            if mb is not None:
                for act in mb.actions():
                    st = (act.text() or "").replace("&", "").strip().lower()
                    if any(k in st for k in kws):
                        if act.menu() is not None:
                            from PyQt6.QtCore import QPoint
                            act.menu().popup(btn.mapToGlobal(QPoint(0, btn.height() + 4)))
                        else:
                            act.trigger()
                        return
        elif role == "settings":
            for b2 in win.findChildren(QAbstractButton):
                if b2 is not btn and not getattr(b2, "_v4_nav_role", None):
                    tp = (b2.toolTip() or "").lower()
                    tx = (b2.text() or "").lower()
                    if any(k in tp or k in tx for k in ("настройк", "settings", "设置")):
                        b2.click(); return
        elif role == "about":
            for b2 in win.findChildren(QAbstractButton):
                if b2 is not btn and not getattr(b2, "_v4_nav_role", None):
                    tp = (b2.toolTip() or "").lower()
                    tx = (b2.text() or "").lower()
                    if any(k in tp or k in tx for k in ("о программе", "about", "关于")):
                        b2.click(); return

    btn.clicked.connect(_on_nav_click)

def apply_full_i18n(win):
    idx = _detect_lang_idx(win)
    win._v4_last_i18n_idx = idx

    for w in win.findChildren(QWidget):
        try:
            if hasattr(w, "text") and hasattr(w, "setText"):
                cur_t = w.text()
                if cur_t:
                    low_t = cur_t.strip().replace("&", "").lower()
                    role = getattr(w, "_v4_nav_role", None) or _NAV_ROLES.get(low_t)
                    if role in _ROLE_LABELS:
                        w._v4_nav_role = role
                        if isinstance(w, QAbstractButton):
                            _bind_nav_role_fallback(win, w, role)
                        target_lbl = _ROLE_LABELS[role][idx]
                        if cur_t != target_lbl:
                            w.setText(target_lbl)
                        continue
                    new_t = translate_text(cur_t, idx)
                    if new_t != cur_t:
                        w.setText(new_t)
            if hasattr(w, "toolTip") and hasattr(w, "setToolTip"):
                cur_tp = w.toolTip()
                if cur_tp:
                    new_tp = translate_text(cur_tp, idx)
                    if new_tp != cur_tp:
                        w.setToolTip(new_tp)
        except Exception:
            pass

    for m in win.findChildren(QMenu):
        try:
            mt = m.title()
            if mt:
                nt = translate_text(mt, idx)
                if nt != mt:
                    m.setTitle(nt)
            for act in m.actions():
                at = act.text()
                if at:
                    nat = translate_text(at, idx)
                    if nat != at:
                        act.setText(nat)
        except Exception:
            pass

    sb = win.statusBar() if hasattr(win, "statusBar") else next(iter(win.findChildren(QStatusBar)), None)
    if sb is not None:
        try:
            cur_m = sb.currentMessage()
            if cur_m:
                new_m = translate_text(cur_m, idx)
                if new_m != cur_m:
                    sb.showMessage(new_m)
        except Exception:
            pass

def attach_i18n_sync(win):
    if getattr(win, "_v4_i18n_attached", False):
        return
    win._v4_i18n_attached = True
    apply_full_i18n(win)
    t = QTimer(win)
    t.setInterval(250)
    t.timeout.connect(lambda: apply_full_i18n(win))
    t.start()
