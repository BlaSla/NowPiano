import random
from academy_i18n import get_cur_lang

SOLF_STRINGS = {
    "ru": {
        "mode_spec": "🎹 Специальность",
        "mode_solf": "🎵 Сольфеджио",
        "ex_dictation": "1. Музыкальный диктант (повтори на слух)",
        "ex_intervals": "2. Интервалы (определи на слух и сыграй)",
        "ex_chords": "3. Аккорды и септаккорды (на слух)",
        "ex_degrees": "4. Ступени лада и разрешения",
        "btn_new": "🎲 Новое задание",
        "hint_dict": "<b>Как выполнить диктант:</b><br>1. Нажмите <b>«🔊 Послушать пример»</b> и запомните мелодию.<br>2. Нажмите подсвеченную 1-ю опорную ноту на клавиатуре.<br>3. Подберите на слух остальные ноты (знаки <b>?</b> на стане).",
        "hint_int": "<b>Как выполнить задание на интервал:</b><br>1. Прослушайте два звука (кнопка <b>«🔊 Послушать пример»</b>).<br>2. Нажмите подсвеченный нижний звук.<br>3. Найдите на слух и нажмите второй звук интервала.",
        "hint_ch": "<b>Как выполнить задание на аккорд:</b><br>1. Прослушайте аккорд (кнопка <b>«🔊 Послушать пример»</b>).<br>2. Определите его окраску (мажор, минор, септаккорд).<br>3. Нажмите все звуки аккорда от подсвеченного баса.",
        "hint_deg": "<b>Как выполнить разрешение ступени:</b><br>1. Прослушайте неустойчивый звук (кнопка <b>«🔊 Послушать пример»</b>).<br>2. Нажмите подсвеченную неустойчивую ступень.<br>3. Сыграйте её разрешение в ближайший устойчивый звук.",
        "ok_5": "🏆 Оценка: 5 (Отлично!) — Безупречный музыкальный слух! (Ошибок: 0)", "ok_4": "👍 Оценка: 4 (Хорошо!) — Ошибок: {err}. Нажмите «🔄 Заново» для закрепления!", "ok_3": "📝 Оценка: 3 (Нужна тренировка) — Ошибок: {err}. Послушайте ещё раз и повторите!",
        "step_ear": "Шаг {cur} из {tot}: найдите на слух и нажмите звук",
        "step_chord": "Нажмите весь аккорд от подсвеченного баса",
        "step_root": "Шаг 1: нажмите подсвеченный опорный звук ({notes})",
        "grade_lbl": "{g} класс",
        "notes_cnt": "{n} нот"
    },
    "en": {
        "mode_spec": "🎹 Piano Repertoire",
        "mode_solf": "🎵 Solfeggio & Ear Training",
        "ex_dictation": "1. Melodic Dictation (Play by Ear)",
        "ex_intervals": "2. Intervals (Ear Recognition & Play)",
        "ex_chords": "3. Chords & Seventh Chords (by Ear)",
        "ex_degrees": "4. Scale Degrees & Resolutions",
        "btn_new": "🎲 New Exercise",
        "hint_dict": "<b>How to complete Dictation:</b><br>1. Click <b>'🔊 Listen Demo'</b> and memorize the melody.<br>2. Play the highlighted 1st anchor note.<br>3. Find and play the remaining notes by ear (<b>?</b> marks).",
        "hint_int": "<b>How to complete Interval training:</b><br>1. Listen to the two notes (click <b>'🔊 Listen Demo'</b>).<br>2. Play the highlighted bottom note.<br>3. Find by ear and play the second note.",
        "hint_ch": "<b>How to complete Chord training:</b><br>1. Listen to the chord (click <b>'🔊 Listen Demo'</b>).<br>2. Identify its quality (Major, Minor, 7th).<br>3. Play all notes of the chord from the highlighted bass.",
        "hint_deg": "<b>How to complete Scale Degree resolution:</b><br>1. Listen to the unstable degree (<b>'🔊 Listen Demo'</b>).<br>2. Play the highlighted unstable note.<br>3. Play its resolution to the stable tonic/third/fifth.",
        "ok_5": "🏆 Grade: 5 (Excellent!) — Flawless musical ear! (Errors: 0)", "ok_4": "👍 Grade: 4 (Good!) — Errors: {err}. Click '🔄 Restart' to master it!", "ok_3": "📝 Grade: 3 (Needs practice) — Errors: {err}. Listen again and retry!",
        "step_ear": "Step {cur} of {tot}: find and play the note by ear",
        "step_chord": "Play the full chord from the highlighted bass",
        "step_root": "Step 1: press the highlighted anchor note ({notes})",
        "grade_lbl": "Grade {g}",
        "notes_cnt": "{n} notes"
    },
    "zh": {
        "mode_spec": "🎹 钢琴演奏课程",
        "mode_solf": "🎵 视唱练耳 (1-10级)",
        "ex_dictation": "1. 旋律听写（凭听觉模唱弹奏）",
        "ex_intervals": "2. 音程听辨与弹奏",
        "ex_chords": "3. 和弦与七和弦听辨",
        "ex_degrees": "4. 调式音级与解决",
        "btn_new": "🎲 下一题",
        "hint_dict": "<b>旋律听写步骤：</b><br>1. 点击<b>«🔊 试听示范»</b>仔细聆听并记住旋律。<br>2. 弹奏键盘上高亮的第1个基准音。<br>3. 凭听觉依次弹出其余隐藏音符（五线谱上的 <b>?</b>）。",
        "hint_int": "<b>音程练习步骤：</b><br>1. 点击<b>«🔊 试听示范»</b>聆听两个音。<br>2. 先弹奏高亮的下方根音。<br>3. 凭听觉找出并弹奏第二个音。",
        "hint_ch": "<b>和弦练习步骤：</b><br>1. 点击<b>«🔊 试听示范»</b>聆听和弦色彩。<br>2. 判断和弦性质（大三、小三或七和弦）。<br>3. 从高亮低音起同时按下所有和弦音。",
        "hint_deg": "<b>音级解决步骤：</b><br>1. 点击<b>«🔊 试听示范»</b>聆听不稳定音级。<br>2. 弹奏高亮的不稳定音。<br>3. 弹出它向稳定音级的正确解决。",
        "ok_5": "🏆 成绩：5分（优秀！）—— 完美的音乐听觉！（错误：0）", "ok_4": "👍 成绩：4分（良好！）—— 错误：{err}次。点击«🔄 重新开始»再练一次！", "ok_3": "📝 成绩：3分（需加强练习）—— 错误：{err}次。请再听一遍并重试！",
        "step_ear": "第 {cur} / {tot} 步：凭听觉找出并弹奏音符",
        "step_chord": "从高亮低音起完整弹奏和弦",
        "step_root": "第 1 步：请弹奏高亮的基准音 ({notes})",
        "grade_lbl": "{g} 级",
        "notes_cnt": "{n} 个音"
    }
}
def str_solf(key: str, **kw) -> str:
    lang = get_cur_lang()
    tpl = SOLF_STRINGS.get(lang, SOLF_STRINGS["ru"]).get(key, SOLF_STRINGS["ru"].get(key, key))
    return tpl.format(**kw) if kw else tpl

INTERVAL_SETS = {
    1: (({"ru": "Малая секунда (м2)", "en": "Minor 2nd (m2)", "zh": "小二度 (m2)"}, 1), ({"ru": "Большая секунда (б2)", "en": "Major 2nd (M2)", "zh": "大二度 (M2)"}, 2), ({"ru": "Малая терция (м3)", "en": "Minor 3rd (m3)", "zh": "小三度 (m3)"}, 3), ({"ru": "Большая терция (б3)", "en": "Major 3rd (M3)", "zh": "大三度 (M3)"}, 4), ({"ru": "Чистая кварта (ч4)", "en": "Perfect 4th (P4)", "zh": "纯四度 (P4)"}, 5), ({"ru": "Чистая квинта (ч5)", "en": "Perfect 5th (P5)", "zh": "纯五度 (P5)"}, 7), ({"ru": "Чистая октава (ч8)", "en": "Perfect Octave (P8)", "zh": "纯八度 (P8)"}, 12)),
    4: (({"ru": "Малая секста (м6)", "en": "Minor 6th (m6)", "zh": "小六度 (m6)"}, 8), ({"ru": "Большая секста (б6)", "en": "Major 6th (M6)", "zh": "大六度 (M6)"}, 9), ({"ru": "Малая септима (м7)", "en": "Minor 7th (m7)", "zh": "小七度 (m7)"}, 10), ({"ru": "Большая септима (б7)", "en": "Major 7th (M7)", "zh": "大七度 (M7)", "zh": "大七度 (M7)"}, 11), ({"ru": "Тритон (ув.4 / ум.5)", "en": "Tritone (A4 / d5)", "zh": "三全音 (增四/减五)"}, 6)),
    7: (({"ru": "Увеличенная секунда (ув.2)", "en": "Augmented 2nd (A2)", "zh": "增二度 (A2)"}, 3), ({"ru": "Уменьшённая септима (ум.7)", "en": "Diminished 7th (d7)", "zh": "减七度 (d7)"}, 9), ({"ru": "Малая нона (м9)", "en": "Minor 9th (m9)", "zh": "小九度 (m9)"}, 13), ({"ru": "Большая децима (б10)", "en": "Major 10th (M10)", "zh": "大十度 (M10)"}, 16))
}

CHORD_SETS = {
    1: (({"ru": "Мажорное трезвучие (Б53)", "en": "Major Triad (M53)", "zh": "大三和弦 (M53)"}, (0, 4, 7)), ({"ru": "Минорное трезвучие (М53)", "en": "Minor Triad (m53)", "zh": "小三和弦 (m53)"}, (0, 3, 7))),
    3: (({"ru": "Мажорный секстаккорд (Б6)", "en": "Major 1st Inversion (M6)", "zh": "大六和弦 (M6)"}, (0, 3, 8)), ({"ru": "Мажорный квартсекстаккорд (Б64)", "en": "Major 2nd Inversion (M64)", "zh": "大四六和弦 (M64)"}, (0, 5, 9)), ({"ru": "Минорный секстаккорд (М6)", "en": "Minor 1st Inversion (m6)", "zh": "小六和弦 (m6)"}, (0, 4, 9)), ({"ru": "Минорный квартсекстаккорд (М64)", "en": "Minor 2nd Inversion (m64)", "zh": "小四六和弦 (m64)"}, (0, 5, 8))),
    5: (({"ru": "Доминантсептаккорд (D7)", "en": "Dominant 7th (V7)", "zh": "属七和弦 (D7)"}, (0, 4, 7, 10)), ({"ru": "Увеличенное трезвучие (Ув.53)", "en": "Augmented Triad (Aug)", "zh": "增三和弦 (Aug)"}, (0, 4, 8)), ({"ru": "Уменьшённое трезвучие (Ум.53)", "en": "Diminished Triad (Dim)", "zh": "减三和弦 (Dim)"}, (0, 3, 6))),
    8: (({"ru": "Уменьшённый вводный септаккорд (ум.VII7)", "en": "Diminished 7th (vii°7)", "zh": "减七和弦 (vii°7)"}, (0, 3, 6, 9)), ({"ru": "Малый вводный септаккорд (м.VII7)", "en": "Half-Diminished 7th (ø7)", "zh": "半减七和弦 (ø7)"}, (0, 3, 6, 10)), ({"ru": "Большой мажорный септаккорд (БМ7)", "en": "Major 7th (Maj7)", "zh": "大大七和弦 (Maj7)"}, (0, 4, 7, 11)))
}

def generate_solfeggio_task(grade: int, ex_type: int) -> dict:
    lang = get_cur_lang()
    roots = (60, 48, 62, 50, 64, 52, 65, 53, 67, 55)
    root = roots[(grade - 1) % len(roots)]
    scale = (0, 2, 4, 5, 7, 9, 11, 12) if grade % 2 == 1 else (0, 2, 3, 5, 7, 8, 11, 12)
    g_str = str_solf("grade_lbl", g=grade)

    if ex_type == 0:
        length = min(10, 4 + (grade // 2))
        seq = list((root,))
        cur_deg = 0
        max_jump = 2 if grade <= 3 else (4 if grade <= 6 else 7)
        for _ in range(length - 1):
            choices = list((d for d in range(-max_jump, max_jump + 1) if d != 0))
            cur_deg = max(0, min(7, cur_deg + random.choice(choices)))
            seq.append(root + tuple(scale)[cur_deg])
        steps = list(({"notes": list((n,)), "right": list((n,)), "left": list(), "dur": 1.0, "hidden": (i > 0)} for i, n in enumerate(seq)))
        return {"title": f"{str_solf('ex_dictation')} ({g_str} — {str_solf('notes_cnt', n=length)})", "desc": str_solf("hint_dict"), "answer_label": "", "steps": steps}
    elif ex_type == 1:
        pool = list(INTERVAL_SETS.get(1)) + (list(INTERVAL_SETS.get(4)) if grade >= 4 else list()) + (list(INTERVAL_SETS.get(7)) if grade >= 7 else list())
        iv_dict, semitones = random.choice(pool)
        n1 = root + random.choice((0, 2, 4, 5, 7))
        steps = list(({"notes": list((n1,)), "right": list((n1,)), "left": list(), "dur": 1.0, "hidden": False}, {"notes": list((n1 + semitones,)), "right": list((n1 + semitones,)), "left": list(), "dur": 1.0, "hidden": True}))
        return {"title": f"{str_solf('ex_intervals')} ({g_str})", "desc": str_solf("hint_int"), "answer_label": iv_dict.get(lang, iv_dict.get("ru")), "steps": steps}
    elif ex_type == 2:
        pool = list(CHORD_SETS.get(1)) + (list(CHORD_SETS.get(3)) if grade >= 3 else list()) + (list(CHORD_SETS.get(5)) if grade >= 5 else list()) + (list(CHORD_SETS.get(8)) if grade >= 8 else list())
        ch_dict, ivs = random.choice(pool)
        bass = root + random.choice((0, 2, 5, 7)) - 12
        ch_notes = list((bass + iv for iv in ivs))
        steps = list(({"notes": ch_notes, "left": list((bass,)), "right": ch_notes[1:], "dur": 2.0, "hidden_upper": True},))
        return {"title": f"{str_solf('ex_chords')} ({g_str})", "desc": str_solf("hint_ch"), "answer_label": ch_dict.get(lang, ch_dict.get("ru")), "steps": steps}
    else:
        un_iv, st_iv, deg_lbl = random.choice(((11, 12, "VII → I"), (5, 4, "IV → III"), (9, 7, "VI → V"), (2, 0, "II → I")))
        steps = list(({"notes": list((root + un_iv,)), "right": list((root + un_iv,)), "left": list(), "dur": 1.0, "hidden": False}, {"notes": list((root + st_iv,)), "right": list((root + st_iv,)), "left": list(), "dur": 2.0, "hidden": True}))
        return {"title": f"{str_solf('ex_degrees')} ({g_str})", "desc": str_solf("hint_deg"), "answer_label": deg_lbl, "steps": steps}



