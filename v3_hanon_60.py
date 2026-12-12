import os, random
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMenu

try:
    from academy_i18n import get_cur_lang as _h_lang
except Exception:
    def _h_lang():
        return "ru"

HANON_MENU_TITLE = {"ru": "🎹 Пианист-виртуоз", "en": "🎹 Virtuoso Pianist", "zh": "🎹 哈农钢琴家"}
HANON_PARTS = {
    "ru": ("Часть I (Упр. 1–20: Беглость и ровность)", "Часть II (Упр. 21–43: Гаммы и арпеджио)", "Часть III (Упр. 44–60: Высшая техника)"),
    "en": ("Part I (Ex. 1–20: Agility & Independence)", "Part II (Ex. 21–43: Scales & Arpeggios)", "Part III (Ex. 44–60: Virtuoso Mastery)"),
    "zh": ("第一部分 (第1–20课：手指灵活与独立)", "第二部分 (第21–43课：音阶与琶音)", "第三部分 (第44–60课：高级演奏技巧)"),
}

HANON_PATTERNS = (
    ("Упр. 1. Растяжение 1–2 и беглость 5 пальцев", (0,2,3,4,5,4,3,2), (7,5,4,3,2,3,4,5)),
    ("Упр. 2. Укрепление 3-го и 4-го пальцев", (0,2,5,4,3,4,2,3), (7,5,2,3,4,3,5,4)),
    ("Упр. 3. Чередование 2-3-4-5 пальцев", (0,2,5,4,3,2,3,4), (7,5,2,3,4,5,4,3)),
    ("Упр. 4. Подготовка к трелям 3–4 и 4–5", (0,1,0,2,5,4,3,2), (7,6,7,5,2,3,4,5)),
    ("Упр. 5. Равномерность всех пяти пальцев", (0,5,4,5,3,4,2,3), (7,2,3,2,4,3,5,4)),
    ("Упр. 6. Опора на 5-й палец (мизинец)", (0,5,4,5,3,5,2,5), (7,2,3,2,4,2,5,2)),
    ("Упр. 7. Независимость 3-го, 4-го и 5-го пальцев", (0,2,1,3,2,4,3,2), (7,5,6,4,5,3,4,5)),
    ("Упр. 8. Ломаные терции и квинты", (0,2,4,2,5,3,4,2), (7,5,3,5,2,4,3,5)),
    ("Упр. 9. Растяжение между 4-м и 5-м пальцами", (0,2,3,2,4,3,5,4), (7,5,4,5,3,4,2,3)),
    ("Упр. 10. Подготовка к трели 3-м и 4-м пальцами", (0,5,4,3,4,3,4,3), (7,2,3,4,3,4,3,4)),
    ("Упр. 11. Вращательное движение кисти (4–5)", (0,2,5,4,5,3,4,3), (7,5,2,3,2,4,3,4)),
    ("Упр. 12. Растяжение между 1-м и 5-м пальцами", (5,0,2,1,3,2,4,3), (2,7,5,6,4,5,3,4)),
    ("Упр. 13. Укрепление 3–4–5 пальцев", (2,0,3,1,4,2,5,3), (5,7,4,6,3,5,2,4)),
    ("Упр. 14. Трель 3-м и 4-м пальцами в движении", (0,1,3,2,4,3,4,2), (7,6,4,5,3,4,3,5)),
    ("Упр. 15. Растяжение между всеми пальцами", (0,2,1,3,2,4,3,5), (7,5,6,4,5,3,4,2)),
    ("Упр. 16. Свобода 3-го, 4-го и 5-го пальцев", (0,2,1,2,5,3,4,3), (7,5,6,5,2,4,3,4)),
    ("Упр. 17. Широкое растяжение 1–2 и 4–5", (0,3,2,4,3,5,4,3), (7,4,5,3,4,2,3,4)),
    ("Упр. 18. Чёткость артикуляции 1–2–3–4", (0,1,2,3,4,2,3,1), (7,6,5,4,3,5,4,6)),
    ("Упр. 19. Опора на крайние пальцы (1 и 5)", (0,5,3,4,5,3,4,2), (7,2,4,3,2,4,3,5)),
    ("Упр. 20. Большое растяжение (сексты и октавы)", (2,4,7,5,6,4,5,3), (7,5,2,4,3,5,4,6)),
)

HANON_EXTRA_TITLES = (
    "Упр. 21. Перенос веса на 3-4-5 пальцы", "Упр. 22. Двойные ноты и терции",
    "Упр. 23. Смена позиций в быстром темпе", "Упр. 24. Координация 2-3-4 пальцев",
    "Упр. 25. Подкладывание 1-го пальца", "Упр. 26. Гибкость запястья в пассажах",
    "Упр. 27. Скрытое двухголосие", "Упр. 28. Укрепление 4-го пальца в гаммах",
    "Упр. 29. Подготовка к трелям всеми пальцами", "Упр. 30. Широкие скачки и возвраты",
    "Упр. 31. Растяжение октавы в фигурации", "Упр. 32. Подкладывание 1-го пальца под 2-й",
    "Упр. 33. Подкладывание 1-го пальца под 3-й", "Упр. 34. Подкладывание 1-го пальца под 4-й",
    "Упр. 35. Подкладывание 1-го пальца под 5-й", "Упр. 36. Образец подкладывания в гаммах",
    "Упр. 37. Специальное упражнение на 1-й палец", "Упр. 38. Подготовительное к гаммам",
    "Упр. 39. Все 24 мажорные и минорные гаммы", "Упр. 40. Хроматические гаммы в различных видах",
    "Упр. 41. Арпеджио трезвучий в 24 тональностях", "Упр. 42. Арпеджио уменьшённого септаккорда",
    "Упр. 43. Арпеджио доминантсептаккорда",
    "Упр. 44. Репетиции (повторение одной ноты 4-3-2-1)", "Упр. 45. Двойные ноты (секунды и терции)",
    "Упр. 46. Трель всеми парами пальцев", "Упр. 47. Повторение нот в быстром темпе",
    "Упр. 48. Октавы и шестые для кисти (staccato)", "Упр. 49. Ломаные сексты обеими руками",
    "Упр. 50. Легато в двойных терциях", "Упр. 51. Параллельные октавы в гаммах",
    "Упр. 52. Двойные терции в хроматическом движении", "Упр. 53. Октавы в разложенном виде",
    "Упр. 54. Четверная трель (4-5 и 3-4 пальцы)", "Упр. 55. Тройная трель с опорой",
    "Упр. 56. Гаммы в ломаных октавах", "Упр. 57. Ломаные арпеджио в октаву",
    "Упр. 58. Длинные трели с сопровождением", "Упр. 59. Двойные сексты в движении",
    "Упр. 60. Большое виртуозное тремоло (финал курса)"
)
WHITE_SCALE = (0, 2, 4, 5, 7, 9, 11)

def _deg_to_pitch(base_c: int, deg: int):
    oct_shift = deg // 7
    step = deg % 7
    midi = base_c + oct_shift * 12 + WHITE_SCALE[step]
    names = ("C", "D", "E", "F", "G", "A", "B")
    return names[step], (midi // 12) - 1


def _tr_hanon_title(raw_t: str) -> str:
    l = str(_h_lang() or "ru").lower()[:2]
    if l == "en":
        return raw_t.replace("Упр.", "Ex.").split(".", 1).__getitem__(0) + ". Hanon Virtuoso Study"
    if l == "zh":
        num = raw_t.replace("Упр.", "").split(".", 1).__getitem__(0).strip()
        return f"第 {num} 课 · 哈农钢琴练指法"
    return raw_t

def _get_exercise_info(ex_num: int):
    idx = max(1, min(60, int(ex_num))) - 1
    if idx < 20:
        return HANON_PATTERNS[idx]
    title = HANON_EXTRA_TITLES[idx - 20]
    _, up_pat, dn_pat = HANON_PATTERNS[idx % 20]
    if idx >= 43:
        up_pat = tuple((x + 2) if k % 2 == 1 else x for k, x in enumerate(up_pat))
        dn_pat = tuple((x - 2) if k % 2 == 1 else x for k, x in enumerate(dn_pat))
    return title, up_pat, dn_pat

def _get_win_bpm(win) -> int:
    for attr in ("bpm_spin", "tempo_spin", "spin_bpm", "sb_bpm"):
        w = getattr(win, attr, None)
        if w is not None and hasattr(w, "value"):
            try:
                v = int(w.value())
                if 20 <= v <= 300: return v
            except Exception: pass
    for attr in ("bpm", "tempo", "_bpm"):
        v = getattr(win, attr, None)
        if isinstance(v, (int, float)) and 20 <= int(v) <= 300: return int(v)
    return 76

def _bind_bpm_live(win):
    if getattr(win, "_v3_hanon_bpm_bound", False): return
    for attr in ("bpm_spin", "tempo_spin", "spin_bpm", "sb_bpm"):
        w = getattr(win, attr, None)
        if w is not None and hasattr(w, "valueChanged"):
            win._v3_hanon_bpm_bound = True
            def _on_bpm(val):
                ex_n = getattr(win, "_v3_active_hanon_ex", None)
                if ex_n is not None and getattr(win, "_v3_hanon_loaded", False):
                    _open_hanon_exercise(win, ex_n, keep_bpm=True)
            w.valueChanged.connect(_on_bpm)
            break


def _hanon_bar_fingers(pat, is_up: bool):
    rh = list((1,)) if is_up else list((5,))
    for i in range(1, len(pat)):
        prev_f = rh[-1]
        diff = pat[i] - pat[i - 1]
        if is_up:
            if diff > 0:
                nxt = min(5, prev_f + (2 if diff >= 3 and prev_f <= 2 else 1))
            elif diff < 0:
                nxt = max(2, prev_f - 1)
            else:
                nxt = 3 if prev_f != 3 else 4
            if nxt == prev_f:
                nxt = prev_f + 1 if prev_f < 5 else 4
        else:
            if diff < 0:
                nxt = max(1, prev_f - (2 if diff <= -3 and prev_f >= 4 else 1))
            elif diff > 0:
                nxt = min(4, prev_f + 1)
            else:
                nxt = 3 if prev_f != 3 else 2
            if nxt == prev_f:
                nxt = prev_f - 1 if prev_f > 1 else 2
        rh.append(nxt)
    lh = list(6 - f for f in rh)
    return tuple(rh), tuple(lh)

def build_hanon_musicxml(ex_num: int, bpm: int = 76) -> str:
    title, up_pat, dn_pat = _get_exercise_info(ex_num)
    out_dir = os.path.join(os.environ.get("PUBLIC") or r"C:\Users\Public", "NowPiano_OMR")
    os.makedirs(out_dir, exist_ok=True)
    mxl_path = os.path.join(out_dir, f"hanon_ex_{ex_num:02d}.musicxml")
    measures_xml = []
    seq_bars = [(d, up_pat) for d in range(0, 8)] + [(11 - d, dn_pat) for d in range(0, 8)]
    for m_idx, (base_deg, pat) in enumerate(seq_bars, start=1):
        attrs = ""
        if m_idx == 1:
            attrs = f'<attributes><divisions>4</divisions><key><fifths>0</fifths></key><time><beats>2</beats><beat-type>4</beat-type></time><staves>2</staves><clef number="1"><sign>G</sign><line>2</line></clef><clef number="2"><sign>F</sign><line>4</line></clef></attributes><direction placement="above"><direction-type><metronome><beat-unit>quarter</beat-unit><per-minute>{int(bpm)}</per-minute></metronome></direction-type></direction>'
        is_up = (m_idx <= 8)
        rh_f, lh_f = _hanon_bar_fingers(pat, is_up)
        rh, lh = [], []
        for idx_n, off in enumerate(pat):
            sr, or_ = _deg_to_pitch(60, base_deg + off)
            sl, ol_ = _deg_to_pitch(48, base_deg + off)
            fr, fl = rh_f[idx_n], lh_f[idx_n]
            rh.append(f"<note><pitch><step>{sr}</step><octave>{or_}</octave></pitch><duration>1</duration><voice>1</voice><type>16th</type><staff>1</staff><notations><technical><fingering>{fr}</fingering></technical></notations></note>")
            lh.append(f"<note><pitch><step>{sl}</step><octave>{ol_}</octave></pitch><duration>1</duration><voice>2</voice><type>16th</type><staff>2</staff><notations><technical><fingering>{fl}</fingering></technical></notations></note>")
        measures_xml.append(f'<measure number="{m_idx}">{attrs}{"".join(rh)}<backup><duration>8</duration></backup>{"".join(lh)}</measure>')
    measures_xml.append(f'<measure number="{len(seq_bars)+1}"><note><pitch><step>C</step><octave>4</octave></pitch><duration>8</duration><voice>1</voice><type>half</type><staff>1</staff></note><backup><duration>8</duration></backup><note><pitch><step>C</step><octave>3</octave></pitch><duration>8</duration><voice>2</voice><type>half</type><staff>2</staff></note></measure>')
    xml = f'<?xml version="1.0" encoding="UTF-8"?><score-partwise version="3.1"><work><work-title>Ш. Ганон — {title}</work-title></work><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list><part id="P1">{"".join(measures_xml)}</part></score-partwise>'
    with open(mxl_path, "w", encoding="utf-8") as f:
        f.write(xml)
    return mxl_path

def _humanize_hanon_events(evs, bpm: int):
    if not evs: return evs
    scale = 76.0 / float(max(30, min(260, bpm)))
    contour = (95, 78, 84, 89, 93, 86, 80, 76)
    for i, ev in enumerate(evs):
        vel = max(55, min(115, contour[(i // 2) % 8] + random.randint(-3, 3)))
        if hasattr(ev, "velocity"): ev.velocity = vel
        for t_attr in ("start", "time_seconds", "time", "onset"):
            if hasattr(ev, t_attr) and getattr(ev, t_attr) is not None:
                setattr(ev, t_attr, float(getattr(ev, t_attr)) * scale)
        if hasattr(ev, "duration") and getattr(ev, "duration") is not None:
            ev.duration = max(0.05, float(ev.duration) * scale * (0.94 + random.uniform(-0.02, 0.02)))
    return evs


def _build_hanon_finger_lookup(ex_num: int):
    _, up_pat, dn_pat = _get_exercise_info(ex_num)
    seq_bars = [(d, up_pat, True) for d in range(0, 8)] + [(11 - d, dn_pat, False) for d in range(0, 8)]
    steps = []
    for base_deg, pat, is_up in seq_bars:
        rh_f, lh_f = _hanon_bar_fingers(pat, is_up)
        for i, off in enumerate(pat):
            # Вычисляем точные MIDI-ноты правой и левой руки на каждом шаге
            deg_r = base_deg + off
            deg_l = base_deg + off
            mr = 60 + (deg_r // 7) * 12 + WHITE_SCALE[deg_r % 7]
            ml = 48 + (deg_l // 7) * 12 + WHITE_SCALE[deg_l % 7]
            steps.append({mr: (rh_f[i], "R"), ml: (lh_f[i], "L")})
    steps.append({60: (1, "R"), 48: (5, "L")})
    return steps

def _install_hanon_finger_overlay(win):
    kb = getattr(win, "keyboard", None)
    if kb is None or getattr(kb, "_v3_hanon_overlay_ok", False):
        return
    kb._v3_hanon_overlay_ok = True
    win._v3_hanon_live_notes = {}

    ae = getattr(win, "audio", None)
    if ae is not None and hasattr(ae, "note_on") and not getattr(ae, "_v3_hanon_nh", False):
        ae._v3_hanon_nh = True
        _orig_on = ae.note_on
        def _hanon_on(pitch, vel=85, *a, **kw):
            r = _orig_on(pitch, vel, *a, **kw)
            if getattr(win, "_v3_hanon_loaded", False):
                import time
                now_t = time.monotonic()
                last_t = float(getattr(win, "_v3_hanon_last_tick_t", 0.0))
                if (now_t - last_t) > 0.05:
                    win._v3_hanon_seq_pos = int(getattr(win, "_v3_hanon_seq_pos", -1)) + 1
                    win._v3_hanon_last_tick_t = now_t
                win._v3_hanon_live_notes[int(pitch)] = now_t
                try: kb.update()
                except Exception: pass
            return r
        ae.note_on = _hanon_on

    _orig_paint = kb.paintEvent

    def _wrapped_kb_paint(event):
        _orig_paint(event)
        if not getattr(win, "_v3_hanon_loaded", False) or not getattr(win, "_v3_hanon_steps", None):
            return
        steps = getattr(win, "_v3_hanon_steps", None)
        if not steps:
            return
        import time
        from PyQt6.QtCore import Qt, QRectF
        from PyQt6.QtGui import QColor, QFont, QPainter, QPen

        live_dic = getattr(win, "_v3_hanon_live_notes", {})
        latest_notes = set()
        if live_dic:
            max_ts = max(live_dic.values())
            latest_notes = {m for m, ts in live_dic.items() if (max_ts - ts) <= 0.035}

        # Также проверяем активные/ожидаемые ноты на самой клавиатуре kb
        kb_active = set()
        for attr in dir(kb):
            if any(k in attr.lower() for k in ("active", "expect", "highlight", "press", "target")):
                v = getattr(kb, attr, None)
                if isinstance(v, (set, list, tuple)):
                    for x in v:
                        if isinstance(x, int) and 21 <= x <= 108:
                            kb_active.add(int(x))
                elif isinstance(v, dict):
                    for x in v.keys():
                        if isinstance(x, int) and 21 <= x <= 108:
                            kb_active.add(int(x))

        target_notes = kb_active if kb_active else latest_notes
        cur_map = None
        if target_notes:
            cur_t = 0.0
            for t_attr in ("_progress_event_time", "current_time", "_current_time", "play_pos"):
                tv = getattr(win, t_attr, None)
                if isinstance(tv, (int, float)) and tv > 0:
                    cur_t = float(tv)
                    break
            bpm = max(30, _get_win_bpm(win))
            approx_idx = int(getattr(win, '_v3_hanon_seq_pos', 0)) % max(1, len(steps))
            best_key = None
            for idx_s, st in enumerate(steps):
                sc = len(target_notes & set(st.keys()))
                if sc > 0:
                    cand_key = (sc, -abs(idx_s - approx_idx))
                    if best_key is None or cand_key > best_key:
                        best_key = cand_key
                        cur_map = st
        if cur_map is None:
            cur_t = 0.0
            for t_attr in ("_progress_event_time", "current_time", "_current_time", "play_pos"):
                tv = getattr(win, t_attr, None)
                if isinstance(tv, (int, float)) and tv > 0:
                    cur_t = float(tv)
                    break
            bpm = max(30, _get_win_bpm(win))
            step_dur = (60.0 / float(bpm)) / 4.0
            idx = min(len(steps) - 1, max(0, int(cur_t / max(0.04, step_dur))))
            cur_map = steps[idx]

        lo, hi = 21, 108
        if hasattr(kb, "get_keyboard_range"):
            try:
                r_val = kb.get_keyboard_range() if callable(kb.get_keyboard_range) else kb.get_keyboard_range
                if isinstance(r_val, (tuple, list)) and len(r_val) == 2:
                    lo, hi = int(r_val.__getitem__(0)), int(r_val.__getitem__(1))
            except Exception:
                pass
        if (lo, hi) == (21, 108):
            cb = getattr(win, "combo_keys", None)
            if cb is not None:
                try:
                    txt = str(cb.currentData() or cb.currentText() or "")
                    if "76" in txt: lo, hi = 28, 103
                    elif "61" in txt: lo, hi = 36, 96
                except Exception:
                    pass
        if (lo, hi) == (21, 108):
            for v in vars(kb).values():
                if v in (76, "76"): lo, hi = 28, 103; break
                elif v in (61, "61"): lo, hi = 36, 96; break

        blacks = (1, 3, 6, 8, 10)
        whites = list(m for m in range(lo, hi + 1) if (m % 12) not in blacks)
        ww = float(kb.width()) / max(1, len(whites))
        bw = ww * 0.60
        key_x = {}
        wi = 0
        for m in range(lo, hi + 1):
            if (m % 12) not in blacks:
                key_x[m] = (wi * ww, ww, False)
                wi += 1
            else:
                key_x[m] = (wi * ww - bw * 0.5, bw, True)

        p = QPainter(kb)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for m, (f_num, hand) in cur_map.items():
            if m not in key_x:
                continue
            kx, kw, is_blk = key_x[m]
            r = max(11.0, min(16.0, kw * 0.72))
            cx = kx + kw * 0.5
            cy = (kb.height() * 0.42) if is_blk else (kb.height() - r - 36.0)
            p.setBrush(QColor("#0284C7") if hand == "L" else QColor("#EA580C"))
            p.setPen(QPen(QColor("#FFFFFF"), 1.8))
            p.drawEllipse(QRectF(cx - r, cy - r, r * 2.0, r * 2.0))
            p.setPen(QColor("#FFFFFF"))
            p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            p.drawText(QRectF(cx - r, cy - r, r * 2.0, r * 2.0), Qt.AlignmentFlag.AlignCenter, str(f_num))
        p.end()

    kb.paintEvent = _wrapped_kb_paint

def _open_hanon_exercise(win, ex_num: int, keep_bpm: bool = False):
    _bind_bpm_live(win)
    win._v3_active_hanon_ex = int(ex_num)
    win._v3_hanon_loaded = True
    win._v3_hanon_seq_pos = -1
    win._v3_hanon_last_tick_t = 0.0
    win._v3_hanon_steps = _build_hanon_finger_lookup(ex_num)
    _install_hanon_finger_overlay(win)
    for attr in ("_academy_panel", "_v3_school_dlg", "_v3_games_panel"):
        panel = getattr(win, attr, None)
        if panel is not None and panel.isVisible():
            try:
                if hasattr(panel, "deactivate"): panel.deactivate()
                elif hasattr(panel, "_close_panel"): panel._close_panel()
                else: panel.hide()
            except Exception: pass
    cur_bpm = _get_win_bpm(win)
    if not getattr(win, "_v3_hanon_open_hooked", False):
        win._v3_hanon_open_hooked = True
        def _clear_hanon_overlay():
            win._v3_hanon_loaded = False
            win._v3_hanon_steps = None
            win._v3_hanon_live_notes = {}
            kb_w = getattr(win, "keyboard", None)
            if kb_w is not None:
                try: kb_w.update()
                except Exception: pass

        if hasattr(win, "_open_path") and callable(win._open_path):
            _orig_open_path = win._open_path
            def _hanon_checked_open(path, *a, **kw):
                cur_h = getattr(win, "_v3_hanon_mxl_path", "")
                if not cur_h or os.path.abspath(str(path)) != os.path.abspath(str(cur_h)):
                    _clear_hanon_overlay()
                return _orig_open_path(path, *a, **kw)
            win._open_path = _hanon_checked_open

        if hasattr(win, "_on_load_done") and callable(win._on_load_done):
            _orig_load_done = win._on_load_done
            def _hanon_checked_done(*a, **kw):
                if not getattr(win, "_v3_hanon_opening_now", False):
                    _clear_hanon_overlay()
                win._v3_hanon_opening_now = False
                return _orig_load_done(*a, **kw)
            win._on_load_done = _hanon_checked_done

    win._v3_hanon_opening_now = True
    mxl_path = build_hanon_musicxml(ex_num, bpm=cur_bpm)
    win._v3_hanon_mxl_path = os.path.abspath(mxl_path)
    try:
        import v3_human_piano
        v3_human_piano.attach_human_piano(win)
    except Exception: pass
    if hasattr(win, "_open_path") and callable(win._open_path):
        win._open_path(mxl_path)

def attach_hanon_virtuoso(win):
    mb = win.menuBar() if hasattr(win, "menuBar") else None
    if mb is None: return
    cur_l = str(_h_lang() or "ru").lower()[:2]
    title = HANON_MENU_TITLE.get(cur_l, HANON_MENU_TITLE["ru"])
    ok = False
    for a in list(mb.actions()):
        if getattr(a, "_v3_is_hanon_menu", False) or ("Пианист-виртуоз" in (a.text() or "")) or ("Virtuoso Pianist" in (a.text() or "")) or ("哈农" in (a.text() or "")):
            if not ok and getattr(a, "_v3_lang", "") == cur_l: ok = True
            else: mb.removeAction(a)
    if ok: return
    hm = mb.addMenu(title)
    ha = hm.menuAction(); ha._v3_is_hanon_menu = True; ha._v3_lang = cur_l
    p_names = HANON_PARTS.get(cur_l, HANON_PARTS["ru"])
    for part_idx, (r_start, r_end) in enumerate(((1, 20), (21, 43), (44, 60))):
        sub_title = p_names.__getitem__(part_idx)
        sub = QMenu(sub_title, hm)
        for ex_n in range(r_start, r_end + 1):
            ex_t, _, _ = _get_exercise_info(ex_n)
            act = QAction(_tr_hanon_title(ex_t), win)
            act.triggered.connect(lambda _c=False, k=ex_n: _open_hanon_exercise(win, k))
            sub.addAction(act)
        hm.addMenu(sub)






