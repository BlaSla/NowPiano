import math, random, time
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer
from PyQt6.QtGui import QAction, QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel,
    QPushButton, QTabWidget, QVBoxLayout, QWidget
)

CIRCLE_KEYS = [
    ("C", "Am", 0, 9, "0 знаков", [0, 5, 7, 9], ["C", "F", "G", "Am"]),
    ("G", "Em", 7, 4, "1♯ (F♯)", [7, 0, 2, 4], ["G", "C", "D", "Em"]),
    ("D", "Bm", 2, 11, "2♯ (F♯, C♯)", [2, 7, 9, 11], ["D", "G", "A", "Bm"]),
    ("A", "F♯m", 9, 6, "3♯ (F♯, C♯, G♯)", [9, 2, 4, 6], ["A", "D", "E", "F♯m"]),
    ("E", "C♯m", 4, 1, "4♯ (F♯, C♯, G♯, D♯)", [4, 9, 11, 1], ["E", "A", "B", "C♯m"]),
    ("B", "G♯m", 11, 8, "5♯ (F♯, C♯, G♯, D♯, A♯)", [11, 4, 6, 8], ["B", "E", "F♯", "G♯m"]),
    ("F♯/G♭", "D♯m/E♭m", 6, 3, "6♯ / 6♭", [6, 11, 1, 3], ["F♯", "B", "C♯", "D♯m"]),
    ("D♭", "B♭m", 1, 10, "5♭ (B♭, E♭, A♭, D♭, G♭)", [1, 6, 8, 10], ["D♭", "G♭", "A♭", "B♭m"]),
    ("A♭", "Fm", 8, 5, "4♭ (B♭, E♭, A♭, D♭)", [8, 1, 3, 5], ["A♭", "D♭", "E♭", "Fm"]),
    ("E♭", "Cm", 3, 0, "3♭ (B♭, E♭, A♭)", [3, 8, 10, 0], ["E♭", "A♭", "B♭", "Cm"]),
    ("B♭", "Gm", 10, 7, "2♭ (B♭, E♭)", [10, 3, 5, 7], ["B♭", "E♭", "F", "Gm"]),
    ("F", "Dm", 5, 2, "1♭ (B♭)", [5, 10, 0, 2], ["F", "B♭", "C", "Dm"]),
]

NOTE_RU = ["До", "До♯", "Ре", "Ре♯", "Ми", "Фа", "Фа♯", "Соль", "Соль♯", "Ля", "Ля♯", "Си"]

def _n_ru(m: int) -> str:
    return f"{NOTE_RU[int(m) % 12]}{(int(m) // 12) - 1}"

class CircleOfFifthsWidget(QWidget):
    def __init__(self, on_select_cb, parent=None):
        super().__init__(parent)
        self.on_select_cb = on_select_cb
        self.sel_idx = 0
        self.is_minor = False
        self.setMinimumSize(250, 250)
        self.setMaximumSize(280, 280)

    def mousePressEvent(self, ev):
        cx, cy = self.width() * 0.5, self.height() * 0.5
        dx, dy = ev.position().x() - cx, ev.position().y() - cy
        r = math.hypot(dx, dy)
        r_out = min(cx, cy) - 8.0
        r_mid = r_out * 0.64
        r_in = r_out * 0.30
        if r_in <= r <= r_out:
            ang = (math.degrees(math.atan2(dy, dx)) + 90.0 + 15.0) % 360.0
            idx = int(ang // 30.0) % 12
            self.sel_idx = idx
            self.is_minor = (r < r_mid)
            self.update()
            self.on_select_cb(idx, self.is_minor)

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() * 0.5, self.height() * 0.5
        r_out = min(cx, cy) - 8.0
        r_mid = r_out * 0.64
        r_in = r_out * 0.30

        for i in range(12):
            a_start = (90.0 - i * 30.0 - 15.0) * 16.0
            a_span = 30.0 * 16.0
            sel_maj = (i == self.sel_idx and not self.is_minor)
            sel_min = (i == self.sel_idx and self.is_minor)

            p.setBrush(QColor("#0284C7") if sel_maj else QColor("#F8FAFC"))
            p.setPen(QPen(QColor("#CBD5E1"), 1.2))
            p.drawPie(QRectF(cx - r_out, cy - r_out, r_out * 2, r_out * 2), int(a_start), int(a_span))

            p.setBrush(QColor("#059669") if sel_min else QColor("#EFF6FF"))
            p.drawPie(QRectF(cx - r_mid, cy - r_mid, r_mid * 2, r_mid * 2), int(a_start), int(a_span))

            ang_rad = math.radians(-90.0 + i * 30.0)
            maj_lbl, min_lbl = CIRCLE_KEYS[i][0], CIRCLE_KEYS[i][1]
            tx1 = cx + math.cos(ang_rad) * (r_out + r_mid) * 0.5
            ty1 = cy + math.sin(ang_rad) * (r_out + r_mid) * 0.5
            p.setPen(QColor("#FFFFFF") if sel_maj else QColor("#0F172A"))
            p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            p.drawText(QRectF(tx1 - 24, ty1 - 12, 48, 24), Qt.AlignmentFlag.AlignCenter, maj_lbl)

            tx2 = cx + math.cos(ang_rad) * (r_mid + r_in) * 0.5
            ty2 = cy + math.sin(ang_rad) * (r_mid + r_in) * 0.5
            p.setPen(QColor("#FFFFFF") if sel_min else QColor("#0369A1"))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            p.drawText(QRectF(tx2 - 22, ty2 - 10, 44, 20), Qt.AlignmentFlag.AlignCenter, min_lbl)

        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QPen(QColor("#94A3B8"), 1.5))
        p.drawEllipse(QRectF(cx - r_in, cy - r_in, r_in * 2, r_in * 2))
        info = CIRCLE_KEYS[self.sel_idx]
        cur_name = info[1] if self.is_minor else info[0]
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        p.drawText(QRectF(cx - r_in, cy - 16, r_in * 2, 18), Qt.AlignmentFlag.AlignCenter, cur_name)
        p.setPen(QColor("#64748B"))
        p.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        p.drawText(QRectF(cx - r_in, cy + 2, r_in * 2, 16), Qt.AlignmentFlag.AlignCenter, info[4].split(" ")[0])
class TechStaffWidget(QWidget):
    """Электронный нотный стан для упражнений с отображением текущей ноты, следующей ноты (Look-Ahead) и пальцев 1-5."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(155)
        self.steps = []
        self.cur_idx = 0
        self.look_ahead = True

    def set_steps(self, steps, cur_idx: int = 0, look_ahead: bool = True):
        self.steps = list(steps)
        self.cur_idx = int(cur_idx)
        self.look_ahead = bool(look_ahead)
        self.update()

    def _y_for_midi(self, m: int, e4_y: float, step_h: float) -> float:
        pc_step = (0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6)
        oct_n = (int(m) // 12) - 5
        diat = oct_n * 7 + pc_step[int(m) % 12]
        return e4_y - (diat - 2) * step_h

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)

        gap = 10.5
        step_h = gap * 0.5
        e4_y = h * 0.58 + 2.0 * gap
        p.setPen(QPen(QColor("#94A3B8"), 1.15))
        for i in range(5):
            ly = e4_y - i * gap
            p.drawLine(18, int(ly), w - 18, int(ly))

        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI Symbol", 28))
        p.drawText(QRectF(14, e4_y - 4.3 * gap, 40, 5.0 * gap), Qt.AlignmentFlag.AlignCenter, "𝄞")

        if not self.steps:
            return
        start_i = 0 if self.cur_idx >= len(self.steps) else max(0, self.cur_idx - 2)
        vis = self.steps[start_i:start_i + 10]
        x0 = 66.0
        slot_w = min(76.0, max(38.0, (w - x0 - 24.0) / max(1, len(vis))))

        for k, st in enumerate(vis):
            real_i = start_i + k
            cx = x0 + k * slot_w + slot_w * 0.5
            is_cur = (real_i == self.cur_idx)
            is_next = (self.look_ahead and real_i == self.cur_idx + 1)
            done = (real_i < self.cur_idx)

            if is_cur:
                p.setBrush(QColor(2, 132, 199, 32))
                p.setPen(QPen(QColor("#0284C7"), 1.6))
                p.drawRoundedRect(QRectF(cx - slot_w * 0.42, 10, slot_w * 0.84, h - 18), 7, 7)
            elif is_next:
                p.setBrush(QColor(245, 158, 11, 24))
                p.setPen(QPen(QColor("#F59E0B"), 1.2, Qt.PenStyle.DashLine))
                p.drawRoundedRect(QRectF(cx - slot_w * 0.40, 12, slot_w * 0.80, h - 22), 7, 7)

            fill_c = QColor("#16A34A") if done else (QColor("#0284C7") if is_cur else (QColor("#D97706") if is_next else QColor("#64748B")))
            for m, fng in zip(st["midis"], st["fingers"]):
                ny = self._y_for_midi(m, e4_y, step_h)
                if m <= 61:
                    p.setPen(QPen(QColor("#64748B"), 1.2))
                    p.drawLine(int(cx - 10), int(e4_y + gap), int(cx + 10), int(e4_y + gap))
                if (int(m) % 12) in (1, 3, 6, 8, 10):
                    p.setPen(fill_c)
                    p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                    p.drawText(QRectF(cx - 19, ny - 9, 12, 18), Qt.AlignmentFlag.AlignCenter, "♯")
                p.setBrush(fill_c)
                p.setPen(QPen(fill_c.darker(120), 1.4))
                p.drawEllipse(QRectF(cx - 6.0, ny - 4.5, 12.0, 9.0))
                p.drawLine(int(cx + 5.5), int(ny), int(cx + 5.5), int(ny - 26))

            f_txt = "+".join(str(x) for x in st["fingers"])
            p.setPen(QColor("#15803D") if done else (QColor("#0369A1") if is_cur else QColor("#64748B")))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            p.drawText(QRectF(cx - 32, h - 20, 64, 16), Qt.AlignmentFlag.AlignCenter, f"п.{f_txt}")

def _build_tech_steps(mode: int, root_pc: int, is_minor: bool):
    base = 60 + root_pc
    if base > 67:
        base -= 12
    ivs = (0, 2, 3, 5, 7, 8, 10, 12) if is_minor else (0, 2, 4, 5, 7, 9, 11, 12)
    if mode == 0:  # Гамма вверх и вниз с подкладыванием 1-го пальца
        up = [base + x for x in ivs]
        dn = list(reversed(up[:-1]))
        notes = up + dn
        fngs = [1, 2, 3, 1, 2, 3, 4, 5, 4, 3, 2, 1, 3, 2, 1]
        return [{"midis": [n], "fingers": [f]} for n, f in zip(notes, fngs)]
    elif mode == 1:  # Арпеджио на 2 октавы
        tri = (0, 3, 7) if is_minor else (0, 4, 7)
        arp = [base + x for x in tri] + [base + 12 + x for x in tri] + [base + 24]
        full = arp + list(reversed(arp[:-1]))
        fngs = [1, 2, 3, 1, 2, 3, 5, 3, 2, 1, 3, 2, 1]
        return [{"midis": [n], "fingers": [f]} for n, f in zip(full, fngs)]
    elif mode == 2:  # Координация рук (левая держит квинту/пульс, правая ведёт мелодию)
        lh_root = base - 12
        lh_fifth = lh_root + 7
        mel = [base + ivs[k] for k in (0, 2, 4, 2, 5, 4, 2, 0)]
        steps = []
        for idx, mn in enumerate(mel):
            bn = lh_root if (idx % 2 == 0) else lh_fifth
            steps.append({"midis": [bn, mn], "fingers": [5 if idx % 2 == 0 else 1, (idx % 4) + 1]})
        return steps
    else:  # Чтение с листа (Look-Ahead) в выбранной тональности
        pool = [base + x for x in ivs] + [base + 12 + x for x in ivs[:4]]
        return [{"midis": [random.choice(pool)], "fingers": [random.choice((1, 2, 3, 4, 5))]} for _ in range(16)]
class CircleTechPanel(QFrame):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setObjectName("CircleTechPanel")
        self.setMinimumHeight(310)
        self.setStyleSheet("""
            QFrame#CircleTechPanel { background:#F8FAFC; border:1.5px solid #CBD5E1; border-radius:12px; color:#0F172A; font-family:'Segoe UI',Arial; }
            QFrame#CircleTechPanel QLabel { color:#0F172A; background:transparent; }
            QFrame#CircleTechPanel QComboBox { background:#FFFFFF; color:#0F172A; border:1.5px solid #94A3B8; border-radius:8px; padding:5px 10px; font-weight:600; }
            QFrame#CircleTechPanel QPushButton { background:#EFF6FF; color:#0369A1; border:1.5px solid #93C5FD; border-radius:8px; padding:6px 14px; font-weight:700; }
            QFrame#CircleTechPanel QPushButton:hover { background:#DBEAFE; }
        """)
        root = QHBoxLayout(self); root.setContentsMargins(12, 10, 12, 10); root.setSpacing(14)

        self.circle = CircleOfFifthsWidget(self._on_key_selected)
        root.addWidget(self.circle)

        right = QVBoxLayout(); right.setSpacing(8)
        top = QHBoxLayout()
        lbl_t = QLabel("🎯 Квинтовый круг и Техника"); lbl_t.setStyleSheet("font-size:15px;font-weight:800;color:#0369A1;")
        self.mode_cb = QComboBox()
        self.mode_cb.addItems(("1. Гаммы (с аппликатурой 1–5)", "2. Арпеджио (2 октавы)", "3. Координация и независимость рук", "4. Чтение с листа (Look-Ahead)"))
        self.mode_cb.currentIndexChanged.connect(lambda _i: self._reload_exercise())
        self.chk_hl = QCheckBox("Подсветка клавиш"); self.chk_hl.setChecked(True)
        self.chk_hl.toggled.connect(lambda _c: self._sync_keyboard())
        b_restart = QPushButton("↻ Заново"); b_restart.clicked.connect(self._reload_exercise)
        b_close = QPushButton("✕"); b_close.setFixedSize(30, 30)
        b_close.setStyleSheet("background:#FEE2E2;color:#DC2626;border:1.5px solid #FCA5A5;border-radius:7px;padding:0;font-weight:800;")
        b_close.clicked.connect(self.close_panel)
        top.addWidget(lbl_t); top.addSpacing(8); top.addWidget(self.mode_cb); top.addWidget(self.chk_hl); top.addWidget(b_restart); top.addStretch(1); top.addWidget(b_close)
        right.addLayout(top)

        self.lbl_info = QLabel("")
        self.lbl_info.setStyleSheet("font-size:13px;font-weight:700;color:#1E3A8A;background:#EFF6FF;padding:7px 12px;border-radius:8px;border:1px solid #BFDBFE;")
        right.addWidget(self.lbl_info)

        self.staff = TechStaffWidget()
        right.addWidget(self.staff)
        root.addLayout(right, 1)

        self.cur_idx = 0
        self.held_now = set()
        self.step_t0 = time.monotonic()
        self._keep_tmr = QTimer(self)
        self._keep_tmr.timeout.connect(self._keep_keys_lit)
        self._install_steady_key_guard()
        self._hook_audio()
        self._reload_exercise()

    def _install_steady_key_guard(self):
        kb = getattr(self.win, "keyboard", None)
        if kb is None or getattr(kb, "_v3_circle_guard_ok", False):
            return
        kb._v3_circle_guard_ok = True
        _orig_set_act = kb.set_active_notes
        def _steady_set_act(all_n=None, lh_n=None, rh_n=None, *a, **kw):
            hold = getattr(self.win, "_v3_circle_hold_notes", None)
            if self.isVisible() and self.chk_hl.isChecked() and hold:
                s_all = set(all_n or ()) | set(hold)
                s_lh = set(lh_n or ()) | {x for x in hold if x < 60}
                s_rh = set(rh_n or ()) | {x for x in hold if x >= 60}
                return _orig_set_act(s_all, s_lh, s_rh, *a, **kw)
            return _orig_set_act(all_n, lh_n, rh_n, *a, **kw)
        kb.set_active_notes = _steady_set_act

    def _keep_keys_lit(self):
        if not self.isVisible() or not self.chk_hl.isChecked() or self.cur_idx >= len(self.steps):
            return
        st = self.steps[self.cur_idx]
        kb = getattr(self.win, "keyboard", None)
        if kb is not None and hasattr(kb, "set_active_notes"):
            try:
                ns = set(st["midis"])
                kb.set_active_notes(ns, ns, set())
                f_map = {int(m): (int(f), "#0284C7") for m, f in zip(st["midis"], st["fingers"])}
                self.win._hanon_finger_map = f_map
                kb.update()
            except Exception:
                pass

    def _hook_audio(self):
        kb = getattr(self.win, "keyboard", None)
        if kb is not None and hasattr(kb, "note_pressed") and not getattr(kb, "_v3_circ_sig_ok", False):
            kb._v3_circ_sig_ok = True
            try:
                kb.note_pressed.connect(lambda m: self._on_note_played(int(m)) if self.isVisible() else None)
            except Exception:
                pass
        if hasattr(self.win, "_on_midi_note_on") and callable(self.win._on_midi_note_on):
            _orig_cm = self.win._on_midi_note_on
            def _circ_midi_on(note, vel=85, ch=0, *a, **kw):
                res = _orig_cm(note, vel, ch, *a, **kw)
                if self.isVisible():
                    self._on_note_played(int(note))
                return res
            self.win._on_midi_note_on = _circ_midi_on

        ae = getattr(self.win, "audio", None)
        if ae is None or getattr(ae, "_v3_circle_hooked", False):
            return
        ae._v3_circle_hooked = True
        orig_on = ae.note_on
        def _wrapped_on(midi_p, vel=90, *a, **kw):
            res = orig_on(midi_p, vel, *a, **kw)
            if self.isVisible():
                self._on_note_played(int(midi_p))
            return res
        ae.note_on = _wrapped_on

    def _on_key_selected(self, idx: int, is_min: bool):
        self._reload_exercise()

    def _reload_exercise(self):
        info = CIRCLE_KEYS[self.circle.sel_idx]
        is_min = self.circle.is_minor
        k_name = f"{info[1]} (минор)" if is_min else f"{info[0]} (мажор)"
        r_pc = info[3] if is_min else info[2]
        chords_str = " - ".join(str(x) for x in info[-1])
        self.steps = _build_tech_steps(self.mode_cb.currentIndex(), r_pc, is_min)
        self.cur_idx = 0
        self.held_now = set()
        self.step_t0 = time.monotonic()
        self.lbl_info.setText(f"🎼 Тональность: {k_name} | Знаки: {info[4]} | Родственные аккорды: {chords_str}")
        self._sync_keyboard()

    def _sync_keyboard(self):
        if self.cur_idx < len(self.steps):
            st = self.steps[self.cur_idx]
            self.staff.set_steps(self.steps, self.cur_idx, look_ahead=True)
            kb = getattr(self.win, "keyboard", None)
            if kb is not None and hasattr(kb, "set_active_notes"):
                try:
                    if self.chk_hl.isChecked():
                        ns = set(st["midis"])
                        self.win._v3_circle_hold_notes = ns
                        kb.set_active_notes(ns, ns, set())
                        # ???????? ?????? ??????? (1-5) ?? ??????? ??????? ??? ????????? ???????????
                        if hasattr(self.win, "_hanon_finger_map"):
                            f_map = {int(m): (int(f), "#0284C7") for m, f in zip(st["midis"], st["fingers"])}
                            self.win._hanon_finger_map = f_map
                            kb.update()
                    else:
                        self.win._v3_circle_hold_notes = None
                        kb.set_active_notes(set(), set(), set())
                        if hasattr(self.win, "_hanon_finger_map"):
                            self.win._hanon_finger_map = {}
                            kb.update()
                except Exception:
                    pass

    def _on_note_played(self, m: int):
        if self.cur_idx >= len(self.steps):
            return
        req = set(self.steps[self.cur_idx]["midis"])
        if m in req:
            self.held_now.add(m)
            if req.issubset(self.held_now):
                dt_ms = int((time.monotonic() - self.step_t0) * 1000)
                badge = "⚡ Идеально (<50 мс)" if dt_ms < 50 else ("✅ Хорошо (<300 мс)" if dt_ms < 300 else f"⏱ {dt_ms} мс")
                self.cur_idx += 1
                self.held_now = set()
                self.step_t0 = time.monotonic()
                if self.cur_idx >= len(self.steps):
                    self.lbl_info.setText(f"🏆 Упражнение пройдено! Точность последнего шага: {badge}")
                    self.staff.set_steps(self.steps, self.cur_idx, look_ahead=False)
                    self.win._v3_circle_hold_notes = None
                    kb = getattr(self.win, 'keyboard', None)
                    if hasattr(self.win, '_hanon_finger_map'): self.win._hanon_finger_map = {}
                    if kb is not None and hasattr(kb, 'set_active_notes'):
                        try: kb.set_active_notes(set(), set(), set()); kb.update()
                        except Exception: pass
                else:
                    self._sync_keyboard()

    def close_panel(self):
        self.win._v3_circle_hold_notes = None
        self.hide()
        _set_main_score_area_visible(self.win, True)
        kb = getattr(self.win, "keyboard", None)
        if hasattr(self.win, "_hanon_finger_map"):
            self.win._hanon_finger_map = {}
        if kb is not None and hasattr(kb, "set_active_notes"):
            try: kb.set_active_notes(set(), set(), set()); kb.update()
            except Exception: pass

def _set_main_score_area_visible(win, vis: bool):
    for attr in ("chord_left_label", "chord_right_label"):
        lbl = getattr(win, attr, None)
        if lbl is not None:
            try: lbl.setMaximumHeight(0); lbl.hide()
            except Exception: pass
    # ????????/?????????? ??????????? ??????? ??????? ?????, ????? ????????? ???? ??????? ?? ????? ????? ??? ???????????
    kb = getattr(win, "keyboard", None)
    cw = win.centralWidget()
    if cw is not None and cw.layout() is not None:
        lay = cw.layout()
        for i in range(lay.count()):
            it = lay.itemAt(i)
            w = it.widget() if it is not None else None
            if w is None:
                continue
            cname = type(w).__name__.lower()
            if w is getattr(win, "_v3_circle_panel", None) or w is getattr(win, "_v3_practice_bar", None):
                continue
            if w is kb or "keyboard" in cname or (kb is not None and w.isAncestorOf(kb)):
                continue
            try:
                w.setVisible(vis)
            except Exception:
                pass

def open_circle_tech(win):
    pnl = getattr(win, "_v3_circle_panel", None)
    if pnl is None:
        pnl = CircleTechPanel(win)
        win._v3_circle_panel = pnl
        cw = win.centralWidget()
        if cw is not None and cw.layout() is not None:
            cw.layout().insertWidget(0, pnl)
        if not getattr(win, "_v3_circle_autoclose_ok", False):
            win._v3_circle_autoclose_ok = True
            if hasattr(win, "_open_path") and callable(win._open_path):
                _orig_op = win._open_path
                def _circle_safe_open(path, *a, **kw):
                    if pnl.isVisible():
                        pnl.close_panel()
                    return _orig_op(path, *a, **kw)
                win._open_path = _circle_safe_open
            for act in win.findChildren(QAction):
                t = (act.text() or "").replace("&", "").lower()
                if any(k in t for k in ("???????", "open", "??", "????????", "??????????", "?????", "????", "???????")):
                    act.triggered.connect(lambda _c=False, pl=pnl: pl.close_panel() if pl.isVisible() else None)
    _set_main_score_area_visible(win, False)
    pnl.show()
    pnl._reload_exercise()

def attach_circle_tech(win):
    if win is None or getattr(win, "_v3_circle_attached", False):
        return
    win._v3_circle_attached = True
    mb = win.menuBar()
    if mb is not None:
        act = QAction("🎯 Квинтовый круг и Техника", win)
        act.triggered.connect(lambda _c=False, w=win: open_circle_tech(w))
        mb.addAction(act)