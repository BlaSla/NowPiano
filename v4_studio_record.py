import time
from PyQt6.QtCore import Qt, QTimer, QEvent, QObject
from PyQt6.QtWidgets import QPushButton, QToolButton, QToolBar, QWidget


class _RecBtnClickFilter(QObject):
    def __init__(self, rec):
        super().__init__(rec)
        self.rec = rec
    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.MouseButtonRelease and ev.button() == Qt.MouseButton.LeftButton:
            if obj.rect().contains(ev.position().toPoint()):
                self.rec.toggle()
                return True
        return False

class _V4StudioRecorder(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.active = False
        self.waiting = False
        self.anchor_sec = 0.0
        self.user_cursor_sec = None
        self.t0 = 0.0
        self._time_scale = 1.0
        self.open_notes = {}

        self.timer = QTimer(self)
        self.timer.setInterval(30)
        self.timer.timeout.connect(self._on_tick)
        self._hook_inputs()

    def _get_rec_btn(self):
        b = self.win.findChild(QPushButton, "btn_record") or self.win.findChild(QToolButton, "btn_record")
        if b is None:
            tb = getattr(self.win, "_v4_tb", None) or next(iter(self.win.findChildren(QToolBar)), None)
            if tb is not None:
                btns = [x for x in tb.findChildren((QPushButton, QToolButton)) if x.width() >= 30]
                if len(btns) >= 4:
                    b = btns[3]
        return b

    def _cur_sec(self):
        if not self.active or self.waiting:
            return float(self.anchor_sec)
        return float(self.anchor_sec + (time.monotonic() - self.t0))

    def _safe_refresh(self, now_t=None):
        sv = getattr(self.win, "staff_view", None)
        if sv is None:
            return
        t_val = self._cur_sec() if now_t is None else float(now_t)
        mr = getattr(self.win, "midi_recorder", None)
        if mr is not None:
            mr._v3_wait = self.waiting
            mr._v3_anchor = self.anchor_sec
        try:
            if hasattr(self.win, "_refresh_live_score"):
                self.win._refresh_live_score()
        except Exception:
            pass
        evs = getattr(self.win, "events", None) or []
        sv._live_recording = (len(evs) == 0)
        dur = max(float(getattr(sv, "duration", 0.0) or 0.0), t_val + 10.0, 12.0)
        sv.duration = dur

        vis_pos = t_val
        if evs and hasattr(sv, "_x_at_time"):
            try:
                last_ev = evs[-1]
                ev_t = float(getattr(last_ev, "time_seconds", getattr(last_ev, "start", t_val)))
                if t_val > 0.02 and abs(ev_t - t_val) > 0.05:
                    self._time_scale = ev_t / t_val
                sc = float(getattr(self, "_time_scale", 1.0))
                vis_pos = t_val * sc
            except Exception:
                vis_pos = t_val

        self.win.position = vis_pos
        sv._v3_line_x = None
        try: sv.set_position(vis_pos)
        except Exception: pass
        if hasattr(sv, "_x_at_time"):
            try: sv._v3_line_x = float(sv._x_at_time(vis_pos))
            except Exception: pass
        sv.update()
    def start(self):
        if self.active:
            return
        sv = getattr(self.win, "staff_view", None)
        if sv is None:
            return

        # Rule: if score is currently playing, pause/stop playback first while keeping current cursor position
        saved_play_pos = max(0.0, float(getattr(sv, "position", getattr(self.win, "position", 0.0)) or 0.0))
        is_playing = bool(getattr(self.win, "_is_playing", False) or getattr(self.win, "is_playing", False))
        play_tmr = getattr(self.win, "_play_timer", None) or getattr(self.win, "play_timer", None)
        if play_tmr is not None and hasattr(play_tmr, "isActive") and play_tmr.isActive():
            is_playing = True
            try: play_tmr.stop()
            except Exception: pass
        if is_playing:
            for m_stop in ("_toolbar_pause", "_pause", "_toolbar_stop", "_stop"):
                if hasattr(self.win, m_stop):
                    try: getattr(self.win, m_stop)(); break
                    except Exception: pass
            aud_s = getattr(self.win, "audio", None)
            if aud_s is not None and hasattr(aud_s, "all_notes_off"):
                try: aud_s.all_notes_off()
                except Exception: pass
            self.user_cursor_sec = saved_play_pos
            self.win.position = saved_play_pos
            try: sv.set_position(saved_play_pos)
            except Exception: pass

        cur_pos = self.user_cursor_sec if self.user_cursor_sec is not None else saved_play_pos
        mr_chk = getattr(self.win, "midi_recorder", None)
        has_notes = bool(getattr(self.win, "events", None)) or bool(getattr(mr_chk, "_v3_done_recs", None)) or bool(getattr(mr_chk, "_v3_base_recs", None))
        if not has_notes and cur_pos <= 0.05:
            clr = self.win.findChild(QPushButton, "btn_clear_score")
            if clr is not None:
                try: clr.click()
                except Exception: pass
            self.anchor_sec = 0.0
        else:
            self.anchor_sec = float(cur_pos)

        mr = getattr(self.win, "midi_recorder", None)
        if mr is not None:
            try:
                cur_evs_list = list(getattr(self.win, "events", None) or [])
                if cur_evs_list and not getattr(mr, "_v3_base_recs", None) and not getattr(mr, "_v3_done_recs", None):
                    base_list = []
                    for ev in cur_evs_list:
                        st = float(getattr(ev, "time_seconds", getattr(ev, "start", 0.0)) or 0.0)
                        du = max(0.12, float(getattr(ev, "duration", 0.25) or 0.25))
                        notes = getattr(ev, "notes", None)
                        if not notes and getattr(ev, "midi", None) is not None:
                            notes = [getattr(ev, "midi")]
                        for m in (notes or []):
                            if m is not None:
                                base_list.append({"note": int(m), "start": st, "duration": du})
                    mr._v3_base_recs = base_list
                    if not hasattr(mr, "_v3_done_recs"):
                        mr._v3_done_recs = []
            except Exception:
                pass
            mr._state = "recording"
            mr._v3_wait = True
            mr._v3_anchor = self.anchor_sec
            mr._v3_t0 = 0.0

        self.open_notes.clear()
        self._time_scale = 1.0
        self.t0 = 0.0
        self.waiting = True
        self.active = True
        self.win._v4_rec_active = True
        self.win._live_midi_score_active = True

        if hasattr(self.win, "_set_display_view"):
            try: self.win._set_display_view("staff")
            except Exception: pass
        if hasattr(self.win, "pdf_view") and self.win.pdf_view is not None:
            try: self.win.pdf_view.setVisible(False)
            except Exception: pass

        sv.setVisible(True)
        self._safe_refresh(self.anchor_sec)
        self.timer.start()
        btn = self._get_rec_btn()
        if btn is not None:
            btn.setChecked(True)
            btn.update()


    def _sync_events_for_playback(self):
        mr = getattr(self.win, "midi_recorder", None)
        if mr is None:
            return
        all_r = list(getattr(mr, "_v3_base_recs", None) or []) + list(getattr(mr, "_v3_done_recs", None) or [])
        if not all_r:
            return
        from types import SimpleNamespace
        bpm_v = max(30.0, float(getattr(self.win, "bpm", 72.0) or 72.0))
        sec_q = 60.0 / bpm_v
        _names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")

        evs_out = []
        clean_r = []
        for r in sorted(all_r, key=lambda x: (float(x.get("start") or 0.0), int(x.get("note") or 60))):
            if not isinstance(r, dict) or r.get("note") is None:
                continue
            m = int(r.get("note", 60))
            st = float(r.get("start") or 0.0)
            du = max(0.15, float(r.get("duration") or 0.25))
            clean_r.append({"note": m, "start": st, "duration": du})
            n_str = f"{_names[m % 12]}{(m // 12) - 1}"
            evs_out.append(SimpleNamespace(
                midi=m, notes=[m], note_names={m: n_str},
                time_seconds=st, start=st, end=st + du, offset_q=st / sec_q,
                duration=du, duration_q=du / sec_q,
                hand="R" if m >= 60 else "L", part=0 if m >= 60 else 1,
                voice=1, velocity=88, channel=0,
                fingerings={}, lyrics={}, articulations={}, ties={}
            ))

        if evs_out:
            dur_tot = max(float(getattr(self.win, "duration", 0.0) or 0.0), max(float(e.time_seconds) + float(e.duration) for e in evs_out) + 1.0)
            self.win.events = evs_out
            self.win.duration = dur_tot
            self.win._v3_master_records = clean_r
            self.win._v3_has_overdubs = True
            for cache_attr in ("_play_events", "_scheduled_events", "_midi_play_events", "_playback_queue"):
                if hasattr(self.win, cache_attr):
                    try: setattr(self.win, cache_attr, list(evs_out))
                    except Exception: pass
            sv = getattr(self.win, "staff_view", None)
            if sv is not None:
                sv.duration = dur_tot
                try: sv.set_events(evs_out, dur_tot)
                except Exception: pass
                sv.update()

    def stop(self):
        if not self.active:
            return
        try:
            now_t = self._cur_sec()
            mr = getattr(self.win, "midi_recorder", None)
            for m, st in list(self.open_notes.items()):
                if mr is not None and hasattr(mr, "_v3_done_recs"):
                    du = max(0.18, now_t - float(st))
                    mr._v3_done_recs.append({"note": int(m), "start": float(st), "duration": float(du)})
            self.open_notes.clear()
            if mr is not None:
                mr._state = "stopped"
                mr._v3_wait = False

            self.user_cursor_sec = now_t
            if mr is not None:
                all_r = list(getattr(mr, "_v3_base_recs", None) or []) + list(getattr(mr, "_v3_done_recs", None) or [])
                if all_r:
                    from types import SimpleNamespace
                    bpm_v = max(30.0, float(getattr(self.win, "bpm", 72.0) or 72.0))
                    sec_q = 60.0 / bpm_v
                    _names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
                    evs_out = []
                    clean_r = []
                    for r in all_r:
                        if not isinstance(r, dict) or r.get("note") is None:
                            continue
                        m = int(r.get("note", 60))
                        st = float(r.get("start") or 0.0)
                        du = max(0.15, float(r.get("duration") or 0.25))
                        clean_r.append({"note": m, "start": st, "duration": du})
                        n_str = f"{_names[m % 12]}{(m // 12) - 1}"
                        evs_out.append(SimpleNamespace(
                            midi=m, notes=[m], note_names={m: n_str},
                            time_seconds=st, start=st, offset_q=st / sec_q,
                            duration=du, duration_q=du / sec_q,
                            hand="R" if m >= 60 else "L", part=0 if m >= 60 else 1,
                            voice=1, velocity=88
                        ))
                    evs_out.sort(key=lambda e: (e.time_seconds, e.midi))
                    if evs_out:
                        self.win._v3_master_records = clean_r
                        self.win._v3_has_overdubs = True
                        if hasattr(self.win, "_refresh_live_score"):
                            try:
                                was_act = bool(getattr(self.win, "_live_midi_score_active", False))
                                self.win._live_midi_score_active = True
                                self.win._refresh_live_score()
                                self.win._live_midi_score_active = was_act
                            except Exception:
                                pass
            self._sync_events_for_playback()
        except Exception:
            pass
        finally:
            self.active = False
            self.waiting = False
            self.win._v4_rec_active = False
            self.win._live_midi_score_active = False
            try: self.timer.stop()
            except Exception: pass
            sv = getattr(self.win, "staff_view", None)
            if sv is not None:
                sv._live_recording = False
                try: sv.update()
                except Exception: pass
            btn = self._get_rec_btn()
            if btn is not None:
                try:
                    btn.setChecked(False)
                    btn.update()
                except Exception:
                    pass

    def toggle(self):
        if self.active:
            self.stop()
        else:
            self.start()

    def on_note_on(self, midi: int):
        if not self.active:
            return
        m = int(midi)
        now_mono = time.monotonic()
        last_map = getattr(self, "_last_press_mono", {})
        if now_mono - last_map.get(m, 0.0) < 0.12:
            return
        last_map[m] = now_mono
        self._last_press_mono = last_map

        mr = getattr(self.win, "midi_recorder", None)
        if self.waiting:
            if mr is not None:
                all_recs = list(getattr(mr, "_v3_base_recs", None) or []) + list(getattr(mr, "_v3_done_recs", None) or [])
                near = [float(r["start"]) for r in all_recs if abs(float(r.get("start", -99.0)) - float(self.anchor_sec)) <= 0.25]
                if near:
                    self.anchor_sec = min(near, key=lambda s: abs(s - float(self.anchor_sec)))
            self.waiting = False
            self.t0 = now_mono
            if mr is not None:
                mr._v3_anchor = float(self.anchor_sec)
                mr._v3_t0 = float(self.t0)
                mr._v3_wait = False
        now_t = self._cur_sec()
        self.open_notes[m] = now_t
        self._safe_refresh(now_t)

    def on_note_off(self, midi: int):
        if not self.active:
            return
        m = int(midi)
        self.open_notes.pop(m, None)
        self._safe_refresh(self._cur_sec())

    def _on_tick(self):
        if not self.active:
            return
        btn = self._get_rec_btn()
        if btn is not None:
            btn.update()
        if not self.waiting:
            self._safe_refresh(self._cur_sec())

    def _hook_inputs(self):
        aud = getattr(self.win, "audio", None)
        if aud is not None and hasattr(aud, "note_on") and not getattr(aud, "_v4_sr_hooked", False):
            aud._v4_sr_hooked = True
            orig_on = aud.note_on
            orig_off = getattr(aud, "note_off", None)
            def _wrapped_on(pitch, vel=88, *a, **kw):
                res = orig_on(pitch, vel, *a, **kw)
                self.on_note_on(int(pitch))
                return res
            def _wrapped_off(pitch, *a, **kw):
                res = orig_off(pitch, *a, **kw) if callable(orig_off) else None
                self.on_note_off(int(pitch))
                return res
            aud.note_on = _wrapped_on
            if callable(orig_off):
                aud.note_off = _wrapped_off

        play_btn = self.win.findChild(QPushButton, "btn_play") or self.win.findChild(QToolButton, "btn_play")
        if play_btn is not None and not getattr(play_btn, "_v4_sr_play", False):
            play_btn._v4_sr_play = True
            play_btn.pressed.connect(lambda: self._sync_events_for_playback())
        stop_btn = self.win.findChild(QPushButton, "btn_stop") or self.win.findChild(QToolButton, "btn_stop")
        if stop_btn is not None and not getattr(stop_btn, "_v4_sr_stop", False):
            stop_btn._v4_sr_stop = True
            stop_btn.clicked.connect(lambda _=False: self.stop())

        sv = getattr(self.win, "staff_view", None)
        if sv is not None and not getattr(sv, "_v4_sr_sv", False):
            sv._v4_sr_sv = True
            def _sync_idle_cursor():
                if self.active:
                    return
                try:
                    pos_s = max(0.0, float(getattr(sv, "position", getattr(self.win, "position", 0.0)) or 0.0))
                    sc = max(0.1, float(getattr(self, "_time_scale", 1.0)))
                    self.user_cursor_sec = pos_s / sc
                    self.anchor_sec = self.user_cursor_sec
                    hits = []
                    seen = set()
                    mr_h = getattr(self.win, "midi_recorder", None)
                    recs = list(getattr(mr_h, "_v3_base_recs", None) or []) + list(getattr(mr_h, "_v3_done_recs", None) or [])
                    for r in recs:
                        st = float(r.get("start", -99.0))
                        du = float(r.get("duration", 0.25))
                        m = int(r.get("note", -1))
                        if m >= 0 and abs(st - self.anchor_sec) <= 0.08:
                            if m not in seen:
                                seen.add(m)
                                hits.append((st, du, m, None))
                    if hits and hasattr(sv, "_x_at_time"):
                        try:
                            exact_st = float(hits[0][0])
                            sv._v3_line_x = float(sv._x_at_time(exact_st))
                            self.anchor_sec = exact_st
                            self.user_cursor_sec = exact_st
                        except Exception:
                            pass
                    if getattr(self.win, "_v3_hits", None) != hits:
                        self.win._v3_hits = hits
                        sv.update()
                        for w_ch in self.win.findChildren(QWidget):
                            if getattr(w_ch, "_v4_p61", False):
                                w_ch.update()
                except Exception:
                    pass
            idle_tmr = QTimer(self)
            idle_tmr.setInterval(80)
            idle_tmr.timeout.connect(_sync_idle_cursor)
            idle_tmr.start()

def attach_studio_recorder(win):
    if getattr(win, "_v4_studio_rec", None) is not None:
        return
    rec = _V4StudioRecorder(win)
    win._v4_studio_rec = rec
    btn = rec._get_rec_btn()
    if btn is not None:
        btn.setStyleSheet("")
        btn.setStyleSheet = lambda *a, **kw: None
        flt = _RecBtnClickFilter(rec)
        btn._v4_rec_flt = flt
        btn.installEventFilter(flt)
