from PyQt6.QtCore import QTimer

def _get_kb_bounds(win):
    kb = getattr(win, "keyboard", None)
    lo, hi = 21, 108
    if kb is not None and hasattr(kb, "get_keyboard_range"):
        try:
            r_val = kb.get_keyboard_range() if callable(kb.get_keyboard_range) else kb.get_keyboard_range
            if isinstance(r_val, (tuple, list)) and len(r_val) == 2:
                lo, hi = int(r_val.__getitem__(0)), int(r_val.__getitem__(1))
        except Exception:
            pass
    if (lo, hi) == (21, 108) and win is not None:
        cb = getattr(win, "combo_keys", None)
        if cb is not None:
            try:
                txt = str(cb.currentData() or cb.currentText() or "")
                if "76" in txt: lo, hi = 28, 103
                elif "61" in txt: lo, hi = 36, 96
            except Exception:
                pass
    return lo, hi

def attach_training_midi_fix(win):
    if win is None or getattr(win, "_v3_training_fix_ok", False):
        return
    win._v3_training_fix_ok = True

    def _filter_out_of_range():
        if not getattr(win, "_training_active", False):
            return
        rem = getattr(win, "_training_event_remaining", None)
        if not isinstance(rem, set) or not rem:
            return
        lo, hi = _get_kb_bounds(win)
        in_range = {int(n) for n in rem if lo <= int(n) <= hi}
        if len(in_range) < len(rem):
            win._training_event_remaining = in_range
            # Если ВСЕ ноты этого шага выходят за пределы 61/76 клавиш — засчитываем шаг и идём дальше
            if not in_range:
                win._training_correct = int(getattr(win, "_training_correct", 0)) + 1
                end_idx = int(getattr(win, "_training_event_end_idx", getattr(win, "_training_event_idx", 0) + 1))
                win._training_event_idx = end_idx
                QTimer.singleShot(90, lambda: win._prepare_training_event() if getattr(win, "_training_active", False) else None)

    if hasattr(win, "_prepare_training_event") and callable(win._prepare_training_event):
        _orig_prep = win._prepare_training_event
        def _range_safe_prepare(*a, **kw):
            res = _orig_prep(*a, **kw)
            _filter_out_of_range()
            return res
        win._prepare_training_event = _range_safe_prepare

    kb = getattr(win, "keyboard", None)
    if kb is not None and hasattr(kb, "set_active_notes") and callable(kb.set_active_notes):
        _orig_set_act = kb.set_active_notes
        def _synced_set_active_notes(all_n=(), right_n=(), left_n=(), *a, **kw):
            res = _orig_set_act(all_n, right_n, left_n, *a, **kw)
            if getattr(win, "_training_active", False):
                lo, hi = _get_kb_bounds(win)
                vis = {int(x) for x in (set(all_n or ()) | set(right_n or ()) | set(left_n or ())) if lo <= int(x) <= hi}
                rem = getattr(win, "_training_event_remaining", None)
                if vis and isinstance(rem, set) and rem:
                    common = rem & vis
                    win._training_event_remaining = set(common) if common else set(vis)
                _filter_out_of_range()
            return res
        kb.set_active_notes = _synced_set_active_notes

    if hasattr(win, "_on_midi_note_on") and callable(win._on_midi_note_on):
        _orig_midi_on = win._on_midi_note_on
        def _unblocked_training_midi_on(note, velocity=85, channel=0, *a, **kw):
            n = int(note)
            if getattr(win, "_training_active", False):
                rem = getattr(win, "_training_event_remaining", None)
                if isinstance(rem, set) and n in rem:
                    held = getattr(win, "_midi_notes", None)
                    if isinstance(held, set):
                        held.discard(n)
            return _orig_midi_on(n, velocity, channel, *a, **kw)
        win._on_midi_note_on = _unblocked_training_midi_on
