import random, threading

def attach_human_piano(win):
    ae = getattr(win, "audio", None)
    if ae is None or getattr(ae, "_v3_smooth_legato_ok", False):
        return
    ae._v3_smooth_legato_ok = True

    _orig_on = getattr(ae, "note_on", None)
    _orig_off = getattr(ae, "note_off", None)
    if not callable(_orig_on):
        return

    ae._v3_pending_offs = {}

    def _smooth_note_on(pitch, vel=82, *a, **kw):
        m = int(pitch)
        ae._v3_pending_offs[m] = ae._v3_pending_offs.get(m, 0) + 1
        v_in = int(vel) if vel is not None else 82
        soft_v = max(48, min(106, int(round(62 + (v_in - 60) * 0.65 + random.randint(-3, 3)))))
        return _orig_on(m, soft_v, *a, **kw)

    ae.note_on = _smooth_note_on

    if callable(_orig_off):
        def _smooth_note_off(pitch, *a, **kw):
            m = int(pitch)
            tok = ae._v3_pending_offs.get(m, 0) + 1
            ae._v3_pending_offs[m] = tok
            def _delayed_off(note_m=m, expected_tok=tok):
                if ae._v3_pending_offs.get(note_m) == expected_tok:
                    try:
                        _orig_off(note_m, *a, **kw)
                    except Exception:
                        pass
            t = threading.Timer(0.135, _delayed_off)
            t.daemon = True
            t.start()
        ae.note_off = _smooth_note_off
