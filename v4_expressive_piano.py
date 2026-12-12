import math, random
from PyQt6.QtCore import Qt, QTimer, QObject
from PyQt6.QtWidgets import QPushButton

class _V4ExpressivePiano(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.enabled = True
        self._last_chord_time = -10.0
        self._chord_pitches = []
        self._last_bass = None
        self._pedal_down = False
        self._rng = random.Random(42)

        self._setup_synth_acoustics()
        self._hook_audio()

    def _get_fs(self):
        aud = getattr(self.win, "audio", None)
        if aud is None:
            return None
        for attr in ("fs", "_fs", "synth", "_synth"):
            fs = getattr(aud, attr, None)
            if fs is not None:
                return fs
        return None

    def _setup_synth_acoustics(self):
        fs = self._get_fs()
        if fs is None:
            return
        try:
            # Warm concert hall reverb & subtle stereo chorus for singing piano tone
            if hasattr(fs, "set_reverb"):
                fs.set_reverb(0.68, 0.42, 0.85, 0.36)
            elif hasattr(fs, "setting"):
                fs.setting("synth.reverb.active", 1)
                fs.setting("synth.reverb.room-size", 0.68)
                fs.setting("synth.reverb.damp", 0.42)
                fs.setting("synth.reverb.width", 0.85)
                fs.setting("synth.reverb.level", 0.36)
            if hasattr(fs, "set_chorus"):
                fs.set_chorus(2, 0.35, 0.25, 1.8, 0)
            if hasattr(fs, "cc"):
                fs.cc(0, 11, 118)  # Expression CC11
                fs.cc(0, 74, 60)   # Mellow warm brightness
        except Exception:
            pass

    def _set_pedal(self, down: bool):
        fs = self._get_fs()
        if fs is None or not hasattr(fs, "cc"):
            return
        try:
            fs.cc(0, 64, 127 if down else 0)
            self._pedal_down = down
        except Exception:
            pass

    def _is_playing_score(self):
        if getattr(self.win, "_v4_rec_active", False):
            return False
        if bool(getattr(self.win, "_is_playing", False) or getattr(self.win, "is_playing", False)):
            return True
        pt = getattr(self.win, "_play_timer", None) or getattr(self.win, "play_timer", None)
        return bool(pt is not None and hasattr(pt, "isActive") and pt.isActive())

    def _compute_human_velocity(self, pitch: int, base_vel: int, pos_sec: float, is_top_voice: bool, is_bass: bool):
        bpm = max(30.0, float(getattr(self.win, "bpm", 72.0) or 72.0))
        beat = pos_sec * (bpm / 60.0)
        beat_in_bar = beat % 4.0

        # 1. Metrical accent (beat 1 strong, beat 3 medium, beats 2 & 4 gentle)
        if beat_in_bar < 0.22:
            metric = 7.0
        elif abs(beat_in_bar - 2.0) < 0.22:
            metric = 3.0
        else:
            metric = -4.0

        # 2. Phrase swell (gentle 4-bar singing arc)
        phrase_phase = ((beat / 16.0) % 1.0) * math.pi
        phrase_swell = math.sin(phrase_phase) * 9.0

        # 3. Voicing: sing out top melody, soften inner accompaniment
        if is_top_voice and pitch >= 60:
            voicing = 15.0
        elif is_bass and pitch < 55:
            voicing = 2.0
        elif pitch < 60:
            voicing = -13.0
        else:
            voicing = -7.0

        # 4. Subtle human touch variation
        jitter = self._rng.uniform(-3.5, 3.5)
        v = int(round(float(base_vel) + metric + phrase_swell + voicing + jitter))
        return max(34, min(118, v))

    def _hook_audio(self):
        aud = getattr(self.win, "audio", None)
        if aud is None or not hasattr(aud, "note_on") or getattr(aud, "_v4_expr_hooked", False):
            return
        aud._v4_expr_hooked = True
        orig_on = aud.note_on
        orig_off = getattr(aud, "note_off", None)

        def _human_note_on(pitch, vel=88, *a, **kw):
            m = int(pitch)
            if not self.enabled or not self._is_playing_score():
                return orig_on(m, vel, *a, **kw)

            pos_s = float(getattr(self.win, "position", 0.0) or 0.0)
            # Group simultaneous notes into chord slice (within 45ms)
            if abs(pos_s - self._last_chord_time) > 0.045:
                self._last_chord_time = pos_s
                self._chord_pitches = []
                # Collect all pitches starting at this timestamp from win.events
                for ev in (getattr(self.win, "events", None) or []):
                    st = float(getattr(ev, "time_seconds", getattr(ev, "start", -99.0)) or -99.0)
                    if abs(st - pos_s) <= 0.05:
                        ns = getattr(ev, "notes", None) or ([getattr(ev, "midi")] if getattr(ev, "midi", None) is not None else [])
                        for n in ns:
                            if n is not None:
                                self._chord_pitches.append(int(n))
                if not self._chord_pitches:
                    self._chord_pitches = [m]

                # Smart Sustain Pedal: re-pedal cleanly when bass harmony changes
                low_note = min(self._chord_pitches)
                if low_note < 60 and low_note != self._last_bass:
                    self._last_bass = low_note
                    if self._pedal_down:
                        self._set_pedal(False)
                    QTimer.singleShot(32, lambda: self._set_pedal(True) if (self.enabled and self._is_playing_score()) else None)
                elif not self._pedal_down:
                    self._set_pedal(True)

            top_p = max(self._chord_pitches) if self._chord_pitches else m
            low_p = min(self._chord_pitches) if self._chord_pitches else m
            is_top = (m == top_p)
            is_bass = (m == low_p and m < 60)

            h_vel = self._compute_human_velocity(m, int(vel or 88), pos_s, is_top, is_bass)

            # Micro-timing: melody speaks slightly ahead, inner voices roll gently (6..16ms)
            if is_top or len(self._chord_pitches) <= 1:
                return orig_on(m, h_vel, *a, **kw)
            else:
                delay_ms = int(min(18, max(5, (top_p - m) * 0.45 + self._rng.uniform(0, 4))))
                QTimer.singleShot(delay_ms, lambda p=m, v=h_vel: orig_on(p, v, *a, **kw))
                return None

        def _human_note_off(pitch, *a, **kw):
            if not self._is_playing_score() and self._pedal_down:
                self._set_pedal(False)
            return orig_off(int(pitch), *a, **kw) if callable(orig_off) else None

        aud.note_on = _human_note_on
        if callable(orig_off):
            aud.note_off = _human_note_off

        # Release pedal automatically when Stop/Pause is pressed
        for bname in ("btn_stop", "btn_pause"):
            b = self.win.findChild(QPushButton, bname)
            if b is not None and not getattr(b, "_v4_ped_rel", False):
                b._v4_ped_rel = True
                b.clicked.connect(lambda _=False: self._set_pedal(False))

def attach_expressive_piano(win):
    if getattr(win, "_v4_expr_piano", None) is not None:
        return
    win._v4_expr_piano = _V4ExpressivePiano(win)