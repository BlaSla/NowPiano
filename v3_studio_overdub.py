import time, math
from PyQt6.QtCore import Qt, QTimer, QRectF, QMarginsF
from PyQt6.QtGui import QColor, QPainter, QPen, QBrush, QFont, QPdfWriter, QPageSize, QAction
from PyQt6.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox

# === V4 NATIVE OVERDUB RECORDER ===
def _attach_v3_studio_overdub(win):
    mr = getattr(win, "midi_recorder", None)
    sv = getattr(win, "staff_view", None)
    if mr is None or sv is None or getattr(win, "_v3_native_od_ok", False):
        return
    win._v3_native_od_ok = True

    import time
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QColor, QPainter, QPen

    mr._v3_base_recs = []
    mr._v3_done_recs = []
    mr._v3_open = {}
    mr._v3_anchor = 0.0
    mr._v3_t0 = 0.0
    mr._v3_wait = False
    win._v3_hits = []
    win._v3_drag = False

    def _events_to_records(ev_list):
        recs = []
        for e in (ev_list or []):
            st = float(getattr(e, "time_seconds", getattr(e, "start", 0.0)))
            du = max(0.08, float(getattr(e, "duration", 0.25)))
            notes = getattr(e, "notes", None)
            if notes:
                for m in notes:
                    recs.append({"note": int(m), "start": st, "duration": du})
            elif hasattr(e, "midi"):
                recs.append({"note": int(getattr(e, "midi", 60)), "start": st, "duration": du})
        return recs

    # Keep a single persistent master list of all score records across multiple recording passes!
    win._v3_master_records = None
    win._v3_last_loaded_sig = None

    def _score_sig(ev_list):
        if not ev_list:
            return (0, 0.0)
        first = next(iter(ev_list))
        last = ev_list[-1]
        return (len(ev_list), round(float(getattr(first, "time_seconds", 0.0)), 3), round(float(getattr(last, "time_seconds", 0.0)), 3))

    def _ensure_master_records():
        cur_evs = getattr(win, "events", None) or []
        if win._v3_master_records is None:
            win._v3_master_records = _events_to_records(cur_evs)
            win._v3_last_loaded_sig = _score_sig(cur_evs)
        elif getattr(mr, "state", "stopped") == "stopped":
            # Detect if user opened a brand-new file or pressed Clear
            if len(cur_evs) == 0 and len(win._v3_master_records) > 0 and getattr(win, "_v3_explicit_clear", False):
                win._v3_master_records = []
                win._v3_explicit_clear = False
            elif len(cur_evs) > 0 and _score_sig(cur_evs) != win._v3_last_loaded_sig and not getattr(win, "_v3_has_overdubs", False):
                win._v3_master_records = _events_to_records(cur_evs)
                win._v3_last_loaded_sig = _score_sig(cur_evs)
        return [dict(r) for r in win._v3_master_records]

    def _cur_t():
        if getattr(mr, "state", "stopped") != "recording" or mr._v3_wait:
            return float(mr._v3_anchor)
        return float(mr._v3_anchor + (time.monotonic() - mr._v3_t0))

    def _all_records():
        out = [dict(r) for r in mr._v3_base_recs]
        out.extend(dict(r) for r in mr._v3_done_recs)
        now_t = _cur_t()
        for m, info in list(mr._v3_open.items()):
            du = info["target_du"] if info["target_du"] is not None else max(0.14, now_t - info["st"])
            out.append({"note": int(m), "start": float(info["st"]), "duration": float(du)})
        out.sort(key=lambda r: (r["start"], r["note"]))
        return out
    def _hits_under_line(pos_s, tol=0.065):
        best_dist = tol
        best_ev = None
        for e in (getattr(win, "events", []) or []):
            st = float(getattr(e, "time_seconds", getattr(e, "start", 0.0)))
            d = abs(st - pos_s)
            if d <= best_dist:
                best_dist = d
                best_ev = e
        if best_ev is None:
            return []
        st = float(getattr(best_ev, "time_seconds", getattr(best_ev, "start", 0.0)))
        du = max(0.08, float(getattr(best_ev, "duration", 0.25)))
        notes = list(getattr(best_ev, "notes", None) or ([int(getattr(best_ev, "midi", 60))] if hasattr(best_ev, "midi") else []))
        return [(st, du, int(m)) for m in notes]

    def _update_line_highlights(pos_s=None):
        p = float(pos_s if pos_s is not None else getattr(win, "position", 0.0) or 0.0)
        hits = _hits_under_line(p)
        win._v3_hits = hits
        all_m = {m for _, _, m in hits}
        r_m = {m for m in all_m if m >= 60}
        l_m = {m for m in all_m if m < 60}
        try: sv.set_position(p, all_m, r_m, l_m)
        except Exception: pass
        kb = getattr(win, "keyboard", None)
        if kb is not None:
            try: kb.set_active_notes(all_m, r_m, l_m)
            except Exception: pass
            kb.update()
        sv.update()

    def _clear_kb_lights():
        kb = getattr(win, "keyboard", None)
        if kb is not None:
            try: kb.set_active_notes(set(), set(), set())
            except Exception: pass
            try: kb.set_midi_notes(set())
            except Exception: pass
            kb._pressed_note = None
            kb.update()

    orig_rec_start = getattr(win, "_record_start", None)
    def _v3_record_start(*a, **kw):
        if getattr(mr, "state", "stopped") != "stopped":
            return
        # Save existing score BEFORE native _record_start calls set_events([], 0.01)
        saved_recs = _ensure_master_records()
        cur_p = float(getattr(sv, "position", getattr(win, "position", 0.0)) or 0.0)
        if orig_rec_start:
            orig_rec_start(*a, **kw)
        mr._v3_base_recs = saved_recs
        mr._v3_done_recs = []
        mr._v3_open.clear()
        mr._v3_anchor = cur_p
        mr._v3_t0 = 0.0
        mr._v3_wait = True
        win.position = cur_p
        if hasattr(win, "_refresh_live_score"):
            win._refresh_live_score()
        sv.setVisible(True)
        sv._live_recording = True
        win.position = cur_p
        sv.duration = max(float(getattr(sv, "duration", 0.0) or 0.0), cur_p + 2.0)
        try: sv.set_position(cur_p)
        except Exception: pass
        _update_line_highlights(cur_p)

    win._record_start = _v3_record_start
    type(win)._record_start = lambda self, *a, **kw: _v3_record_start()
    def _v3_record_stop(*a, **kw):
        if getattr(mr, "state", "stopped") != "recording":
            return
        now_t = _cur_t()
        for m, info in list(mr._v3_open.items()):
            du = info["target_du"] if info["target_du"] is not None else max(0.16, now_t - info["st"])
            mr._v3_done_recs.append({"note": int(m), "start": info["st"], "duration": float(du)})
        mr._v3_open.clear()
        merged_all = _all_records()
        win._v3_master_records = [dict(r) for r in merged_all]
        win._v3_has_overdubs = True
        mr._v3_base_recs = [dict(r) for r in merged_all]
        mr._v3_done_recs = []
        mr._v3_anchor = now_t
        mr._v3_wait = False
        if hasattr(win, "_refresh_live_score"):
            win._refresh_live_score()
        saved_events = list(getattr(win, "events", []) or [])
        saved_dur = max(float(getattr(win, "duration", 0.0) or 0.0), now_t + 0.5)
        win._live_midi_score_active = False
        try: mr._state = "stopped"
        except Exception: pass
        win.events = saved_events
        win.duration = saved_dur
        win.position = now_t
        sv._live_recording = False
        sv.duration = saved_dur
        sv.set_events(saved_events, saved_dur)
        try: sv.set_position(now_t)
        except Exception: pass
        sv.update()
        _restore_master_to_staff()
        _clear_kb_lights()
        from PyQt6.QtCore import QTimer as _QT
        _QT.singleShot(25, _restore_master_to_staff)
        if hasattr(win, "_update_record_button"):
            win._update_record_button()

    def _v3_record_toggle(*a, **kw):
        if getattr(mr, "state", "stopped") == "recording":
            _v3_record_stop()
        else:
            _v3_record_start()

    win._record_stop = _v3_record_stop
    win._record_toggle = _v3_record_toggle
    type(win)._record_stop = lambda self, *a, **kw: _v3_record_stop()
    type(win)._record_toggle = lambda self, *a, **kw: _v3_record_toggle()
    def _restore_master_to_staff():
        if not getattr(win, "_v3_has_overdubs", False) or not getattr(win, "_v3_master_records", None):
            return
        mr._v3_base_recs = [dict(r) for r in win._v3_master_records]
        mr._v3_done_recs = []
        mr._v3_open.clear()
        was_act = bool(getattr(win, "_live_midi_score_active", False))
        win._live_midi_score_active = True
        if hasattr(win, "_refresh_live_score"):
            win._refresh_live_score()
        win._live_midi_score_active = was_act
        sv._live_recording = False
        cur_p = float(getattr(win, "position", 0.0) or 0.0)
        sv.duration = max(float(getattr(sv, "duration", 0.0) or 0.0), cur_p + 0.5)
        try: sv.set_position(cur_p)
        except Exception: pass
        sv.update()
    win._v3_restore_master_to_staff = _restore_master_to_staff

    def _v3_mr_note_on(pitch, velocity=96, *args, **kwargs):
        if getattr(win, "_v3_drag", False) or getattr(mr, "state", "stopped") != "recording":
            return
        m = int(pitch)
        if m in mr._v3_open:
            old = mr._v3_open.pop(m)
            mr._v3_done_recs.append({"note": m, "start": old["st"], "duration": max(0.12, _cur_t() - old["st"])})

        was_w = mr._v3_wait
        cur_p = _cur_t()
        hits = _hits_under_line(cur_p) if was_w else []
        if hits:
            f_st, f_du, _ = next(iter(hits))
            mr._v3_open[m] = {"st": f_st, "target_du": f_du}
            mr._v3_anchor = f_st
            cur_p = f_st
        else:
            mr._v3_open[m] = {"st": cur_p, "target_du": None}
        if was_w:
            mr._v3_wait = False
            mr._v3_t0 = time.monotonic()
            win._v3_hits = []
            _clear_kb_lights()
        if hasattr(win, "_refresh_live_score"):
            win._refresh_live_score()
        sv.setVisible(True)
        sv._live_recording = True
        win.position = cur_p
        sv.duration = max(float(getattr(sv, "duration", 0.0) or 0.0), cur_p + 2.0)
        try: sv.set_position(cur_p)
        except Exception: pass
        sv.update()

    def _v3_mr_note_off(pitch, *args, **kwargs):
        if getattr(mr, "state", "stopped") != "recording":
            return
        m = int(pitch)
        info = mr._v3_open.pop(m, None)
        if info is not None:
            du = info["target_du"] if info["target_du"] is not None else max(0.16, _cur_t() - info["st"])
            mr._v3_done_recs.append({"note": m, "start": info["st"], "duration": float(du)})
            keep_p = _cur_t()
            if hasattr(win, "_refresh_live_score"):
                win._refresh_live_score()
            sv._live_recording = False
            win.position = keep_p
            sv.duration = max(float(getattr(sv, "duration", 0.0) or 0.0), keep_p + 2.0)
            try: sv.set_position(keep_p)
            except Exception: pass
            sv.update()

    mr.note_on = _v3_mr_note_on
    mr.note_off = _v3_mr_note_off
    mr.snapshot = lambda: _all_records()
    try:
        type(mr).duration = property(lambda self: _cur_t())
    except Exception:
        pass

    aud = getattr(win, "audio", None)
    if aud is not None and hasattr(aud, "note_on") and not getattr(aud, "_v3_nat_aud", False):
        aud._v3_nat_aud = True
        o_a_on, o_a_off = aud.note_on, getattr(aud, "note_off", None)
        def _a_on(p, v=96, *a, **kw):
            if getattr(win, "_v3_drag", False): return
            r = o_a_on(p, v, *a, **kw)
            if getattr(mr, "state", "stopped") == "recording" and int(p) not in mr._v3_open:
                _v3_mr_note_on(p, v)
            return r
        def _a_off(p, *a, **kw):
            r = o_a_off(p, *a, **kw) if o_a_off else None
            if getattr(mr, "state", "stopped") == "recording" and int(p) in mr._v3_open:
                _v3_mr_note_off(p)
            return r
        aud.note_on = _a_on
        if o_a_off: aud.note_off = _a_off

    o_pr, o_mv, o_rl, o_pt = sv.mousePressEvent, getattr(sv, "mouseMoveEvent", None), getattr(sv, "mouseReleaseEvent", None), sv.paintEvent
    def _sync_sv_cursor(x_px=None):
        if x_px is not None: sv._v3_line_x = float(x_px)
        if x_px is not None and hasattr(sv, "_time_at_x"):
            try: np = max(0.0, float(sv._time_at_x(float(x_px))))
            except Exception: np = max(0.0, float(getattr(sv, "position", win.position) or 0.0))
        else:
            np = max(0.0, float(getattr(sv, "position", win.position) or 0.0))
        win.position = np
        sv.duration = max(float(getattr(sv, "duration", 0.0) or 0.0), np + 2.0)
        sv.position = np
        if getattr(mr, "state", "stopped") == "recording":
            now_t = _cur_t()
            for m, info in list(mr._v3_open.items()):
                du = info["target_du"] if info["target_du"] is not None else max(0.14, now_t - info["st"])
                mr._v3_done_recs.append({"note": int(m), "start": info["st"], "duration": float(du)})
            mr._v3_open.clear()
            mr._v3_base_recs = _all_records()
            mr._v3_done_recs = []
            mr._v3_anchor = np
            mr._v3_wait = True
        _update_line_highlights(np)

    def _sv_p(ev):
        was_live = bool(getattr(sv, "_live_recording", False))
        if ev.button() == Qt.MouseButton.LeftButton:
            win._v3_drag = True
            sv._live_recording = False
        o_pr(ev)
        if was_live: sv._live_recording = True
        if ev.button() == Qt.MouseButton.LeftButton: _sync_sv_cursor(ev.position().x())
    def _sv_m(ev):
        was_live = bool(getattr(sv, "_live_recording", False))
        if getattr(win, "_v3_drag", False): sv._live_recording = False
        if o_mv: o_mv(ev)
        if was_live: sv._live_recording = True
        if getattr(win, "_v3_drag", False): _sync_sv_cursor(ev.position().x())
    def _sv_r(ev):
        if o_rl: o_rl(ev)
        if getattr(win, "_v3_drag", False): _sync_sv_cursor(ev.position().x())
        win._v3_drag = False
    def _pos_to_x_px(pos_s):
        if hasattr(sv, "_time_at_x"):
            try:
                lo, hi = 0.0, float(max(1, sv.width()))
                for _ in range(16):
                    mid = 0.5 * (lo + hi)
                    if float(sv._time_at_x(mid)) < pos_s: lo = mid
                    else: hi = mid
                return 0.5 * (lo + hi)
            except Exception: pass
        return 75.0

    def _staff_geom():
        h = float(sv.height())
        line_gap = 11.0
        staff_h = line_gap * 4.0
        top = 66.0
        treble_y = top + 8.0
        bass_y = top + staff_h + 128.0
        if (bass_y + staff_h) > (h - 18.0):
            line_gap = max(7.0, (h - top - 80.0) / 12.0)
            staff_h = line_gap * 4.0
            treble_y = top + 8.0
            bass_y = top + staff_h + 128.0
        return line_gap, treble_y, bass_y

    def _merge_chord_events_for_render():
        evs = getattr(win, "events", None)
        if not evs or len(evs) < 2:
            return
        # Merge same-hand events at the same time_seconds (<= 0.035s) into single chord NoteEvents
        # so StaffTimelineView's native chord label stacker draws them cleanly without overlapping!
        sorted_evs = sorted(evs, key=lambda e: (getattr(e, "hand", "R"), float(getattr(e, "time_seconds", 0.0))))
        merged = []
        i = 0
        changed = False
        while i < len(sorted_evs):
            base = sorted_evs[i]
            h0 = getattr(base, "hand", "R")
            t0 = float(getattr(base, "time_seconds", 0.0))
            j = i + 1
            while j < len(sorted_evs) and getattr(sorted_evs[j], "hand", "R") == h0 and abs(float(getattr(sorted_evs[j], "time_seconds", 0.0)) - t0) <= 0.035:
                j += 1
            if (j - i) > 1:
                changed = True
                all_notes = []
                all_names = {}
                max_dur = float(getattr(base, "duration", 0.25))
                for k_ev in sorted_evs[i:j]:
                    for m in (getattr(k_ev, "notes", None) or ()):
                        if int(m) not in all_notes:
                            all_notes.append(int(m))
                    nn = getattr(k_ev, "note_names", None)
                    if isinstance(nn, dict):
                        all_names.update(nn)
                    max_dur = max(max_dur, float(getattr(k_ev, "duration", 0.25)))
                all_notes.sort()
                base.notes = all_notes
                base.note_names = all_names
                base.duration = max_dur
            merged.append(base)
            i = j
        if changed:
            merged.sort(key=lambda e: float(getattr(e, "time_seconds", 0.0)))
            win.events = merged
            sv.events = merged

    def _sv_pt(ev):
        _merge_chord_events_for_render()
        o_pt(ev)
        hits = getattr(win, "_v3_hits", [])
        if hits and hasattr(sv, "_pitch_y") and hasattr(sv, "_time_at_x"):
            line_gap, treble_y, bass_y = _staff_geom()
            pos_s = float(getattr(win, "position", 0.0) or 0.0)
            cx = getattr(sv, "_v3_line_x", None) or getattr(sv, "_last_drag_x", None) or _pos_to_x_px(pos_s)
            p = QPainter(sv)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            p.setPen(QPen(QColor("#F59E0B"), 2.5)); p.setBrush(QColor(251, 191, 36, 130))
            for _, _, m in hits:
                try:
                    mi = int(m)
                    clef = "treble" if mi >= 60 else "bass"
                    y_top = treble_y if mi >= 60 else bass_y
                    ny = float(sv._pitch_y(mi, clef, y_top, line_gap))
                    p.drawEllipse(int(cx - 10), int(ny - 8), 20, 16)
                except Exception:
                    pass
            p.end()
    sv.mousePressEvent, sv.mouseMoveEvent, sv.mouseReleaseEvent, sv.paintEvent = _sv_p, _sv_m, _sv_r, _sv_pt
































    from PyQt6.QtWidgets import QPushButton
    def _v3_clear_staff():
        if hasattr(win, '_toolbar_stop'):
            try: win._toolbar_stop()
            except Exception: pass
        win._v3_master_records = []
        win._v3_has_overdubs = False
        win._v3_explicit_clear = True
        win.events, win.duration, win.position, win._next_event_idx = [], 0.0, 0.0, 0
        if hasattr(win, '_set_display_view'):
            try: win._set_display_view('staff')
            except Exception: pass
        sv.setVisible(True)
        sv.set_events([], 0.0)
        sv.update()

    for b in win.findChildren(QPushButton):
        t = (b.text() or '').strip().lower()
        tt = (b.toolTip() or '').strip().lower()
        if 'запис' in t or 'record' in t or 'запис' in tt or 'record' in tt:
            try: b.clicked.disconnect()
            except Exception: pass
            b.clicked.connect(lambda: _v3_record_toggle())
            par = b.parentWidget()
            if par is not None and par.layout() is not None and not getattr(win, '_v3_clear_btn_added', False):
                win._v3_clear_btn_added = True
                btn_clr = QPushButton('Очистить')
                btn_clr.setFixedHeight(max(28, b.height()))
                btn_clr.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_clr.setStyleSheet('QPushButton{background:#334155;color:#F8FAFC;border:1px solid #475569;border-radius:8px;padding:4px 12px;font-weight:700;}QPushButton:hover{background:#475569;}')
                btn_clr.clicked.connect(_v3_clear_staff)
                par.layout().addWidget(btn_clr)
            break


    # Находим кнопку Запись по её точному objectName='btn_record' и добавляем рядом кнопку Очистить
    from PyQt6.QtWidgets import QPushButton, QToolBar
    rec_btn = win.findChild(QPushButton, 'btn_record')
    if rec_btn is not None and not getattr(win, '_v3_clr_bar_added', False):
        win._v3_clr_bar_added = True
        win._v3_rec_btn = rec_btn
        try: rec_btn.clicked.disconnect()
        except Exception: pass
        rec_btn.clicked.connect(lambda _chk=False: _v3_record_toggle())

        btn_clr = QPushButton('Очистить')
        btn_clr.setObjectName('btn_clear_score')
        btn_clr.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clr.setStyleSheet('QPushButton{background:#334155;color:#F8FAFC;border:1px solid #475569;border-radius:10px;padding:4px 12px;font-weight:700;}QPushButton:hover{background:#475569;}')
        btn_clr.clicked.connect(_v3_clear_staff)

        tb = next(iter(win.findChildren(QToolBar)), None)
        loop_btn = win.findChild(QPushButton, 'btn_loop')
        if tb is not None and loop_btn is not None:
            target_act = None
            for a in tb.actions():
                if tb.widgetForAction(a) is loop_btn:
                    target_act = a
                    break
            if target_act is not None:
                tb.insertWidget(target_act, btn_clr)
            else:
                tb.addWidget(btn_clr)
        elif tb is not None:
            tb.addWidget(btn_clr)

    _t = QTimer(win)
    def _tk():
        st = getattr(mr, 'state', 'stopped')

        # Плавная пульсация красной кнопки Запись во время активной записи
        rb = getattr(win, '_v3_rec_btn', None)
        if rb is not None:
            if st == 'recording':
                _w = 0.5 + 0.5 * math.sin(time.monotonic() * 5.0)
                _r = int(155 + 95 * _w)
                _gb = int(20 + 35 * _w)
                rb.setStyleSheet(f'QPushButton{{background:rgb({_r},{_gb},{_gb});color:#FFF;border:2px solid #FCA5A5;border-radius:10px;}}')
            else:
                rb.setStyleSheet('')

        if st == 'stopped' and getattr(win, '_v3_has_overdubs', False) and getattr(win, '_v3_master_records', None):
            cur_n = sum(len(getattr(e, 'notes', None) or ()) for e in (getattr(win, 'events', None) or []))
            if cur_n < len(win._v3_master_records) and hasattr(win, '_v3_restore_master_to_staff'):
                win._v3_restore_master_to_staff()
        elif st == 'recording' and not getattr(mr, '_v3_wait', True):
            sv._v3_line_x = None
            cp = float(getattr(mr, '_v3_anchor', 0.0) + (time.monotonic() - getattr(mr, '_v3_t0', 0.0)))
            win.position = cp
            sv.duration = max(float(getattr(sv, 'duration', 0.0) or 0.0), cp + 2.0)
            try: sv.set_position(cp, set(), set(), set())
            except Exception: pass
            sv.update()
    _t.timeout.connect(_tk)
    _t.start(45)

def hook_studio_overdub():
    tmr = QTimer()
    def _try():
        app = QApplication.instance()
        if app is None: return
        for w in app.topLevelWidgets():
            if isinstance(w, QMainWindow) and hasattr(w, 'staff_view') and hasattr(w, 'midi_recorder'):
                _attach_v3_studio_overdub(w)
                tmr.stop()
                return
    tmr.timeout.connect(_try)
    tmr.start(150)
