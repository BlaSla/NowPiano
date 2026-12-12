import os, time
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton

try:
    from academy_i18n import get_cur_lang as _arr_lang
except Exception:
    def _arr_lang(): return "ru"

ARR_TR = {
    "ru": {
        "prompt_start": "🪄 Нажмите первую клавишу — ритм, длительности и сила нажатия запишутся в ноты!",
        "prompt_note": "🎵 Нота #{n} (сила {v}) — ритм и длительности учитываются!",
        "prompt_warn": "⚠️ Сначала наиграйте мелодию на клавиатуре!",
        "prompt_done": "✅ Сохранено ({n} нот с живым ритмом и силой нажатия)! Жмите ▶ Play!",
        "prompt_reset": "🪄 Очищено! Нажмите первую клавишу для новой мелодии...",
        "prompt_loaded": "🎼 Распознана сольная партия ({n} нот, бас пуст)! Выберите стиль и жмите «✨ Подобрать бас/аккорды»",
        "prompt_has_bass": "ℹ️ Басовая партия уже заполнена — автоподбор работает только когда заполнена только сольная партия.",
        "btn_gen": "✨ Подобрать и отрисовать бас/аккорды",
        "btn_clr": "🗑 Сброс",
        "pats": ("1. Бас + Квинта (1–5)", "2. Аккорды (Трезвучия)", "3. Вальс 3/4 (Ум-па-па)", "4. Арпеджио (1–5–8–5)", "5. Альбертиевы басы (1–5–3–5)", "6. Баллада (1–5–8–10)", "7. Полька / Марш (Бас–Аккорд)", "8. Октавы (1 + 8)"),
        "rhs": ("Пр. рука: Соло (1 нота)", "Пр. рука: Мелодия аккордами"),
    },
    "en": {
        "prompt_start": "🪄 Press your first key — real rhythm, note durations & touch velocity will be recorded!",
        "prompt_note": "🎵 Note #{n} (velocity {v}) — rhythm & timing captured!",
        "prompt_warn": "⚠️ Please play a melody on the keyboard first!",
        "prompt_done": "✅ Saved ({n} notes with live rhythm & velocity)! Press ▶ Play!",
        "prompt_reset": "🪄 Cleared! Press your first key for a new melody...",
        "prompt_loaded": "🎼 Solo score loaded ({n} notes, empty bass)! Pick a style & click «✨ Generate Bass / Chords»",
        "prompt_has_bass": "ℹ️ Bass staff already has notes — auto-arranger only runs when only the solo staff is filled.",
        "btn_gen": "✨ Generate & Draw Bass / Chords",
        "btn_clr": "🗑 Reset",
        "pats": ("1. Bass + Fifth (1–5)", "2. Triads (Chords)", "3. Waltz 3/4 (Oom-pah-pah)", "4. Arpeggio (1–5–8–5)", "5. Alberti Bass (1–5–3–5)", "6. Ballad (1–5–8–10)", "7. Polka / March (Bass–Chord)", "8. Octaves (1 + 8)"),
        "rhs": ("Right Hand: Solo (1 Note)", "Right Hand: Chord Melody"),
    },
    "zh": {
        "prompt_start": "🪄 按下第一个琴键——系统将自动记录真实节奏、时值与触键力度！",
        "prompt_note": "🎵 第 #{n} 音（力度 {v}）——已记录真实节奏与时值！",
        "prompt_warn": "⚠️ 请先在琴键上弹奏一段旋律！",
        "prompt_done": "✅ 已保存（{n} 个带真实节奏与力度的音符）！请按 ▶ 播放！",
        "prompt_reset": "🪄 已清空！请按下第一个琴键开始创作新旋律...",
        "prompt_loaded": "🎼 检测到单声部旋律（{n} 个音符，低音为空）！请选择伴奏风格并点击「✨ 智能配低音与和弦」",
        "prompt_has_bass": "ℹ️ 低音谱表已有音符——智能配伴奏仅在仅有高音单声部时启用。",
        "btn_gen": "✨ 智能配低音与和弦",
        "btn_clr": "🗑 重置",
        "pats": ("1. 低音 + 五度 (1–5)", "2. 三和弦伴奏", "3. 华尔兹 3/4 拍", "4. 琶音伴奏 (1–5–8–5)", "5. 阿尔贝蒂低音 (1–5–3–5)", "6. 抒情民谣 (1–5–8–10)", "7. 波尔卡 / 进行曲", "8. 八度低音 (1 + 8)"),
        "rhs": ("右手：单音旋律", "右手：和弦旋律"),
    },
}

def _at(key: str):
    l = str(_arr_lang() or "ru").lower()[:2]
    mp = ARR_TR.get(l, ARR_TR["ru"])
    return mp.get(key, ARR_TR["ru"].get(key, key))

NAMES_12 = ("C", "C", "D", "E", "E", "F", "F", "G", "A", "A", "B", "B")
ALTERS_12 = (0, 1, 0, -1, 0, 0, 1, 0, -1, 0, -1, 0)
DUR_TABLE = ((1, "16th", False), (2, "eighth", False), (3, "eighth", True), (4, "quarter", False), (6, "quarter", True), (8, "half", False), (12, "half", True), (16, "whole", False))

def _quantize_ticks(sec: float, bpm: int) -> int:
    q_sec = 60.0 / float(max(30, min(260, bpm)))
    raw = max(1, int(round(sec / (q_sec / 4.0))))
    return min(DUR_TABLE, key=lambda d: abs(d.__getitem__(0) - raw)).__getitem__(0)

def _ticks_to_xml_tags(ticks: int):
    for t_val, t_name, has_dot in DUR_TABLE:
        if t_val == ticks: return t_name, ("<dot/>" if has_dot else "")
    return "quarter", ""

def _note_xml_rhythm(midi_v: int, ticks: int, vel: int, voice: int, staff: int, chord: bool = False) -> str:
    pc = int(midi_v) % 12
    st, alt, oc = NAMES_12.__getitem__(pc), ALTERS_12.__getitem__(pc), (int(midi_v) // 12) - 1
    ch_t = "<chord/>" if chord else ""
    alt_t = f"<alter>{alt}</alter>" if alt != 0 else ""
    t_name, dot_t = _ticks_to_xml_tags(ticks)
    dyn_pct = int(round((max(20, min(127, int(vel))) / 90.0) * 100.0))
    return f'<note dynamics="{dyn_pct}">{ch_t}<pitch><step>{st}</step>{alt_t}<octave>{oc}</octave></pitch><duration>{ticks}</duration><voice>{voice}</voice><type>{t_name}</type>{dot_t}<staff>{staff}</staff></note>'

def _rest_xml_rhythm(ticks: int, voice: int, staff: int) -> str:
    t_name, dot_t = _ticks_to_xml_tags(ticks)
    return f"<note><rest/><duration>{ticks}</duration><voice>{voice}</voice><type>{t_name}</type>{dot_t}<staff>{staff}</staff></note>"

def _detect_global_key(all_items):
    # Взвешиваем ноты всей мелодии по длительности, чтобы точно определить тональность (из 24 мажорных и минорных)
    pc_w = {k: 0.0 for k in range(12)}
    last_pc = 0
    for it in all_items:
        m = it.get("midi")
        if m is not None:
            pc = int(m) % 12
            pc_w[pc] += float(it.get("ticks", 4))
            last_pc = pc
    pc_w[last_pc] += 6.0  # Тоника в конце мелодии

    best_key = (0, False)
    best_sc = -1e9
    for tonic in range(12):
        # Мажорная гамма + 24 гармония
        maj_set = set((tonic + iv) % 12 for iv in (0, 2, 4, 5, 7, 9, 11))
        sc_maj = sum(pc_w[k] for k in maj_set) - 1.4 * sum(pc_w[k] for k in range(12) if k not in maj_set)
        if last_pc == tonic: sc_maj += 5.0
        if sc_maj > best_sc:
            best_sc, best_key = sc_maj, (tonic, False)

        # Натуральный + гармонический минор (включая повышенную VII ступень для доминанты V7)
        min_set = set((tonic + iv) % 12 for iv in (0, 2, 3, 5, 7, 8, 10, 11))
        sc_min = sum(pc_w[k] for k in min_set) - 1.4 * sum(pc_w[k] for k in range(12) if k not in min_set)
        if last_pc == tonic: sc_min += 5.5
        if sc_min > best_sc:
            best_sc, best_key = sc_min, (tonic, True)
    return best_key

def _best_chord_for_bar(bar_events, key_info=(0, False), is_last_bar=False):
    tonic, key_is_min = key_info
    # Считаем вес каждой ноты такта с учётом длительности и сильных долей (1-я и 3-я доли)
    note_weights = {}
    tick_pos = 0
    first_pc = None
    for ev in bar_events:
        m = ev.get("midi")
        tk = float(ev.get("ticks", 4))
        if m is not None:
            pc = int(m) % 12
            if first_pc is None:
                first_pc = pc
            beat_mult = 2.6 if tick_pos == 0 else (1.8 if tick_pos == 8 else 1.0)
            note_weights[pc] = note_weights.get(pc, 0.0) + tk * beat_mult
        tick_pos += int(tk)

    # Строим диатонические функции (I, IV, V, V7, vi/VI, ii/iv) для найденной тональности + все 24 трезвучия
    if not key_is_min:
        diatonic = (
            (tonic, False, False, 5.5),                # I
            ((tonic + 5) % 12, False, False, 4.2),     # IV
            ((tonic + 7) % 12, False, True, 4.5),      # V7
            ((tonic + 9) % 12, True, False, 3.8),      # vi
            ((tonic + 2) % 12, True, False, 3.4),      # ii
            ((tonic + 4) % 12, True, False, 2.8),      # iii
        )
    else:
        diatonic = (
            (tonic, True, False, 5.8),                 # i
            ((tonic + 5) % 12, True, False, 4.4),      # iv
            ((tonic + 7) % 12, False, True, 4.8),      # V7 (гармоническая доминанта!)
            ((tonic + 8) % 12, False, False, 3.6),     # VI
            ((tonic + 3) % 12, False, False, 3.6),     # III
            ((tonic + 10) % 12, False, False, 3.2),    # VII
        )

    all_cands = list(diatonic)
    for r_pc in range(12):
        all_cands.append((r_pc, False, False, 0.0))
        all_cands.append((r_pc, True, False, 0.0))

    best_choice = (48, False)
    best_score = -1e9
    for r_pc, is_min, is_dom7, func_bonus in all_cands:
        ivs = (0, 3, 7) if is_min else ((0, 4, 7, 10) if is_dom7 else (0, 4, 7))
        chord_pcs = set((r_pc + iv) % 12 for iv in ivs)
        sc = func_bonus
        for pc, w_val in note_weights.items():
            if pc in chord_pcs:
                sc += w_val * 1.5
            else:
                sc -= w_val * 0.9
        if first_pc is not None and first_pc in chord_pcs:
            sc += 4.0
        if is_last_bar and r_pc == tonic and is_min == key_is_min:
            sc += 7.0
        if sc > best_score:
            best_score = sc
            # Басовая нота в удобной большой/малой октаве (C2..B2: MIDI 36..47)
            bass_midi = 36 + r_pc
            if bass_midi < 40:
                bass_midi += 12
            best_choice = (bass_midi, is_min)

    return NAMES_12.__getitem__(best_choice.__getitem__(0) % 12), best_choice.__getitem__(0), best_choice.__getitem__(1)

def _get_bpm(win) -> int:
    for attr in ("bpm_spin", "tempo_spin", "spin_bpm", "sb_bpm"):
        w = getattr(win, attr, None)
        if w is not None and hasattr(w, "value"):
            try:
                v = int(w.value())
                if 20 <= v <= 300: return v
            except Exception: pass
    v = getattr(win, "current_bpm", getattr(win, "bpm", 90))
    return int(v) if isinstance(v, (int, float)) and 20 <= int(v) <= 300 else 90

def _build_arranger_musicxml(mel_events, bpm: int, pat_idx: int, with_bass: bool, harm_rh: bool) -> str:
    out_dir = os.path.join(os.environ.get("PUBLIC") or r"C:\Users\Public", "NowPiano_OMR")
    os.makedirs(out_dir, exist_ok=True)
    mxl_path = os.path.join(out_dir, "live_melody_arranger.musicxml")
    q_items = list()
    for i, ev in enumerate(mel_events):
        dt = max(0.08, mel_events.__getitem__(i + 1).get("t") - ev.get("t")) if (i + 1 < len(mel_events)) else max(0.25, ev.get("dur", 0.45))
        q_items.append({"midi": ev.get("midi"), "vel": ev.get("vel", 85), "ticks": _quantize_ticks(dt, bpm)})

    bars = list(); cur_bar = list(); cur_ticks = 0
    for item in q_items:
        t_need = min(16, item.get("ticks", 4))
        if cur_ticks + t_need > 16 and cur_bar:
            cur_bar.append({"midi": None, "vel": 80, "ticks": 16 - cur_ticks})
            bars.append(cur_bar); cur_bar = list(); cur_ticks = 0
        cur_bar.append({"midi": item.get("midi"), "vel": item.get("vel", 85), "ticks": t_need})
        cur_ticks += t_need
        if cur_ticks == 16:
            bars.append(cur_bar); cur_bar = list(); cur_ticks = 0
    if cur_bar:
        if cur_ticks < 16: cur_bar.append({"midi": None, "vel": 80, "ticks": 16 - cur_ticks})
        bars.append(cur_bar)

    key_info = _detect_global_key(q_items)
    measures = list()
    for b_i, b_items in enumerate(bars, start=1):
        attrs = f'<attributes><divisions>4</divisions><key><fifths>0</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time><staves>2</staves><clef number="1"><sign>G</sign><line>2</line></clef><clef number="2"><sign>F</sign><line>4</line></clef></attributes><direction placement="above"><direction-type><metronome><beat-unit>quarter</beat-unit><per-minute>{int(bpm)}</per-minute></metronome></direction-type></direction>' if b_i == 1 else ""
        pitched = list(x for x in b_items if x.get("midi") is not None)
        _, r, is_min = _best_chord_for_bar(b_items, key_info=key_info, is_last_bar=(b_i == len(bars))) if pitched else ("C", 48, False)
        third = r + (3 if is_min else 4); fifth = r + 7; oct_n = r + 12; tenth = third + 12
        if pat_idx == 0: bass_beats = ((r,), (fifth,), (r,), (fifth,))
        elif pat_idx == 1: bass_beats = ((r, third, fifth), (), (r, third, fifth), ())
        elif pat_idx == 2: bass_beats = ((r,), (third, fifth), (third, fifth), (r,))
        elif pat_idx == 3: bass_beats = ((r,), (fifth,), (oct_n,), (fifth,))
        elif pat_idx == 4: bass_beats = ((r,), (fifth,), (third,), (fifth,))
        elif pat_idx == 5: bass_beats = ((r,), (fifth,), (oct_n,), (tenth,))
        elif pat_idx == 6: bass_beats = ((r,), (third, fifth), (fifth,), (third, fifth))
        else: bass_beats = ((r, oct_n), (), (r, oct_n), ())

        rh_xml = list()
        for it in b_items:
            if it.get("midi") is None:
                rh_xml.append(_rest_xml_rhythm(it.get("ticks", 4), 1, 1))
            else:
                mn = int(it.get("midi"))
                if harm_rh and with_bass:
                    ivs = (0, 3, 7) if is_min else (0, 4, 7)
                    tones = list()
                    for iv in ivs:
                        cand = mn - 12
                        while (cand % 12) != ((r + iv) % 12): cand += 1
                        if cand < mn - 2: tones.append(cand)
                    tones.append(mn)
                    chord_rh = sorted(set(tones))[-3:]
                    for k_i, rn in enumerate(chord_rh): rh_xml.append(_note_xml_rhythm(rn, it.get("ticks", 4), it.get("vel", 85), 1, 1, chord=(k_i > 0)))
                else:
                    rh_xml.append(_note_xml_rhythm(mn, it.get("ticks", 4), it.get("vel", 85), 1, 1, chord=False))

        lh_xml = list()
        for beat in range(4):
            b_grp = bass_beats.__getitem__(beat)
            if with_bass and b_grp:
                for k_i, bn in enumerate(b_grp): lh_xml.append(_note_xml_rhythm(bn, 4, 78, 2, 2, chord=(k_i > 0)))
            else: lh_xml.append(_rest_xml_rhythm(4, 2, 2))
        measures.append(f'<measure number="{b_i}">{attrs}{"".join(rh_xml)}<backup><duration>16</duration></backup>{"".join(lh_xml)}</measure>')

    xml = f'<?xml version="1.0" encoding="UTF-8"?><score-partwise version="3.1"><work><work-title>Arranger Score</work-title></work><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list><part id="P1">{"".join(measures)}</part></score-partwise>'
    with open(mxl_path, "w", encoding="utf-8") as f: f.write(xml)
    return mxl_path

def _build_arranger_musicxml(mel_events, bpm: int, pat_idx: int, with_bass: bool, harm_rh: bool) -> str:
    out_dir = os.path.join(os.environ.get("PUBLIC") or r"C:\Users\Public", "NowPiano_OMR")
    os.makedirs(out_dir, exist_ok=True)
    mxl_path = os.path.join(out_dir, "live_melody_arranger.musicxml")
    q_items = list()
    for i, ev in enumerate(mel_events):
        dt = max(0.08, mel_events.__getitem__(i + 1).get("t") - ev.get("t")) if (i + 1 < len(mel_events)) else max(0.25, ev.get("dur", 0.45))
        q_items.append({"midi": ev.get("midi"), "vel": ev.get("vel", 85), "ticks": _quantize_ticks(dt, bpm)})

    bars = list(); cur_bar = list(); cur_ticks = 0
    for item in q_items:
        t_need = min(16, item.get("ticks", 4))
        if cur_ticks + t_need > 16 and cur_bar:
            cur_bar.append({"midi": None, "vel": 80, "ticks": 16 - cur_ticks})
            bars.append(cur_bar); cur_bar = list(); cur_ticks = 0
        cur_bar.append({"midi": item.get("midi"), "vel": item.get("vel", 85), "ticks": t_need})
        cur_ticks += t_need
        if cur_ticks == 16:
            bars.append(cur_bar); cur_bar = list(); cur_ticks = 0
    if cur_bar:
        if cur_ticks < 16: cur_bar.append({"midi": None, "vel": 80, "ticks": 16 - cur_ticks})
        bars.append(cur_bar)

    key_info = _detect_global_key(q_items)
    measures = list()
    for b_i, b_items in enumerate(bars, start=1):
        attrs = f'<attributes><divisions>4</divisions><key><fifths>0</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time><staves>2</staves><clef number="1"><sign>G</sign><line>2</line></clef><clef number="2"><sign>F</sign><line>4</line></clef></attributes><direction placement="above"><direction-type><metronome><beat-unit>quarter</beat-unit><per-minute>{int(bpm)}</per-minute></metronome></direction-type></direction>' if b_i == 1 else ""
        pitched = list(x for x in b_items if x.get("midi") is not None)
        _, r, is_min = _best_chord_for_bar(b_items, key_info=key_info, is_last_bar=(b_i == len(bars))) if pitched else ("C", 48, False)
        third = r + (3 if is_min else 4); fifth = r + 7; oct_n = r + 12; tenth = third + 12
        if pat_idx == 0: bass_beats = ((r,), (fifth,), (r,), (fifth,))
        elif pat_idx == 1: bass_beats = ((r, third, fifth), (), (r, third, fifth), ())
        elif pat_idx == 2: bass_beats = ((r,), (third, fifth), (third, fifth), (r,))
        elif pat_idx == 3: bass_beats = ((r,), (fifth,), (oct_n,), (fifth,))
        elif pat_idx == 4: bass_beats = ((r,), (fifth,), (third,), (fifth,))
        elif pat_idx == 5: bass_beats = ((r,), (fifth,), (oct_n,), (tenth,))
        elif pat_idx == 6: bass_beats = ((r,), (third, fifth), (fifth,), (third, fifth))
        else: bass_beats = ((r, oct_n), (), (r, oct_n), ())

        rh_xml = list()
        for it in b_items:
            if it.get("midi") is None:
                rh_xml.append(_rest_xml_rhythm(it.get("ticks", 4), 1, 1))
            else:
                mn = int(it.get("midi"))
                if harm_rh and with_bass:
                    ivs = (0, 3, 7) if is_min else (0, 4, 7)
                    tones = list()
                    for iv in ivs:
                        cand = mn - 12
                        while (cand % 12) != ((r + iv) % 12): cand += 1
                        if cand < mn - 2: tones.append(cand)
                    tones.append(mn)
                    chord_rh = sorted(set(tones))[-3:]
                    for k_i, rn in enumerate(chord_rh): rh_xml.append(_note_xml_rhythm(rn, it.get("ticks", 4), it.get("vel", 85), 1, 1, chord=(k_i > 0)))
                else:
                    rh_xml.append(_note_xml_rhythm(mn, it.get("ticks", 4), it.get("vel", 85), 1, 1, chord=False))

        lh_xml = list()
        for beat in range(4):
            b_grp = bass_beats.__getitem__(beat)
            if with_bass and b_grp:
                for k_i, bn in enumerate(b_grp): lh_xml.append(_note_xml_rhythm(bn, 4, 78, 2, 2, chord=(k_i > 0)))
            else: lh_xml.append(_rest_xml_rhythm(4, 2, 2))
        measures.append(f'<measure number="{b_i}">{attrs}{"".join(rh_xml)}<backup><duration>16</duration></backup>{"".join(lh_xml)}</measure>')

    xml = f'<?xml version="1.0" encoding="UTF-8"?><score-partwise version="3.1"><work><work-title>Arranger Score</work-title></work><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list><part id="P1">{"".join(measures)}</part></score-partwise>'
    with open(mxl_path, "w", encoding="utf-8") as f: f.write(xml)
    return mxl_path

class LiveMelodyArrangerBar(QFrame):
    def __init__(self, win):
        super().__init__(win)
        self.win = win; self.active = False; self.mel_events = list()
        self.setObjectName("LiveArrangerBar")
        self.setStyleSheet("QFrame#LiveArrangerBar { background:#EFF6FF; border:1.5px solid #93C5FD; border-radius:9px; color:#0F172A; font-family:'Segoe UI',Arial; font-size:13px; } QFrame#LiveArrangerBar QLabel { color:#0F172A; background:transparent; font-weight:600; } QFrame#LiveArrangerBar QComboBox { background:#FFFFFF; color:#0F172A; border:1.5px solid #94A3B8; border-radius:6px; padding:3px 8px; font-weight:600; } QFrame#LiveArrangerBar QPushButton { background:#FFFFFF; color:#0369A1; border:1.5px solid #93C5FD; border-radius:7px; padding:4px 12px; font-weight:700; } QFrame#LiveArrangerBar QPushButton:hover { background:#DBEAFE; }")
        lay = QHBoxLayout(self); lay.setContentsMargins(10, 5, 10, 5); lay.setSpacing(8)
        self.lbl_st = QLabel(_at("prompt_start")); lay.addWidget(self.lbl_st)
        self.pat_cb = QComboBox(); self.pat_cb.addItems(_at("pats")); lay.addWidget(self.pat_cb)
        self.rh_cb = QComboBox(); self.rh_cb.addItems(_at("rhs")); lay.addWidget(self.rh_cb)
        self.b_gen = QPushButton(_at("btn_gen"))
        self.b_gen.setStyleSheet("background:#0284C7;color:#FFFFFF;border:none;border-radius:7px;padding:5px 14px;font-weight:700;")
        self.b_gen.clicked.connect(self.apply_bass_and_chords); lay.addWidget(self.b_gen)
        self.b_clr = QPushButton(_at("btn_clr")); self.b_clr.clicked.connect(self.reset_score); lay.addWidget(self.b_clr)
        b_x = QPushButton("✕"); b_x.setFixedSize(26, 26)
        b_x.setStyleSheet("background:#FEE2E2;color:#DC2626;border:1px solid #FCA5A5;border-radius:6px;padding:0;font-weight:800;")
        b_x.clicked.connect(self.close_bar); lay.addWidget(b_x)

    def retranslate(self):
        p_i, r_i = self.pat_cb.currentIndex(), self.rh_cb.currentIndex()
        self.pat_cb.clear(); self.pat_cb.addItems(_at("pats"))
        self.rh_cb.clear(); self.rh_cb.addItems(_at("rhs"))
        if p_i >= 0: self.pat_cb.setCurrentIndex(p_i)
        if r_i >= 0: self.rh_cb.setCurrentIndex(r_i)
        self.b_gen.setText(_at("btn_gen"))
        self.b_clr.setText(_at("btn_clr"))
        self.lbl_st.setText(_at("prompt_start"))

    def _inspect_loaded_score(self):
        evs = list(getattr(self.win, "events", None) or ())
        if not evs:
            sv = getattr(self.win, "staff_view", None)
            evs = list(getattr(sv, "events", None) or ()) if sv is not None else []
        if not evs:
            return "empty", []
        rh_list, lh_list = [], []
        for e in evs:
            h_raw = str(getattr(e, "hand", "") or "").strip().upper()
            raw_ns = getattr(e, "notes", None) or ([getattr(e, "midi")] if getattr(e, "midi", None) is not None else ())
            if not raw_ns:
                continue
            top_m = max(int(x) for x in raw_ns)
            st_t = float(getattr(e, "time_seconds", getattr(e, "start", getattr(e, "time", 0.0))) or 0.0)
            du_t = max(0.08, float(getattr(e, "duration", 0.45) or 0.45))
            vel_v = int(getattr(e, "velocity", 85) or 85)
            is_left = h_raw.startswith("L") or h_raw == "2" or (not h_raw.startswith("R") and h_raw != "1" and top_m < 55)
            if is_left:
                lh_list.append(top_m)
            else:
                rh_list.append({"midi": top_m, "t": st_t, "vel": vel_v, "dur": du_t})
        if rh_list and not lh_list:
            rh_list.sort(key=lambda x: x["t"])
            return "solo_only", rh_list
        if lh_list:
            return "has_bass", []
        return "empty", []
        rh_list, lh_list = [], []
        for e in evs:
            h_raw = str(getattr(e, "hand", "") or "").strip().upper()
            raw_ns = getattr(e, "notes", None) or ([getattr(e, "midi")] if getattr(e, "midi", None) is not None else ())
            if not raw_ns:
                continue
            top_m = max(int(x) for x in raw_ns)
            st_t = float(getattr(e, "time_seconds", getattr(e, "start", getattr(e, "time", 0.0))) or 0.0)
            du_t = max(0.05, float(getattr(e, "duration", 0.45) or 0.45))
            vel_v = int(getattr(e, "velocity", 85) or 85)
            is_left = h_raw.startswith("L") or h_raw == "2" or (not h_raw.startswith("R") and h_raw != "1" and top_m < 55)
            if is_left:
                lh_list.append(top_m)
            else:
                rh_list.append({"midi": top_m, "t": st_t, "vel": vel_v, "dur": du_t, "from_score": True})
        if rh_list and not lh_list:
            rh_list.sort(key=lambda x: x["t"])
            # Определяем реальную длительность четвертной ноты самой распознанной партитуры
            durs = sorted(x["dur"] for x in rh_list if x["dur"] >= 0.12)
            if durs:
                med_dur = durs.__getitem__(len(durs) // 2)
                # Привязываем к стандартному темпу (60..160 BPM)
                est_bpm = int(round(60.0 / med_dur))
                if est_bpm < 55: est_bpm = int(round(120.0 / med_dur))
                if est_bpm > 175: est_bpm = int(round(30.0 / med_dur))
                est_bpm = max(55, min(165, est_bpm))
                for x in rh_list:
                    x["score_bpm"] = est_bpm
            return "solo_only", rh_list
        if lh_list:
            return "has_bass", []
        return "empty", []
        rh_list, lh_list = [], []
        for e in evs:
            h_raw = str(getattr(e, "hand", "") or "").strip().upper()
            raw_ns = getattr(e, "notes", None) or ([getattr(e, "midi")] if getattr(e, "midi", None) is not None else ())
            if not raw_ns:
                continue
            top_m = max(int(x) for x in raw_ns)
            st_t = float(getattr(e, "time_seconds", getattr(e, "start", getattr(e, "time", 0.0))) or 0.0)
            du_t = max(0.08, float(getattr(e, "duration", 0.45) or 0.45))
            vel_v = int(getattr(e, "velocity", 85) or 85)
            is_left = h_raw.startswith("L") or h_raw == "2" or (not h_raw.startswith("R") and h_raw != "1" and top_m < 55)
            if is_left:
                lh_list.append(top_m)
            else:
                rh_list.append({"midi": top_m, "t": st_t, "vel": vel_v, "dur": du_t})
        if rh_list and not lh_list:
            rh_list.sort(key=lambda x: x["t"])
            return "solo_only", rh_list
        if lh_list:
            return "has_bass", []
        return "empty", []

    def start_session(self):
        self.retranslate()
        for attr in ("_academy_panel", "_v3_school_dlg", "_v3_games_panel"):
            p = getattr(self.win, attr, None)
            if p is not None and p.isVisible():
                try:
                    if hasattr(p, "deactivate"): p.deactivate()
                    elif hasattr(p, "_close_panel"): p._close_panel()
                    else: p.hide()
                except Exception: pass
        st, imported = self._inspect_loaded_score()
        if st == "solo_only":
            self.mel_events = imported
            self.active = False
            self.lbl_st.setText(_at("prompt_loaded").format(n=len(imported)))
        elif st == "has_bass":
            self.mel_events = list()
            self.active = False
            self.lbl_st.setText(_at("prompt_has_bass"))
        else:
            self.mel_events = list()
            self.active = True
        self.show()

    def on_key_pressed(self, midi_p: int, vel: int = 85):
        if not self.active: return
        self.mel_events.append({"midi": int(midi_p), "t": time.monotonic(), "vel": int(vel), "dur": 0.45})
        self.lbl_st.setText(_at("prompt_note").format(n=len(self.mel_events), v=vel))
        mxl = _build_arranger_musicxml(self.mel_events, _get_bpm(self.win), self.pat_cb.currentIndex(), with_bass=False, harm_rh=False)
        if hasattr(self.win, "_open_path") and callable(self.win._open_path):
            try:
                self.win._v3_has_overdubs = False
                self.win._v3_master_records = None
                self.win._v3_last_loaded_sig = None
                self.win._v3_explicit_clear = False
            except Exception:
                pass
            self.win._open_path(mxl)
            try:
                self.win._v3_has_overdubs = False
                self.win._v3_master_records = None
                self.win._v3_last_loaded_sig = None
            except Exception:
                pass

    def on_key_released(self, midi_p: int):
        if not self.active or not self.mel_events: return
        now_t = time.monotonic()
        for ev in reversed(self.mel_events):
            if ev.get("midi") == int(midi_p):
                ev["dur"] = max(0.08, now_t - ev.get("t", now_t)); break

    def apply_bass_and_chords(self):
        if not self.mel_events and getattr(self, "_base_solo_events", None):
            self.mel_events = [dict(x) for x in self._base_solo_events]
        if not self.mel_events:
            st, imported = self._inspect_loaded_score()
            if st == "solo_only":
                self.mel_events = imported
            elif st == "has_bass":
                # Extract upper-staff solo notes so user can freely switch bass styles
                evs = getattr(self.win, "events", None) or []
                rh_only = []
                for e in evs:
                    h_raw = str(getattr(e, "hand", "") or "").strip().upper()
                    raw_ns = getattr(e, "notes", None) or ([getattr(e, "midi")] if getattr(e, "midi", None) is not None else ())
                    if not raw_ns: continue
                    top_m = max(int(x) for x in raw_ns)
                    is_left = h_raw.startswith("L") or h_raw == "2" or (not h_raw.startswith("R") and h_raw != "1" and top_m < 55)
                    if not is_left:
                        st_t = float(getattr(e, "time_seconds", getattr(e, "start", getattr(e, "time", 0.0))) or 0.0)
                        du_t = max(0.08, float(getattr(e, "duration", 0.45) or 0.45))
                        vel_v = int(getattr(e, "velocity", 85) or 85)
                        rh_only.append({"midi": top_m, "t": st_t, "vel": vel_v, "dur": du_t, "from_score": True})
                if rh_only:
                    rh_only.sort(key=lambda x: x["t"])
                    self.mel_events = rh_only
                else:
                    self.lbl_st.setText(_at("prompt_has_bass"))
                    return
        if not self.mel_events:
            self.lbl_st.setText(_at("prompt_warn")); return
        self._base_solo_events = [dict(x) for x in self.mel_events]
        self.active = False
        try:
            w = self.win
            w._v3_has_overdubs = False
            w._v3_master_records = []
            w._v3_last_loaded_sig = None
            w._v3_hits = []
            w._v4_last_ev_id = None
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
                if hasattr(sr_w, "open_notes"):
                    sr_w.open_notes.clear()
                if hasattr(sr_w, "records"):
                    sr_w.records.clear()
                if hasattr(sr_w, "base_records"):
                    sr_w.base_records.clear()
        except Exception:
            pass
        mxl = _build_arranger_musicxml(self.mel_events, _get_bpm(self.win), self.pat_cb.currentIndex(), with_bass=True, harm_rh=(self.rh_cb.currentIndex() == 1))
        self.lbl_st.setText(_at("prompt_done").format(n=len(self.mel_events)))
        if hasattr(self.win, "_open_path") and callable(self.win._open_path):
            try:
                self.win._v3_has_overdubs = False
                self.win._v3_master_records = None
                self.win._v3_last_loaded_sig = None
                self.win._v3_explicit_clear = False
            except Exception:
                pass
            self.win._open_path(mxl)
            try:
                self.win._v3_has_overdubs = False
                self.win._v3_master_records = None
                self.win._v3_last_loaded_sig = None
            except Exception:
                pass

    def reset_score(self):
        self.mel_events = list(); self.active = True
        self.lbl_st.setText(_at("prompt_reset"))

    def close_bar(self):
        self.active = False; self.hide()

def attach_melody_arranger(win):
    bar = getattr(win, "_v3_arranger_bar", None)
    if bar is None:
        bar = LiveMelodyArrangerBar(win); win._v3_arranger_bar = bar
        cw = win.centralWidget() if hasattr(win, "centralWidget") else None
        lay = cw.layout() if cw is not None else None
        if lay is not None: lay.insertWidget(0, bar)
        bar.hide()
    ae = getattr(win, "audio", None)
    if ae is not None and hasattr(ae, "note_on") and not getattr(ae, "_v3_arr_nh", False):
        ae._v3_arr_nh = True; _orig_on = ae.note_on
        def _arr_on(p, v=85, *a, **kw):
            r = _orig_on(p, v, *a, **kw)
            b = getattr(win, "_v3_arranger_bar", None)
            if b is not None and b.isVisible() and b.active:
                QTimer.singleShot(5, lambda m=int(p), vl=int(v): b.on_key_pressed(m, vl))
            return r
        ae.note_on = _arr_on
        if hasattr(ae, "note_off"):
            _orig_off = ae.note_off
            def _arr_off(p, *a, **kw):
                r = _orig_off(p, *a, **kw)
                b = getattr(win, "_v3_arranger_bar", None)
                if b is not None and b.isVisible() and b.active: b.on_key_released(int(p))
                return r
            ae.note_off = _arr_off
    win._v3_open_arranger = bar.start_session
