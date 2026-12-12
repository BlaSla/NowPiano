import bisect, time
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
)

NOTE_NAMES_RU = ["До", "До♯", "Ре", "Ре♯", "Ми", "Фа", "Фа♯", "Соль", "Соль♯", "Ля", "Ля♯", "Си"]

def _fmt_note(m: int) -> str:
    return f"{NOTE_NAMES_RU[int(m) % 12]}{(int(m) // 12) - 1}"

def _fmt_sec(sec: float) -> str:
    s = max(0, int(round(float(sec or 0.0))))
    return f"{s // 60:02d}:{s % 60:02d}"

class PracticeStudioBar(QFrame):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setObjectName("PracticeStudioBar")
        self.setStyleSheet("""
            QFrame#PracticeStudioBar { background:#F8FAFC; border:1.5px solid #CBD5E1; border-radius:11px; color:#0F172A; font-family:'Segoe UI',Arial; }
            QFrame#PracticeStudioBar QLabel { color:#0F172A; background:transparent; font-weight:600; }
            QFrame#PracticeStudioBar QComboBox { background:#FFFFFF; color:#0F172A; border:1.5px solid #94A3B8; border-radius:8px; padding:4px 9px; font-weight:600; }
            QFrame#PracticeStudioBar QPushButton { background:#EFF6FF; color:#0369A1; border:1.5px solid #93C5FD; border-radius:8px; padding:5px 11px; font-weight:700; }
            QFrame#PracticeStudioBar QPushButton:hover { background:#DBEAFE; }
            QFrame#PracticeStudioBar QPushButton:checked { background:#0284C7; color:#FFFFFF; border-color:#0284C7; }
        """)
        lay = QVBoxLayout(self); lay.setContentsMargins(12, 8, 12, 8); lay.setSpacing(6)
        row1 = QHBoxLayout()

        lbl_t = QLabel("⏳ Практика: Режим ожидания и Петля A–B")
        lbl_t.setStyleSheet("font-size:14px;font-weight:800;color:#0369A1;")
        row1.addWidget(lbl_t); row1.addSpacing(8)

        self.chk_wait = QCheckBox("⏳ Режим ожидания (Wait)")
        self.chk_wait.setChecked(True)
        row1.addWidget(self.chk_wait)

        self.hand_cb = QComboBox()
        self.hand_cb.addItems(("👐 Учу обе руки", "👉 Только правая (левая играет)", "👈 Только левая (правая играет)"))
        row1.addWidget(self.hand_cb)

        self.btn_a = QPushButton("📍 Точка A: 00:00")
        self.btn_b = QPushButton("📍 Точка B: Конец")
        self.btn_loop = QPushButton("🔁 Петля A–B: ВЫКЛ")
        self.btn_loop.setCheckable(True)
        self.btn_clr_ab = QPushButton("Сброс A–B")

        self.btn_a.clicked.connect(self._set_point_a)
        self.btn_b.clicked.connect(self._set_point_b)
        self.btn_loop.toggled.connect(self._toggle_loop)
        self.btn_clr_ab.clicked.connect(self._clear_ab)

        row1.addWidget(self.btn_a); row1.addWidget(self.btn_b); row1.addWidget(self.btn_loop); row1.addWidget(self.btn_clr_ab)
        row1.addStretch(1)

        btn_x = QPushButton("✕"); btn_x.setFixedSize(28, 28)
        btn_x.setStyleSheet("background:#FEE2E2;color:#DC2626;border:1.5px solid #FCA5A5;border-radius:7px;padding:0;font-weight:800;")
        btn_x.clicked.connect(self.close_bar)
        row1.addWidget(btn_x)
        lay.addLayout(row1)

        self.lbl_status = QLabel("ℹ️ Откройте любую партитуру и нажмите ▶ Play: в Режиме ожидания ноты будут ждать нажатия ваших клавиш!")
        self.lbl_status.setStyleSheet("font-size:13px;font-weight:700;color:#1E3A8A;background:#EFF6FF;padding:6px 10px;border-radius:8px;border:1px solid #BFDBFE;")
        lay.addWidget(self.lbl_status)

        self.loop_a = None
        self.loop_b = None
        self.waiting_notes = set()
        self.held_notes = set()
        self.wait_started_t = 0.0
        self.last_waited_idx = -1
        self.hits_perfect = 0
        self.hits_good = 0
        self.hits_total = 0

        self._install_hooks()
    def _set_point_a(self):
        pos = float(getattr(self.win, "position", 0.0) or 0.0)
        self.loop_a = pos
        self.btn_a.setText(f"📍 Точка A: {_fmt_sec(pos)}")
        if self.loop_b is not None and self.loop_b <= self.loop_a:
            self.loop_b = None
            self.btn_b.setText("📍 Точка B: Конец")

    def _set_point_b(self):
        pos = float(getattr(self.win, "position", 0.0) or 0.0)
        if pos > 0.2:
            self.loop_b = pos
            self.btn_b.setText(f"📍 Точка B: {_fmt_sec(pos)}")
            if not self.btn_loop.isChecked():
                self.btn_loop.setChecked(True)

    def _toggle_loop(self, checked: bool):
        self.btn_loop.setText("🔁 Петля A–B: ВКЛ" if checked else "🔁 Петля A–B: ВЫКЛ")

    def _clear_ab(self):
        self.loop_a = None
        self.loop_b = None
        self.btn_a.setText("📍 Точка A: 00:00")
        self.btn_b.setText("📍 Точка B: Конец")
        self.btn_loop.setChecked(False)

    def _event_matches_hand(self, ev) -> bool:
        h_mode = self.hand_cb.currentIndex()
        if h_mode == 0:
            return True
        h_raw = str(getattr(ev, "hand", "") or "").strip().upper()
        ns = list(getattr(ev, "notes", None) or ())
        top_m = max(ns) if ns else 60
        is_left = h_raw.startswith("L") or h_raw == "2" or (not h_raw.startswith("R") and h_raw != "1" and top_m < 60)
        return (not is_left) if h_mode == 1 else is_left

    def _jump_to(self, sec: float):
        evs = getattr(self.win, "events", None) or []
        times = [float(getattr(e, "time_seconds", 0.0) or 0.0) for e in evs]
        idx = bisect.bisect_left(times, max(0.0, float(sec)))
        self.win.position = max(0.0, float(sec))
        self.win._next_event_idx = idx
        self.last_waited_idx = idx - 1
        self.waiting_notes = set()
        self.held_notes = set()

    def _install_hooks(self):
        if getattr(self.win, "_v3_prac_hooked", False):
            return
        self.win._v3_prac_hooked = True

        # 1. Перехватываем нажатия клавиш пианино / MIDI для снятия паузы ожидания и замера точности
        ae = getattr(self.win, "audio", None)
        if ae is not None and hasattr(ae, "note_on") and callable(ae.note_on):
            _orig_on = ae.note_on
            def _prac_note_on(m, vel=90, *a, **kw):
                res = _orig_on(m, vel, *a, **kw)
                if self.isVisible() and self.waiting_notes:
                    n = int(m)
                    if n in self.waiting_notes:
                        self.held_notes.add(n)
                        if self.waiting_notes.issubset(self.held_notes):
                            dt_ms = int((time.monotonic() - self.wait_started_t) * 1000)
                            self.hits_total += 1
                            if dt_ms <= 120:
                                self.hits_perfect += 1
                                tag = f"⚡ Идеально ({dt_ms} мс)"
                            elif dt_ms <= 350:
                                self.hits_good += 1
                                tag = f"✅ Хорошо ({dt_ms} мс)"
                            else:
                                tag = f"🎹 Сыграно ({dt_ms} мс)"
                            acc = int(round(100.0 * (self.hits_perfect + self.hits_good * 0.8) / max(1, self.hits_total)))
                            self.lbl_status.setText(f"{tag} | Точность ритма: {acc}% ({self.hits_total} нот)")
                            self.waiting_notes = set()
                            self.held_notes = set()
                            if hasattr(self.win, "_elapsed"):
                                try: self.win._elapsed.restart()
                                except Exception: pass
                return res
            ae.note_on = _prac_note_on

        # 2. Перехватываем _tick главного окна для Петли A-B и Режима ожидания (Wait Mode)
        if hasattr(self.win, "_tick") and callable(self.win._tick):
            _orig_tick = self.win._tick
            def _prac_tick(*a, **kw):
                if not self.isVisible():
                    return _orig_tick(*a, **kw)

                # Обработка Петли A - B
                if self.btn_loop.isChecked() and getattr(self.win, "is_playing", False):
                    a_sec = float(self.loop_a or 0.0)
                    b_sec = float(self.loop_b) if self.loop_b is not None else float(getattr(self.win, "duration", 0.0) or 0.0)
                    cur_p = float(getattr(self.win, "position", 0.0) or 0.0)
                    if b_sec > a_sec + 0.2 and cur_p >= b_sec:
                        self._jump_to(a_sec)

                # Если сейчас ждём нажатия клавиш учеником — удерживаем позицию и подсвечиваем целевые ноты
                if self.chk_wait.isChecked() and self.waiting_notes:
                    if hasattr(self.win, "_elapsed"):
                        try: self.win._elapsed.restart()
                        except Exception: pass
                    kb = getattr(self.win, "keyboard", None)
                    if kb is not None and hasattr(kb, "set_active_notes"):
                        try:
                            lh_w = {x for x in self.waiting_notes if x < 60}
                            rh_w = {x for x in self.waiting_notes if x >= 60}
                            kb.set_active_notes(self.waiting_notes, lh_w, rh_w)
                        except Exception:
                            pass
                    return None

                # Проверяем следующее событие партитуры перед его проигрыванием
                if self.chk_wait.isChecked() and getattr(self.win, "is_playing", False):
                    evs = getattr(self.win, "events", None) or []
                    idx = int(getattr(self.win, "_next_event_idx", 0) or 0)
                    cur_p = float(getattr(self.win, "position", 0.0) or 0.0)
                    if 0 <= idx < len(evs) and idx > self.last_waited_idx:
                        ev = evs[idx]
                        ev_t = float(getattr(ev, "time_seconds", 0.0) or 0.0)
                        if cur_p >= ev_t - 0.015 and self._event_matches_hand(ev):
                            ns = {int(x) for x in (getattr(ev, "notes", None) or ()) if x is not None}
                            if ns:
                                self.last_waited_idx = idx
                                self.waiting_notes = ns
                                self.held_notes = set()
                                self.wait_started_t = time.monotonic()
                                self.win.position = ev_t
                                notes_lbl = " + ".join(_fmt_note(x) for x in sorted(ns))
                                self.lbl_status.setText(f"⏳ Нажмите на клавиатуре: [ {notes_lbl} ]")
                                return None

                return _orig_tick(*a, **kw)
            self.win._tick = _prac_tick

    def close_bar(self):
        self.waiting_notes = set()
        self.held_notes = set()
        self.hide()

    def arm_first_note(self):
        evs = getattr(self.win, "events", None) or []
        if evs and not getattr(self.win, "is_playing", False):
            for idx, ev in enumerate(evs):
                if self._event_matches_hand(ev):
                    ns = {int(x) for x in (getattr(ev, "notes", None) or ()) if x is not None}
                    if ns:
                        self.win.position = float(getattr(ev, "time_seconds", 0.0) or 0.0)
                        self.win._next_event_idx = idx + 1
                        self.last_waited_idx = idx
                        self.waiting_notes = ns
                        self.held_notes = set()
                        self.wait_started_t = time.monotonic()
                        notes_lbl = " + ".join(_fmt_note(x) for x in sorted(ns))
                        self.lbl_status.setText(f"? ??????? ?????? ???? ?? ??????????: [ {notes_lbl} ]")
                        kb = getattr(self.win, "keyboard", None)
                        if kb is not None and hasattr(kb, "set_active_notes"):
                            try: kb.set_active_notes(ns, {x for x in ns if x < 60}, {x for x in ns if x >= 60})
                            except Exception: pass
                        break

def open_practice_studio(win):
    bar = getattr(win, "_v3_practice_bar", None)
    if bar is None:
        bar = PracticeStudioBar(win)
        win._v3_practice_bar = bar
        cw = win.centralWidget()
        if cw is not None and cw.layout() is not None:
            cw.layout().insertWidget(0, bar)
    bar.show()
    bar.arm_first_note()

def attach_practice_studio(win):
    if win is None or getattr(win, "_v3_prac_attached", False):
        return
    win._v3_prac_attached = True
    mb = win.menuBar()
    if mb is not None:
        act = QAction("⏳ Режим ожидания и Петля A–B", win)
        act.triggered.connect(lambda _c=False, w=win: open_practice_studio(w))
        mb.addAction(act)