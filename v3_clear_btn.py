from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QMainWindow, QPushButton, QToolBar


def _style_blue_progress(win):
    from PyQt6.QtWidgets import QProgressBar
    qss = """
    QProgressBar {
        background-color: #E2E8F0;
        border: 1px solid #CBD5E1;
        border-radius: 5px;
        text-align: center;
        color: #0F172A;
        font-weight: 700;
    }
    QProgressBar::chunk {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284C7, stop:1 #38BDF8);
        border-radius: 4px;
    }
    """
    for pb in win.findChildren(QProgressBar):
        try:
            pb.setStyleSheet(qss)
        except Exception:
            pass

def _attach_clear_button(win):
    _style_blue_progress(win)
    if getattr(win, "_v3_clear_only_ok", False):
        return
    tb = next(iter(win.findChildren(QToolBar)), None)
    if tb is None:
        return
    win._v3_clear_only_ok = True
    QTimer.singleShot(400, lambda: _dedup_and_attach_school(win))

    def _do_clear():
        _gp = getattr(win, '_v3_games_panel', None)
        if _gp is not None: _gp._close_panel()
        from PyQt6.QtWidgets import QFrame
        for _ap in win.findChildren(QFrame, "AcademyPanel"):
            try:
                if hasattr(_ap, "deactivate"):
                    _ap.deactivate()
                else:
                    _ap.hide()
            except Exception:
                pass
        if getattr(win, "_academy_panel", None) is not None:
            try:
                if hasattr(win._academy_panel, "deactivate"):
                    win._academy_panel.deactivate()
                else:
                    win._academy_panel.hide()
            except Exception:
                pass
        _sv_show = getattr(win, "staff_view", None)
        if _sv_show is not None:
            try:
                _sv_show.setVisible(True)
                _sv_show.show()
            except Exception:
                pass
        from PyQt6.QtWidgets import QFrame
        for _ap in win.findChildren(QFrame, "AcademyPanel"):
            try:
                if hasattr(_ap, "deactivate"):
                    _ap.deactivate()
                else:
                    _ap.hide()
            except Exception:
                pass
        if getattr(win, "_academy_panel", None) is not None:
            try:
                if hasattr(win._academy_panel, "deactivate"):
                    win._academy_panel.deactivate()
                else:
                    win._academy_panel.hide()
            except Exception:
                pass
        _sv_show = getattr(win, "staff_view", None)
        if _sv_show is not None:
            try:
                _sv_show.setVisible(True)
                _sv_show.show()
            except Exception:
                pass
        if hasattr(win, "_toolbar_stop"):
            try: win._toolbar_stop()
            except Exception: pass
        win._v3_master_records = []
        win._v3_has_overdubs = False
        win._v3_explicit_clear = True
        win._v3_hanon_loaded = False
        win._v3_hanon_steps = None
        win._v3_hanon_live_notes = {}
        win.events = []
        win.duration = 0.0
        win.position = 0.0
        win._next_event_idx = 0
        if hasattr(win, "_set_display_view"):
            try: win._set_display_view("staff")
            except Exception: pass
        if hasattr(win, "pdf_view") and win.pdf_view is not None:
            try: win.pdf_view.setVisible(False)
            except Exception: pass
        sv = getattr(win, "staff_view", None)
        if sv is not None:
            sv.setVisible(True)
            sv._live_recording = True
            try: sv.set_events([], 0.01)
            except Exception: pass
            try: sv.set_position(0.0)
            except Exception: pass
            sv.update()
        pr = getattr(win, "pianoroll_view", None)
        if pr is not None:
            try: pr.set_events([], 0.01, getattr(win, "current_bpm", 120.0))
            except Exception: pass
            pr.update()

    btn_clr = QPushButton("Очистить")
    btn_clr.setObjectName("btn_clear_score")
    btn_clr.setCursor(Qt.CursorShape.PointingHandCursor)
    btn_clr.setStyleSheet(
        "QPushButton{background:#334155;color:#F8FAFC;border:1px solid #475569;"
        "border-radius:10px;padding:4px 12px;font-weight:700;}"
        "QPushButton:hover{background:#475569;}"
    )
    btn_clr.clicked.connect(_do_clear)
    import v4_ui_skin
    v4_ui_skin.attach_v4_skin(win)
    import v3_music_school
    v3_music_school.attach_music_school(win)
    import v3_piano_games
    v3_piano_games.attach_piano_games(win)
    import v3_hanon_60
    v3_hanon_60.attach_hanon_virtuoso(win)
    import v3_melody_arranger
    v3_melody_arranger.attach_melody_arranger(win)
    import v3_training_fix
    v3_training_fix.attach_training_midi_fix(win)

    loop_btn = win.findChild(QPushButton, "btn_loop")
    target_act = None
    if loop_btn is not None:
        for a in tb.actions():
            if tb.widgetForAction(a) is loop_btn:
                target_act = a
                break
    btn_clr._v3_is_clear_btn = True
    if target_act is not None:
        _acts = list(tb.actions())
        _li = _acts.index(target_act)
        if _li + 1 < len(_acts):
            tb.insertWidget(_acts[_li + 1], btn_clr)
        else:
            tb.addWidget(btn_clr)
    elif len(tb.actions()) >= 5:
        tb.insertWidget(tb.actions().__getitem__(4), btn_clr)
    else:
        tb.addWidget(btn_clr)
    btn_clr.show()
    def _sync_clr_lang():
        try:
            from academy_i18n import get_cur_lang
            _l = get_cur_lang()
        except Exception:
            _l = "ru"
        btn_clr.setText(""); btn_clr.setToolTip({"en": "Clear", "zh": "清空"}.get(_l, "Очистить"))
    _sync_clr_lang()
    _clr_lang_tmr = QTimer(win)
    _clr_lang_tmr.timeout.connect(_sync_clr_lang)
    _clr_lang_tmr.start(600)
    _attach_studio_overdub_v3(win)
    _attach_v3_exports(win)
    _attach_v3_exact_highlights(win)
    import v3_human_piano
    v3_human_piano.attach_human_piano(win)
    import v4_ui_skin
    v4_ui_skin.attach_v4_skin(win)
    import v3_music_school
    v3_music_school.attach_music_school(win)
    import v3_piano_games
    v3_piano_games.attach_piano_games(win)
    import v3_hanon_60
    v3_hanon_60.attach_hanon_virtuoso(win)
    import v3_melody_arranger
    v3_melody_arranger.attach_melody_arranger(win)
    import v3_training_fix
    v3_training_fix.attach_training_midi_fix(win)
    _attach_v3_exports(win)
    _attach_v3_exact_highlights(win)
    import v3_human_piano
    v3_human_piano.attach_human_piano(win)
    import v4_ui_skin
    v4_ui_skin.attach_v4_skin(win)
    import v3_music_school
    v3_music_school.attach_music_school(win)
    import v3_piano_games
    v3_piano_games.attach_piano_games(win)
    import v3_hanon_60
    v3_hanon_60.attach_hanon_virtuoso(win)
    import v3_melody_arranger
    v3_melody_arranger.attach_melody_arranger(win)
    import v3_training_fix
    v3_training_fix.attach_training_midi_fix(win)

try:
    import v3_omr_upscale
    v3_omr_upscale.hook_omr_upscaler()
except Exception:
    pass

def hook_clear_button():
    if getattr(QMainWindow, "_v3_clr_init_hooked", False):
        return
    QMainWindow._v3_clr_init_hooked = True
    _orig_init = QMainWindow.__init__
    def _wrapped_init(self, *args, **kwargs):
        _orig_init(self, *args, **kwargs)
        QTimer.singleShot(250, lambda: _attach_clear_button(self))
        QTimer.singleShot(600, lambda: _dedup_and_attach_school(self))
    QMainWindow.__init__ = _wrapped_init

def _attach_studio_overdub_v3(win):
    _attach_v3_exports(win)
    _attach_v3_exact_highlights(win)
    import v3_human_piano
    v3_human_piano.attach_human_piano(win)
    import v4_ui_skin
    v4_ui_skin.attach_v4_skin(win)
    import v3_music_school
    v3_music_school.attach_music_school(win)
    import v3_piano_games
    v3_piano_games.attach_piano_games(win)
    import v3_hanon_60
    v3_hanon_60.attach_hanon_virtuoso(win)
    import v3_melody_arranger
    v3_melody_arranger.attach_melody_arranger(win)
    import v3_training_fix
    v3_training_fix.attach_training_midi_fix(win)
    import time, math
    from PyQt6.QtGui import QColor, QPainter, QPen, QBrush
    mr = getattr(win, "midi_recorder", None)
    sv = getattr(win, "staff_view", None)
    rec_btn = win.findChild(QPushButton, "btn_record")
    if mr is None or sv is None or rec_btn is None or getattr(win, "_v3_od_attached", False):
        return
    win._v3_od_attached = True

    mr._v3_base_recs = []
    mr._v3_done_recs = []
    mr._v3_open = {}
    mr._v3_anchor = 0.0
    mr._v3_t0 = 0.0
    mr._v3_wait = False
    win._v3_hits = []
    win._v3_drag = False
    win._v3_master_records = None
    win._v3_last_loaded_sig = None

    def _ev_t(e):
        for attr in ("time_seconds", "start", "time", "onset"):
            v = getattr(e, attr, None)
            if v is not None:
                return float(v)
        return 0.0

    def _events_to_records(ev_list):
        recs = []
        for e in (ev_list or []):
            st = _ev_t(e)
            du = max(0.08, float(getattr(e, "duration", 0.25)))
            notes = getattr(e, "notes", None)
            if notes:
                for m in notes:
                    recs.append({"note": int(m), "start": st, "duration": du})
            elif hasattr(e, "midi"):
                recs.append({"note": int(getattr(e, "midi", 60)), "start": st, "duration": du})
        return recs

    def _score_sig(ev_list):
        if not ev_list:
            return (0, 0.0)
        first = next(iter(ev_list))
        last = ev_list[-1]
        return (len(ev_list), round(_ev_t(first), 3), round(_ev_t(last), 3))

    def _ensure_master_records():
        cur_evs = getattr(win, "events", None) or []
        if win._v3_master_records is None:
            win._v3_master_records = _events_to_records(cur_evs)
            win._v3_last_loaded_sig = _score_sig(cur_evs)
        elif getattr(mr, "state", "stopped") == "stopped":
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

    def _clear_kb_lights():
        kb = getattr(win, "keyboard", None)
        if kb is not None:
            try: kb.set_active_notes(set(), set(), set())
            except Exception: pass
            pass
            kb._pressed_note = None
            kb.update()

    def _hits_under_line(pos_s, tol=0.065):
        evs = getattr(win, 'events', []) or []
        best_dist, best_t = tol, None
        for e in evs:
            d = abs(_ev_t(e) - pos_s)
            if d <= best_dist:
                best_dist, best_t = d, _ev_t(e)
        if best_t is None:
            return []
        out = []
        for e in evs:
            if abs(_ev_t(e) - best_t) <= 0.04:
                du = max(0.08, float(getattr(e, 'duration', 0.25)))
                hnd = getattr(e, 'hand', None)
                notes = list(getattr(e, 'notes', None) or ([int(getattr(e, 'midi', 60))] if hasattr(e, 'midi') else []))
                for m in notes:
                    mi = int(m)
                    out.append((best_t, du, mi, hnd if hnd in ('R', 'L') else ('R' if mi >= 60 else 'L')))
        return out

    def _update_line_highlights(pos_s=None):
        p = float(pos_s if pos_s is not None else getattr(win, 'position', 0.0) or 0.0)
        hits = _hits_under_line(p)
        win._v3_hits = hits
        all_m = {m for _, _, m, _ in hits}
        r_m = {m for _, _, m, hnd in hits if hnd == 'R'}
        l_m = {m for _, _, m, hnd in hits if hnd == 'L'}
        try: sv.set_position(p, all_m, r_m, l_m)
        except Exception: pass
        kb = getattr(win, 'keyboard', None)
        if kb is not None:
            try: kb.set_active_notes(all_m, r_m, l_m)
            except Exception: pass
            pass
            kb.update()
        sv.update()

    def _update_line_highlights(pos_s=None):
        p = float(pos_s if pos_s is not None else getattr(win, "position", 0.0) or 0.0)
        hits = _hits_under_line(p)
        win._v3_hits = hits
        all_m = {m for _, _, m, _ in hits}
        r_m = {m for _, _, m, hnd in hits if hnd == 'R'}
        l_m = {m for _, _, m, hnd in hits if hnd == 'L'}
        try: sv.set_position(p, all_m, r_m, l_m)
        except Exception: pass
        kb = getattr(win, "keyboard", None)
        if kb is not None:
            try: kb.set_active_notes(all_m, r_m, l_m)
            except Exception: pass
            kb.update()
        sv.update()

def _attach_studio_overdub_v3(win):
    _attach_v3_exports(win)
    _attach_v3_exact_highlights(win)
    import v3_human_piano
    v3_human_piano.attach_human_piano(win)
    import v4_ui_skin
    v4_ui_skin.attach_v4_skin(win)
    import v3_music_school
    v3_music_school.attach_music_school(win)
    import v3_piano_games
    v3_piano_games.attach_piano_games(win)
    import v3_hanon_60
    v3_hanon_60.attach_hanon_virtuoso(win)
    import v3_melody_arranger
    v3_melody_arranger.attach_melody_arranger(win)
    import v3_training_fix
    v3_training_fix.attach_training_midi_fix(win)
    import time, math
    from PyQt6.QtGui import QColor, QPainter, QPen, QBrush
    mr = getattr(win, "midi_recorder", None)
    sv = getattr(win, "staff_view", None)
    rec_btn = win.findChild(QPushButton, "btn_record")
    if mr is None or sv is None or rec_btn is None or getattr(win, "_v3_od_attached", False):
        return
    win._v3_od_attached = True

    mr._v3_base_recs = []
    mr._v3_done_recs = []
    mr._v3_open = {}
    mr._v3_anchor = 0.0
    mr._v3_t0 = 0.0
    mr._v3_wait = False
    win._v3_hits = []
    win._v3_drag = False
    win._v3_master_records = None
    win._v3_last_loaded_sig = None

    def _ev_t(e):
        for attr in ("time_seconds", "start", "time", "onset"):
            v = getattr(e, attr, None)
            if v is not None:
                return float(v)
        return 0.0

    def _events_to_records(ev_list):
        recs = []
        for e in (ev_list or []):
            st = _ev_t(e)
            du = max(0.08, float(getattr(e, "duration", 0.25)))
            notes = getattr(e, "notes", None)
            if notes:
                for m in notes:
                    recs.append({"note": int(m), "start": st, "duration": du})
            elif hasattr(e, "midi"):
                recs.append({"note": int(getattr(e, "midi", 60)), "start": st, "duration": du})
        return recs

    def _score_sig(ev_list):
        if not ev_list:
            return (0, 0.0)
        first = next(iter(ev_list))
        last = ev_list[-1]
        return (len(ev_list), round(_ev_t(first), 3), round(_ev_t(last), 3))

    def _ensure_master_records():
        cur_evs = getattr(win, "events", None) or []
        if win._v3_master_records is None:
            win._v3_master_records = _events_to_records(cur_evs)
            win._v3_last_loaded_sig = _score_sig(cur_evs)
        elif getattr(mr, "state", "stopped") == "stopped":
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

    def _clear_kb_lights():
        kb = getattr(win, "keyboard", None)
        if kb is not None:
            try: kb.set_active_notes(set(), set(), set())
            except Exception: pass
            pass
            kb._pressed_note = None
            kb.update()

    def _hits_under_line(pos_s, tol=0.065):
        evs = getattr(win, 'events', []) or []
        best_dist, best_t = tol, None
        for e in evs:
            d = abs(_ev_t(e) - pos_s)
            if d <= best_dist:
                best_dist, best_t = d, _ev_t(e)
        if best_t is None:
            return []
        out = []
        for e in evs:
            if abs(_ev_t(e) - best_t) <= 0.04:
                du = max(0.08, float(getattr(e, 'duration', 0.25)))
                hnd = getattr(e, 'hand', None)
                notes = list(getattr(e, 'notes', None) or ([int(getattr(e, 'midi', 60))] if hasattr(e, 'midi') else []))
                for m in notes:
                    mi = int(m)
                    out.append((best_t, du, mi, hnd if hnd in ('R', 'L') else ('R' if mi >= 60 else 'L')))
        return out

    def _update_line_highlights(pos_s=None):
        p = float(pos_s if pos_s is not None else getattr(win, 'position', 0.0) or 0.0)
        hits = _hits_under_line(p)
        win._v3_hits = hits
        all_m = {m for _, _, m, _ in hits}
        r_m = {m for _, _, m, hnd in hits if hnd == 'R'}
        l_m = {m for _, _, m, hnd in hits if hnd == 'L'}
        try: sv.set_position(p, all_m, r_m, l_m)
        except Exception: pass
        kb = getattr(win, 'keyboard', None)
        if kb is not None:
            try: kb.set_active_notes(all_m, r_m, l_m)
            except Exception: pass
            pass
            kb.update()
        sv.update()

    def _update_line_highlights(pos_s=None):
        p = float(pos_s if pos_s is not None else getattr(win, "position", 0.0) or 0.0)
        hits = _hits_under_line(p)
        win._v3_hits = hits
        all_m = {m for _, _, m, _ in hits}
        r_m = {m for _, _, m, hnd in hits if hnd == 'R'}
        l_m = {m for _, _, m, hnd in hits if hnd == 'L'}
        try: sv.set_position(p, all_m, r_m, l_m)
        except Exception: pass
        kb = getattr(win, "keyboard", None)
        if kb is not None:
            try: kb.set_active_notes(all_m, r_m, l_m)
            except Exception: pass
            kb.update()
        sv.update()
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

    orig_rec_start = getattr(win, "_record_start", None)
    def _v3_rec_start(*a, **kw):
        if getattr(mr, "state", "stopped") != "stopped":
            return
        saved_recs = _ensure_master_records()
        is_empty = (len(saved_recs) == 0 and len(getattr(win, "events", None) or []) == 0)
        if is_empty:
            _do_clear()
            cur_p = 0.0
        else:
            cur_p = float(getattr(sv, "position", getattr(win, "position", 0.0)) or 0.0)
        if orig_rec_start:
            try: orig_rec_start(*a, **kw)
            except Exception: pass
        try: mr._state = "recording"
        except Exception: pass
        mr._v3_base_recs = saved_recs
        mr._v3_done_recs = []
        mr._v3_open.clear()
        mr._v3_anchor = cur_p
        mr._v3_t0 = 0.0
        mr._v3_wait = True
        win.position = cur_p
        if hasattr(win, "_set_display_view"):
            try: win._set_display_view("staff")
            except Exception: pass
        if hasattr(win, "pdf_view") and win.pdf_view is not None:
            try: win.pdf_view.setVisible(False)
            except Exception: pass
        if hasattr(win, "_refresh_live_score"):
            try: win._refresh_live_score()
            except Exception: pass
        sv.setVisible(True)
        sv._live_recording = True
        win.position = cur_p
        dur_v = max(float(getattr(sv, "duration", 0.0) or 0.0), cur_p + 4.0)
        sv.duration = dur_v
        if is_empty:
            try: sv.set_events([], dur_v)
            except Exception: pass
        try: sv.set_position(cur_p)
        except Exception: pass
        sv.update()
        _update_line_highlights(cur_p)
        if hasattr(win, "_update_record_button"):
            try: win._update_record_button()
            except Exception: pass

    def _v3_rec_stop(*a, **kw):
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
        QTimer.singleShot(25, _restore_master_to_staff)
        if hasattr(win, "_update_record_button"):
            win._update_record_button()

    def _v3_rec_toggle(*a, **kw):
        if getattr(mr, "state", "stopped") == "recording":
            _v3_rec_stop()
        else:
            _v3_rec_start()

    win._record_start = _v3_rec_start
    win._record_stop = _v3_rec_stop
    win._record_toggle = _v3_rec_toggle
    type(win)._record_start = lambda self, *a, **kw: _v3_rec_start()
    type(win)._record_stop = lambda self, *a, **kw: _v3_rec_stop()
    type(win)._record_toggle = lambda self, *a, **kw: _v3_rec_toggle()

    try: rec_btn.clicked.disconnect()
    except Exception: pass
    rec_btn.clicked.connect(lambda _chk=False: _v3_rec_toggle())
    def _v3_mr_on(pitch, velocity=96, *args, **kwargs):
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
            f_st, f_du = hits[0][0], hits[0][1]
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
        sv._live_recording = False
        win.position = cur_p
        sv.duration = max(float(getattr(sv, "duration", 0.0) or 0.0), cur_p + 2.0)
        try: sv.set_position(cur_p)
        except Exception: pass
        sv.update()

    def _v3_mr_off(pitch, *args, **kwargs):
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

    mr.note_on = _v3_mr_on
    mr.note_off = _v3_mr_off
    mr.snapshot = lambda: _all_records()
    try: type(mr).duration = property(lambda self: _cur_t())
    except Exception: pass

    aud = getattr(win, "audio", None)
    if aud is not None and hasattr(aud, "note_on") and not getattr(aud, "_v3_nat_aud", False):
        aud._v3_nat_aud = True
        o_a_on, o_a_off = aud.note_on, getattr(aud, "note_off", None)
        def _a_on(p, v=96, *a, **kw):
            if getattr(win, "_v3_drag", False): return
            r = o_a_on(p, v, *a, **kw)
            if getattr(mr, "state", "stopped") == "recording" and int(p) not in mr._v3_open:
                _v3_mr_on(p, v)
            return r
        def _a_off(p, *a, **kw):
            r = o_a_off(p, *a, **kw) if o_a_off else None
            if getattr(mr, "state", "stopped") == "recording" and int(p) in mr._v3_open:
                _v3_mr_off(p)
            return r
        aud.note_on = _a_on
        if o_a_off: aud.note_off = _a_off
    o_pr, o_mv, o_rl, o_pt = sv.mousePressEvent, getattr(sv, "mouseMoveEvent", None), getattr(sv, "mouseReleaseEvent", None), sv.paintEvent
    def _sync_sv(x_px=None):
        try:
            np = max(0.0, float(getattr(sv, "position", getattr(win, "position", 0.0)) or 0.0))
            if x_px is not None: sv._v3_line_x = float(x_px)
            if x_px is not None and hasattr(sv, "_time_at_x"):
                try: np = max(0.0, float(sv._time_at_x(float(x_px))))
                except Exception: pass
            mr._v3_anchor = np
            mr._v3_wait = True
            sr_obj = getattr(win, "_v4_studio_rec", None)
            if sr_obj is not None and getattr(sr_obj, "active", False):
                sc = max(0.1, float(getattr(sr_obj, "_time_scale", 1.0)))
                sr_obj.anchor_sec = np / sc
                sr_obj.user_cursor_sec = np / sc
                sr_obj.waiting = True
            _update_line_highlights(np)
        except Exception:
            pass

    def _sv_p(ev):
        was_live = bool(getattr(sv, "_live_recording", False))
        if ev.button() == Qt.MouseButton.LeftButton:
            win._v3_drag = True
            sv._live_recording = False
        o_pr(ev)
        if was_live: sv._live_recording = True
        if ev.button() == Qt.MouseButton.LeftButton: _sync_sv(ev.position().x())
    def _sv_m(ev):
        was_live = bool(getattr(sv, "_live_recording", False))
        if getattr(win, "_v3_drag", False): sv._live_recording = False
        if o_mv: o_mv(ev)
        if was_live: sv._live_recording = True
        if getattr(win, "_v3_drag", False): _sync_sv(ev.position().x())
    def _sv_r(ev):
        if o_rl: o_rl(ev)
        if getattr(win, "_v3_drag", False): _sync_sv(ev.position().x())
        win._v3_drag = False
    def _sv_pt(ev):
        o_pt(ev)
        hits = getattr(win, "_v3_hits", [])
        if hits and hasattr(sv, "_pitch_y") and hasattr(sv, "_time_at_x"):
            h = float(sv.height())
            lg = 11.0
            sh = lg * 4.0
            ty, by = 74.0, 46.0 + sh + 58.0
            if (by + sh) > (h - 18.0):
                lg = max(7.0, (h - 146.0) / 12.0)
                sh = lg * 4.0
                ty, by = 74.0, 46.0 + sh + 58.0
            cx = getattr(sv, "_v3_line_x", None) or getattr(sv, "_last_drag_x", None) or 75.0
            p = QPainter(sv)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            p.setPen(QPen(QColor("#EF4444"), 2.4)); p.setBrush(QColor(239, 68, 68, 45))
            for st_h, _, m, _ in hits:
                try:
                    mi = int(m)
                    clef = "treble" if mi >= 60 else "bass"
                    nx = float(sv._x_at_time(float(st_h))) if hasattr(sv, "_x_at_time") else float(cx)
                    sc_x = float(getattr(sv, "_scroll_x", getattr(sv, "scroll_x", 0.0)) or 0.0)
                    nx_scr = nx - sc_x
                    ny = sv._exact_py.get((mi, clef))
                    if ny is None:
                        ny = float(sv._pitch_y(mi, clef, ty if mi >= 60 else by, lg))
                    p.setPen(QPen(QColor("#FF1E42"), 2.6))
                    p.setBrush(QColor(239, 68, 68, 60))
                    pass
                except Exception:
                    pass
            p.end()
    sv.mousePressEvent, sv.mouseMoveEvent, sv.mouseReleaseEvent, sv.paintEvent = _sv_p, _sv_m, _sv_r, _sv_pt

    tmr = QTimer(win)
    def _tick():
        st = getattr(mr, "state", "stopped")
        if st == "recording":
            w = 0.5 + 0.5 * math.sin(time.monotonic() * 5.0)
            rec_btn.setStyleSheet(f"QPushButton{{background:rgb({int(155+95*w)},{int(20+35*w)},{int(20+35*w)});color:#FFF;border:2px solid #FCA5A5;border-radius:10px;}}")
        else:
            rec_btn.setStyleSheet("")
        if st == "stopped" and getattr(win, "_v3_has_overdubs", False) and getattr(win, "_v3_master_records", None):
            cur_n = sum(len(getattr(e, "notes", None) or ()) for e in (getattr(win, "events", None) or []))
            if cur_n < len(win._v3_master_records):
                _restore_master_to_staff()
        elif st == "recording" and not getattr(mr, "_v3_wait", True):
            sv._v3_line_x = None
            cp = float(getattr(mr, "_v3_anchor", 0.0) + (time.monotonic() - getattr(mr, "_v3_t0", 0.0)))
            win.position = cp
            sv.duration = max(float(getattr(sv, "duration", 0.0) or 0.0), cp + 2.0)
            try: sv.set_position(cp, set(), set(), set())
            except Exception: pass
            sv.update()
    tmr.timeout.connect(_tick)
    tmr.start(45)


def _attach_v3_exports(win):
    mr_e = getattr(win, "midi_recorder", None)
    from PyQt6.QtCore import Qt, QRectF, QMarginsF
    from PyQt6.QtGui import QColor, QPainter, QPen, QBrush, QFont, QPdfWriter, QPageSize, QAction
    from PyQt6.QtWidgets import QFileDialog, QMessageBox

    def _ev_t(e):
        for a in ("time_seconds", "start", "time", "onset"):
            v = getattr(e, a, None)
            if v is not None:
                return float(v)
        return 0.0

    def _collect_all_events():
        if hasattr(win, "_v3_restore_master_to_staff") and getattr(win, "_v3_has_overdubs", False):
            win._v3_restore_master_to_staff()
        evs = list(getattr(win, "events", []) or [])
        m_recs = getattr(win, "_v3_master_records", None) or []
        if m_recs:
            from types import SimpleNamespace as _SN
            sigs = {(round(_ev_t(e), 2), int(n)) for e in evs for n in (getattr(e, "notes", None) or ())}
            for r in m_recs:
                st_r, nt_r = float(r.get("start", 0.0)), int(r.get("note", 60))
                if (round(st_r, 2), nt_r) not in sigs:
                    evs.append(_SN(time_seconds=st_r, start=st_r, duration=float(r.get("duration", 0.25)), notes=[nt_r], hand="R" if nt_r >= 60 else "L"))
        return evs

    def _export_pdf_v3(*a, **kw):
        evs = _collect_all_events()
        if not evs:
            QMessageBox.information(win, "Экспорт в PDF", "Сначала откройте, распознайте или запишите партитуру.")
            return
        out_pdf, _ = QFileDialog.getSaveFileName(win, "Экспорт партитуры в PDF", "NowPiano_Score.pdf", "PDF (*.pdf)")
        if not out_pdf:
            return
        if not out_pdf.lower().endswith(".pdf"):
            out_pdf += ".pdf"

        writer = QPdfWriter(out_pdf)
        writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        writer.setPageMargins(QMarginsF(14, 14, 14, 14))
        writer.setResolution(150)
        p = QPainter(writer)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pw, ph = writer.width(), writer.height()

        _NN = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        _STEPS = {'C': 0, 'D': 1, 'E': 2, 'F': 3, 'G': 4, 'A': 5, 'B': 6}
        def _lbl(m, nm=None):
            sp = str((nm or {}).get(int(m), "")) or f"{_NN[int(m) % 12]}{int(m) // 12 - 1}"
            return sp.replace("#", "\u266f").replace("-", "\u266d")
        def _py(midi, clef, y_top, gap):
            base = 64 if clef == "treble" else 43
            dia = lambda n: (n // 12 - 1) * 7 + _STEPS[_NN[n % 12][0]]
            return y_top + 4 * gap - (dia(int(midi)) - dia(base)) * (gap / 2.0)

        def _norm_hand(ev_obj):
            h_raw = str(getattr(ev_obj, "hand", "") or "").strip().upper()
            if h_raw.startswith("L") or h_raw == "2":
                return "L"
            if h_raw.startswith("R") or h_raw == "1":
                return "R"
            ns_tmp = getattr(ev_obj, "notes", None)
            m_tmp = ns_tmp[0] if ns_tmp else getattr(ev_obj, "midi", 60)
            return "R" if int(m_tmp) >= 60 else "L"

        grouped = []
        for hk in ("R", "L"):
            hl = sorted([e for e in evs if _norm_hand(e) == hk], key=_ev_t)
            i = 0
            while i < len(hl):
                tb = _ev_t(hl[i])
                j = i + 1
                while j < len(hl) and abs(_ev_t(hl[j]) - tb) <= 0.035:
                    j += 1
                ms, nnm, md = set(), {}, 0.25
                for it in hl[i:j]:
                    raw_ns = getattr(it, "notes", None) or ([getattr(it, "midi")] if getattr(it, "midi", None) is not None else ())
                    for nv in raw_ns: ms.add(int(nv))
                    if isinstance(getattr(it, "note_names", None), dict): nnm.update(it.note_names)
                    md = max(md, float(getattr(it, "duration", 0.25)))
                if ms:
                    grouped.append((tb, hk, sorted(ms, reverse=True), md, nnm))
                i = j
        grouped.sort(key=lambda x: x[0])

        bpm = max(30.0, float(getattr(win, "current_bpm", 120.0) or 120.0))
        bar_sec = (60.0 / bpm) * 4.0
        sec_line = max(4.0, round(bar_sec * 2.0, 3))
        max_t = max((g[0] + g[3] for g in grouped), default=sec_line)
        lpp = 3
        tot_l = max(1, int(max_t // sec_line) + 1)
        ml, mr, lg = 95, pw - 40, 13
        sh = 4 * lg
        sysh = int((ph - 205) / lpp)

        for si in range(tot_l):
            if si > 0 and (si % lpp) == 0: writer.newPage()
            row = si % lpp
            if row == 0:
                p.setPen(QColor("#1E293B")); p.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
                p.drawText(ml, 45, "NowPiano V3 — Партитура")
                p.setPen(QColor("#64748B")); p.setFont(QFont("Segoe UI", 10))
                p.drawText(pw - 240, 45, f"Стр. {si // lpp + 1} из {(tot_l - 1) // lpp + 1}")
            t0, t1 = si * sec_line, (si + 1) * sec_line
            ty = 175 + row * sysh
            by = ty + sh + 58
            xpos = lambda t: ml + 18 + ((float(t) - t0) / sec_line) * (mr - ml - 32)
            for clf, y0, col in [("treble", ty, QColor("#0284C7")), ("bass", by, QColor("#16A34A"))]:
                p.setPen(QPen(QColor("#94A3B8"), 1.5))
                for k in range(5): p.drawLine(ml, int(y0 + k * lg), mr, int(y0 + k * lg))
                p.setPen(col); p.setFont(QFont("Segoe UI Symbol", 32))
                p.drawText(22, int(y0 + 3.6 * lg), "\U0001D11E" if clf == "treble" else "\U0001D122")
            p.setPen(QPen(QColor("#CBD5E1"), 1.3))
            for bi in range(int(t0 // bar_sec), int(t1 // bar_sec) + 2):
                bt = bi * bar_sec
                if t0 <= bt <= t1: p.drawLine(int(xpos(bt)), ty, int(xpos(bt)), by + sh)
            lx, stg = {"R": -999.0, "L": -999.0}, {"R": 0, "L": 0}
            for t, hnd, ns, ds, nnm in grouped:
                if t < t0 or t >= t1: continue
                clf = "treble" if hnd == "R" else "bass"
                y0 = ty if hnd == "R" else by
                col = QColor("#0284C7") if hnd == "R" else QColor("#16A34A")
                x = xpos(t)
                if len(ns) == 1:
                    stg[hnd] = (stg[hnd] + 1) % 2 if (x - lx[hnd]) < 28.0 else 0
                    lx[hnd] = x
                else:
                    stg[hnd], lx[hnd] = 0, x + 10.0
                ys = [_py(m, clf, y0, lg) for m in ns]
                p.setPen(QPen(col.darker(120), 2.0))
                p.drawLine(int(x + 7), int(max(ys)), int(x + 7), int(min(ys) - 30))
                for m, y in zip(ns, ys):
                    if (y <= y0 - lg + 0.5) or (y >= y0 + 5 * lg - 0.5):
                        p.setPen(QPen(QColor('#64748B'), 1.4))
                        for _ly in ([y0 - k * lg for k in range(1, 12) if y0 - k * lg >= y - 0.5] + [y0 + k * lg for k in range(5, 16) if y0 + k * lg <= y + 0.5]): p.drawLine(int(x - 13), int(round(_ly)), int(x + 13), int(round(_ly)))
                    p.setPen(QPen(col.darker(120), 1.8)); p.setBrush(QBrush(col))
                    p.save(); p.translate(x, y); p.rotate(-18); p.drawEllipse(QRectF(-8, -5.5, 16, 11)); p.restore()
                p.setPen(QColor("#0369A1") if hnd == "R" else QColor("#15803D"))
                p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                for rk, m in enumerate(ns):
                    lb = _lbl(m, nnm)
                    base_ty = min(ty - 16, min(ys) - 16)
                    base_by = max(by + sh + 22, max(ys) + 20)
                    ly = (base_ty - ((len(ns) - 1 - rk) + stg["R"]) * 13) if hnd == "R" else (base_by + (rk + stg["L"]) * 13)
                    p.drawText(QRectF(x - 24, ly - 10, 48, 14), Qt.AlignmentFlag.AlignCenter, lb)
        p.end()
        QMessageBox.information(win, "Экспорт в PDF", f"Партитура успешно сохранена в PDF:\n{out_pdf}")
    def _export_midi_v3(*a, **kw):
        import mido
        evs = _collect_all_events()
        if not evs:
            QMessageBox.information(win, "Экспорт MIDI", "Сначала откройте, распознайте или запишите партитуру.")
            return
        out_mid, _ = QFileDialog.getSaveFileName(win, "Экспорт MIDI", "NowPiano_Score.mid", "MIDI (*.mid)")
        if not out_mid:
            return
        if not out_mid.lower().endswith(".mid"):
            out_mid += ".mid"
        bpm = max(30.0, float(getattr(win, "current_bpm", 120.0) or 120.0))
        mid = mido.MidiFile(ticks_per_beat=480)
        tr_r, tr_l = mido.MidiTrack(), mido.MidiTrack()
        mid.tracks.extend([tr_r, tr_l])
        tr_r.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
        tps = 480.0 * (bpm / 60.0)
        raw = []
        for e in evs:
            st = _ev_t(e)
            dur = max(0.08, float(getattr(e, "duration", 0.25)))
            ch = 0 if getattr(e, "hand", "R") == "R" else 1
            vel = int(getattr(e, "velocity", 96) or 96)
            for m in (getattr(e, "notes", None) or ()):
                raw.append((int(round(st * tps)), "note_on", int(m), vel, ch))
                raw.append((int(round((st + dur) * tps)), "note_off", int(m), 0, ch))
        raw.sort(key=lambda x: (x[0], 0 if x[1] == "note_off" else 1))
        last_t = [0, 0]
        for tk, kind, note, vel, ch in raw:
            tr = tr_r if ch == 0 else tr_l
            tr.append(mido.Message(kind, note=note, velocity=vel, channel=ch, time=max(0, tk - last_t[ch])))
            last_t[ch] = tk
        mid.save(out_mid)
        QMessageBox.information(win, "Экспорт MIDI", f"MIDI-файл успешно сохранён:\n{out_mid}")

    for act in win.findChildren(QAction):
        txt = (act.text() or "").replace("&", "").strip().lower()
        if ("экспорт" in txt or "сохранить" in txt) and "pdf" in txt:
            act.setEnabled(True)
            try: act.triggered.disconnect()
            except Exception: pass
            act.triggered.connect(_export_pdf_v3)
        elif "экспорт" in txt and "midi" in txt:
            act.setEnabled(True)
            try: act.triggered.disconnect()
            except Exception: pass
            act.triggered.connect(_export_midi_v3)

    type(win)._export_open_score_pdf = lambda self, *a, **kw: _export_pdf_v3()
    type(win)._record_export_pdf = lambda self, *a, **kw: _export_pdf_v3()
    type(win).on_export_midi = lambda self, *a, **kw: _export_midi_v3()




    def _enable_all_exports():
        for act in win.findChildren(QAction):
            txt = (act.text() or "").replace("&", "").strip().lower()
            if "сохранить" in txt and "pdf" in txt:
                act.setVisible(False)
            elif ("экспорт" in txt or "export" in txt) and "pdf" in txt:
                act.setText("Экспорт партитуры в PDF...")
                act.setEnabled(True)
                try: act.triggered.disconnect()
                except Exception: pass
                act.triggered.connect(_export_pdf_v3)
            elif ("экспорт" in txt or "export" in txt) and "midi" in txt:
                act.setEnabled(True)
                try: act.triggered.disconnect()
                except Exception: pass
                act.triggered.connect(_export_midi_v3)

    _enable_all_exports()
    if hasattr(win, "menuBar") and win.menuBar() is not None:
        for _m_act in win.menuBar().actions():
            if _m_act.menu() is not None:
                _m_act.menu().aboutToShow.connect(_enable_all_exports)














def _attach_v3_exact_highlights(win):
    import v3_human_piano
    from PyQt6.QtCore import QTimer
    from PyQt6.QtGui import QColor, QPainter, QPen
    sv = getattr(win, "staff_view", None)
    kb = getattr(win, "keyboard", None)
    if sv is None or kb is None or getattr(win, "_v3_exact_hi_ok", False):
        return
    win._v3_exact_hi_ok = True

    def _ev_t(e):
        for a in ("time_seconds", "start", "time", "onset"):
            v = getattr(e, a, None)
            if v is not None:
                return float(v)
        return 0.0

    def _scan_notes_at(pos_s, tol=0.065):
        evs = getattr(win, "events", None) or []
        best_d, best_t = tol, None
        for e in evs:
            d = abs(_ev_t(e) - pos_s)
            if d <= best_d:
                best_d, best_t = d, _ev_t(e)
        if best_t is None:
            return [], set(), set(), set()
        hits, all_m, r_m, l_m = [], set(), set(), set()
        for e in evs:
            if abs(_ev_t(e) - best_t) <= 0.04:
                hnd = getattr(e, "hand", None)
                notes = list(getattr(e, "notes", None) or ([int(getattr(e, "midi", 60))] if hasattr(e, "midi") else []))
                for m in notes:
                    mi = int(m)
                    he = hnd if hnd in ("R", "L") else ("R" if mi >= 60 else "L")
                    hits.append((mi, he))
                    all_m.add(mi)
                    (r_m if he == "R" else l_m).add(mi)
        return hits, all_m, r_m, l_m

    sv._exact_py = {}
    if hasattr(sv, "_pitch_y") and not getattr(sv, "_exact_py_hooked", False):
        sv._exact_py_hooked = True
        _orig_py = sv._pitch_y
        def _spy_py(midi, clef, y_top, gap, *a, **kw):
            res = _orig_py(midi, clef, y_top, gap, *a, **kw)
            sv._exact_py[(int(midi), str(clef))] = float(res)
            return res
        sv._pitch_y = _spy_py

    _prev_paint = sv.paintEvent
    def _exact_paint(ev):
        sv._exact_py.clear()
        _prev_paint(ev)
        hits = getattr(win, "_v3_exact_hits", None) or getattr(win, "_v3_hits", None) or []
        if hits:
            h = float(sv.height())
            lg = 11.0
            sh = lg * 4.0
            ty, by = 74.0, 46.0 + sh + 58.0
            if (by + sh) > (h - 18.0):
                lg = max(7.0, (h - 146.0) / 12.0)
                sh = lg * 4.0
                ty, by = 74.0, 46.0 + sh + 58.0
            cx = getattr(sv, "_v3_line_x", None) or getattr(sv, "_last_drag_x", None) or 75.0
            p = QPainter(sv)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            p.setPen(QPen(QColor("#EF4444"), 2.4))
            p.setBrush(QColor(239, 68, 68, 45))
            for st_h, _, m, _ in hits:
                try:
                    mi = int(m)
                    clef = "treble" if mi >= 60 else "bass"
                    nx = float(sv._x_at_time(float(st_h))) if hasattr(sv, "_x_at_time") else float(cx)
                    sc_x = float(getattr(sv, "_scroll_x", getattr(sv, "scroll_x", 0.0)) or 0.0)
                    nx_scr = nx - sc_x
                    ny = sv._exact_py.get((mi, clef))
                    if ny is None:
                        ny = float(sv._pitch_y(mi, clef, ty if mi >= 60 else by, lg))
                    p.setPen(QPen(QColor("#FF1E42"), 2.6))
                    p.setBrush(QColor(239, 68, 68, 60))
                    pass
                except Exception:
                    pass
            p.end()
    sv.paintEvent = _exact_paint

def _dedup_and_attach_school(win):
    try:
        import v3_school
        if hasattr(v3_school, "attach_school"):
            v3_school.attach_school(win)
        elif hasattr(v3_school, "attach_v3_school"):
            v3_school.attach_v3_school(win)
    except Exception:
        pass
    try:
        mb = win.menuBar() if hasattr(win, "menuBar") else None
        if mb is not None:
            seen = set()
            for act in list(mb.actions()):
                txt = (act.text() or "").strip()
                if txt and txt in seen:
                    mb.removeAction(act)
                elif txt:
                    seen.add(txt)
    except Exception:
        pass
from PyQt6.QtWidgets import QFileDialog as _V3FD, QApplication as _V3QA, QFrame as _V3QF
_orig_get_open = _V3FD.getOpenFileName
def _v3_get_open_file_name(*args, **kwargs):
    res = _orig_get_open(*args, **kwargs)
    fname = res[0] if isinstance(res, tuple) else res
    if fname:
        app = _V3QA.instance()
        if app is not None:
            for w in app.topLevelWidgets():
                try:
                    w._v3_has_overdubs = False
                    w._v3_master_records = []
                    w._v3_hits = []
                    w._v4_last_ev_id = None
                    w.events = []
                    w.position = 0.0
                    for ca in ("_play_events", "_scheduled_events", "_midi_play_events", "_playback_queue"):
                        if hasattr(w, ca):
                            setattr(w, ca, [])
                    mr_w = getattr(w, "midi_recorder", None)
                    if mr_w is not None:
                        mr_w._state = "stopped"
                        mr_w._v3_base_recs = []
                        mr_w._v3_done_recs = []
                        if hasattr(mr_w, "_v3_open"):
                            mr_w._v3_open.clear()
                    sr_w = getattr(w, "_v4_studio_rec", None)
                    if sr_w is not None:
                        sr_w.active = False
                        sr_w.waiting = False
                        sr_w.anchor_sec = 0.0
                        sr_w.user_cursor_sec = None
                        sr_w.open_notes.clear()
                except Exception:
                    pass
                for ap in w.findChildren(_V3QF, "AcademyPanel"):
                    try:
                        if hasattr(ap, "deactivate"): ap.deactivate()
                        else: ap.hide()
                    except Exception: pass
                if getattr(w, "_academy_panel", None) is not None:
                    try:
                        if hasattr(w._academy_panel, "deactivate"): w._academy_panel.deactivate()
                        else: w._academy_panel.hide()
                    except Exception: pass
                if getattr(w, "_v3_school_dlg", None) is not None:
                    try: w._v3_school_dlg.close()
                    except Exception: pass
    return res
_V3FD.getOpenFileName = _v3_get_open_file_name
