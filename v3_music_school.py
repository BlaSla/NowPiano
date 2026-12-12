import re
import json, random, threading, time
from PyQt6.QtCore import Qt, QSettings, QTimer
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QComboBox, QDialog, QFrame, QHBoxLayout, QLabel, QProgressBar,
    QPushButton, QTableWidget, QTableWidgetItem, QTabWidget,
    QVBoxLayout, QWidget, QHeaderView
)

try:
    from academy_i18n import get_cur_lang as _school_lang
except Exception:
    def _school_lang():
        return "ru"

SCHOOL_I18N = {
    "ru": {
        "menu_title": "🎓 Школа (4 предмета)",
        "m_theory": "📖 Теория музыки (1–10 классы)",
        "m_sight": "👁️ Чтение нот с листа (тренажёр)",
        "m_lit": "🎼 Музыкальная литература (слушание)",
        "m_exam": "✅ Зачёт (Контроль освоения)",
        "m_diary": "📊 Дневник 4 предметов",
        "win_title": "NowPiano 3.2 — Музыкальная школа (1–10 классы)",
        "lbl_grade": "Класс:",
        "grade_fmt": "{g} класс",
        "tab_theory": "📖 Теория музыки",
        "tab_lit": "🎼 Музыкальная литература",
        "tab_exam": "✅ Зачёт (Контроль)",
        "tab_diary": "📊 Дневник 4 предметов",
        "btn_listen": "🔊 Послушать",
        "btn_new": "🎲 Новое задание",
        "btn_lit_listen": "🔊 Прослушать тему",
        "btn_lit_next": "🎲 Следующая тема",
        "btn_exam_start": "🚀 Начать зачёт",
        "diary_cols": ["Класс", "🎹 Специальность", "🎵 Сольфеджио", "📖 Теория", "🎼 Муз. лит.", "✅ Зачёт"],
        "passed": "⭐ Освоено",
        "in_prog": "В процессе",
    },
    "en": {
        "menu_title": "🎓 Music School (4 Subjects)",
        "m_theory": "📖 Music Theory (Grades 1–10)",
        "m_sight": "👁️ Sight-Reading Trainer",
        "m_lit": "🎼 Music Literature (Listening)",
        "m_exam": "✅ Grade Assessment Exam",
        "m_diary": "📊 4-Subject Progress Diary",
        "win_title": "NowPiano 3.2 — Music School (Grades 1–10)",
        "lbl_grade": "Grade:",
        "grade_fmt": "Grade {g}",
        "tab_theory": "📖 Music Theory",
        "tab_lit": "🎼 Music Literature",
        "tab_exam": "✅ Assessment Exam",
        "tab_diary": "📊 4-Subject Diary",
        "btn_listen": "🔊 Listen",
        "btn_new": "🎲 New Exercise",
        "btn_lit_listen": "🔊 Listen to Theme",
        "btn_lit_next": "🎲 Next Piece",
        "btn_exam_start": "🚀 Start Exam",
        "diary_cols": ["Grade", "🎹 Piano", "🎵 Solfeggio", "📖 Theory", "🎼 Literature", "✅ Exam"],
        "passed": "⭐ Mastered",
        "in_prog": "In Progress",
    },
    "zh": {
        "menu_title": "🎓 音乐学校 (四大课程)",
        "m_theory": "📖 乐理基础 (1–10级)",
        "m_sight": "👁️ 视奏读谱训练",
        "m_lit": "🎼 音乐欣赏与作品 (听辨)",
        "m_exam": "✅ 考级综合测评",
        "m_diary": "📊 四大课程学习档案",
        "win_title": "NowPiano 3.2 — 音乐学校系统课程 (1–10级)",
        "lbl_grade": "级别:",
        "grade_fmt": "{g} 级",
        "tab_theory": "📖 乐理基础",
        "tab_lit": "🎼 音乐欣赏",
        "tab_exam": "✅ 综合测评",
        "tab_diary": "📊 学习档案",
        "btn_listen": "🔊 试听音频",
        "btn_new": "🎲 下一题",
        "btn_lit_listen": "🔊 播放主题",
        "btn_lit_next": "🎲 下一首作品",
        "btn_exam_start": "🚀 开始测评",
        "diary_cols": ["级别", "🎹 钢琴演奏", "🎵 视唱练耳", "📖 乐理", "🎼 音乐欣赏", "✅ 测评状态"],
        "passed": "⭐ 已掌握",
        "in_prog": "学习中",
    },
}

def _st(key, **kw):
    lang = _school_lang()
    d = SCHOOL_I18N.get(lang, SCHOOL_I18N["ru"])
    val = d.get(key, SCHOOL_I18N["ru"].get(key, key))
    return val.format(**kw) if (kw and isinstance(val, str)) else val

_MAP_EN = {
    "🔊 Послушать": "🔊 Listen", "🎲 Новое задание": "🎲 New Exercise",
    "🔊 Прослушать тему": "🔊 Listen to Theme", "🎲 Следующая тема": "🎲 Next Piece",
    "🚀 Начать зачёт": "🚀 Start Exam",
    "Выберите ответ или нажмите ноту на клавиатуре.": "Select an answer or press the note on the keyboard.",
    "Второй звук выше": "Second note is higher", "Второй звук ниже": "Second note is lower",
    "Натуральный мажор": "Natural Major", "Натуральный минор": "Natural Minor",
    "Гармонический минор (VII♯)": "Harmonic Minor (VII♯)", "Мелодический минор (VI♯, VII♯)": "Melodic Minor (VI♯, VII♯)",
    "Дорийский лад (минор с VI♯)": "Dorian Mode", "Фригийский лад (минор с II♭)": "Phrygian Mode",
    "Лидийский лад (мажор с IV♯)": "Lydian Mode", "Миксолидийский лад (мажор с VII♭)": "Mixolydian Mode",
    "Малая секунда (м2)": "Minor 2nd (m2)", "Большая секунда (б2)": "Major 2nd (M2)",
    "Малая терция (м3)": "Minor 3rd (m3)", "Большая терция (б3)": "Major 3rd (M3)",
    "Чистая кварта (ч4)": "Perfect 4th (P4)", "Чистая квинта (ч5)": "Perfect 5th (P5)",
    "Чистая октава (ч8)": "Perfect Octave (P8)", "Тритон (ув.4 / ум.5)": "Tritone (A4 / d5)",
    "Малая секста (м6)": "Minor 6th (m6)", "Большая секста (б6)": "Major 6th (M6)",
    "Малая септима (м7)": "Minor 7th (m7)", "Большая септима (б7)": "Major 7th (M7)",
    "Увеличенная секунда (ув.2)": "Augmented 2nd (A2)", "Уменьшённая септима (ум.7)": "Diminished 7th (d7)",
    "Малая нона (м9)": "Minor 9th (m9)", "Большая нона (б9)": "Major 9th (M9)", "Большая децима (б10)": "Major 10th (M10)",
    "Мажорное трезвучие (Б53)": "Major Triad (M53)", "Минорное трезвучие (М53)": "Minor Triad (m53)",
    "Мажорный секстаккорд (Б6)": "Major 1st Inv (M6)", "Мажорный квартсекстаккорд (Б64)": "Major 2nd Inv (M64)",
    "Минорный секстаккорд (М6)": "Minor 1st Inv (m6)", "Минорный квартсекстаккорд (М64)": "Minor 2nd Inv (m64)",
    "Доминантсептаккорд (D7)": "Dominant 7th (V7)", "Уменьшённое трезвучие (Ум.53)": "Diminished Triad",
    "Увеличенное трезвучие (Ув.53)": "Augmented Triad", "Доминантовый квинтсекстаккорд (D65)": "Dominant 6/5",
    "Уменьшённый вводный септаккорд (ум.VII7)": "Diminished 7th (vii°7)", "Малый вводный септаккорд (м.VII7)": "Half-Diminished 7th",
    "Большой мажорный септаккорд (БМ7)": "Major 7th (Maj7)", "Доминантовый секундаккорд (D2)": "Dominant 4/2",
    "По программе": "In Curriculum", "Активно": "Active",
    "Марш": "March", "Пьеса-плач": "Lament", "Колыбельная": "Lullaby",
    "Вальс": "Waltz", "Полька": "Polka", "Менуэт": "Minuet",
    "Рондо-пьеса": "Rondo", "Симф. скерцо-марш": "Symphonic Scherzo-March",
    "Хабанера": "Habanera", "Прелюдия-колокол": "Bell Prelude",
    "Симф. танец": "Symphonic Dance", "Лирический вальс": "Lyric Waltz",
    "Мажор": "Major", "Минор": "Minor",
}
_MAP_ZH = {
    "🔊 Послушать": "🔊 试听音频", "🎲 Новое задание": "🎲 下一题",
    "🔊 Прослушать тему": "🔊 播放主题", "🎲 Следующая тема": "🎲 下一首作品",
    "🚀 Начать зачёт": "🚀 开始测评",
    "Выберите ответ или нажмите ноту на клавиатуре.": "请选择答案，或在钢琴键盘上按下对应音符。",
    "Второй звук выше": "第二个音更高", "Второй звук ниже": "第二个音更低",
    "Натуральный мажор": "自然大调", "Натуральный минор": "自然小调",
    "Гармонический минор (VII♯)": "和声小调 (升VII级)", "Мелодический минор (VI♯, VII♯)": "旋律小调 (升VI、VII级)",
    "Дорийский лад (минор с VI♯)": "多利亚调式", "Фригийский лад (минор с II♭)": "弗里吉亚调式",
    "Лидийский лад (мажор с IV♯)": "利底亚调式", "Миксолидийский лад (мажор с VII♭)": "混合利底亚调式",
    "Малая секунда (м2)": "小二度 (m2)", "Большая секунда (б2)": "大二度 (M2)",
    "Малая терция (м3)": "小三度 (m3)", "Большая терция (б3)": "大三度 (M3)",
    "Чистая кварта (ч4)": "纯四度 (P4)", "Чистая квинта (ч5)": "纯五度 (P5)",
    "Чистая октава (ч8)": "纯八度 (P8)", "Тритон (ув.4 / ум.5)": "三全音 (增四/减五)",
    "Малая секста (м6)": "小六度 (m6)", "Большая секста (б6)": "大六度 (M6)",
    "Малая септима (м7)": "小七度 (m7)", "Большая септима (б7)": "大七度 (M7)",
    "Увеличенная секунда (ув.2)": "增二度 (A2)", "Уменьшённая септима (ум.7)": "减七度 (d7)",
    "Малая нона (м9)": "小九度 (m9)", "Большая нона (б9)": "大九度 (M9)", "Большая децима (б10)": "大十度 (M10)",
    "Мажорное трезвучие (Б53)": "大三和弦 (M53)", "Минорное трезвучие (М53)": "小三和弦 (m53)",
    "Мажорный секстаккорд (Б6)": "大六和弦 (M6)", "Мажорный квартсекстаккорд (Б64)": "大四六和弦 (M64)",
    "Минорный секстаккорд (М6)": "小六和弦 (m6)", "Минорный квартсекстаккорд (М64)": "小四六和弦 (m64)",
    "Доминантсептаккорд (D7)": "属七和弦 (D7)", "Уменьшённое трезвучие (Ум.53)": "减三和弦",
    "Увеличенное трезвучие (Ув.53)": "增三和弦", "Доминантовый квинтсекстаккорд (D65)": "属五六和弦",
    "Уменьшённый вводный септаккорд (ум.VII7)": "减七和弦 (vii°7)", "Малый вводный септаккорд (м.VII7)": "半减七和弦",
    "Большой мажорный септаккорд (БМ7)": "大大七和弦 (Maj7)", "Доминантовый секундаккорд (D2)": "属二和弦",
    "По программе": "按教学大纲", "Активно": "进行中",
    "Марш": "进行曲", "Пьеса-плач": "哀歌小品", "Колыбельная": "摇篮曲",
    "Вальс": "圆舞曲", "Полька": "波尔卡", "Менуэт": "小步舞曲",
    "Рондо-пьеса": "回旋曲", "Симф. скерцо-марш": "交响谐谑进行曲",
    "Хабанера": "哈巴涅拉", "Прелюдия-колокол": "钟声前奏曲",
    "Симф. танец": "交响舞曲", "Лирический вальс": "抒情圆舞曲",
    "Мажор": "大调", "Минор": "小调",
}

def _tr_inner(s):
    if not isinstance(s, str): return s
    l = str(_school_lang() or "ru").lower()[:2]
    if l == "ru": return s
    mp = _MAP_ZH if l == "zh" else _MAP_EN
    if s in mp: return mp[s]
    out = s
    for k, v in mp.items():
        if k in out: out = out.replace(k, v)
    if l == "zh":
        out = re.sub(r"\[(\d+)\s*класс\]", r"[\1级]", out)
        out = re.sub(r"(\d+)\s*кл\.\s*Модуль\s*(\d+):", r"\1级 第\2单元:", out)
        for a, b in [
            ("Выпускной модуль", "毕业单元"), ("Определите направление движения мелодии:", "请听辨旋律进行的方向："),
            ("Прочитайте ноту с листа и нажмите её на клавиатуре:", "请识读五线谱上的音符，并在键盘上按下该音："),
            ("Нажмите на клавиатуре ноту:", "请在键盘上按下音符："), ("Определите лад прозвучавшего звукоряда:", "请听辨音阶的调式："),
            ("Посчитайте пульсацию долей. Какой это размер?", "请感受节拍律动，这是几拍子？"),
            ("Определите интервал на слух:", "请听辨音程："), ("Определите аккорд на слух:", "请听辨和弦："),
            ("Определите жанр, лад и размер прозвучавшей темы:", "请听辨乐曲主题的体裁、调式和拍号："),
            ("Высота и регистр звука", "音高与音区"), ("Различение высоких и низких звуков, направление мелодии.", "分辨高低音及旋律上下行方向。"),
            ("Белые клавиши 1-й октавы", "小字一组白键识谱"), ("Поиск нот До–Си первой октавы на клавиатуре.", "在键盘上找到小字一组 Do–Si 各音。"),
            ("Простые размеры (2/4, 3/4, 4/4)", "基本拍号 (2/4, 3/4, 4/4)"), ("Счёт сильных и слабых долей в простых тактах.", "掌握基本拍号的强弱规律。"),
            ("Мажор и минор", "大调与小调"), ("Сравнение светлого мажорного и мягкого минорного звучания.", "对比明亮的大调与柔和的小调色彩。"),
            ("✅ Верно:", "✅ 回答正确："), ("❌ Правильно:", "❌ 正确答案："), ("✅ Верно!", "✅ 回答正确！"), ("❌ Это:", "❌ 正确作品："),
            ("Вопрос ", "第 "), ("/5:", "/5 题："), ("ЗАЧЁТ ЗА ", "恭喜通过 "), (" КЛАСС СДАН", " 级综合测评"),
            ("Отметка «⭐ Освоено» сохранена в дневнике.", "「⭐ 已掌握」记录已保存至学习档案。"),
            ("Результат:", "测评得分："), ("(нужно минимум 4).", "（需至少答对 4 题）。"), (" зад.", " 题"), (" тем", " 首"), (" ур.", " 课")
        ]: out = out.replace(a, b)
    else:
        out = re.sub(r"\[(\d+)\s*класс\]", r"[Grade \1]", out)
        out = re.sub(r"(\d+)\s*кл\.\s*Модуль\s*(\d+):", r"Grade \1 Module \2:", out)
        for a, b in [
            ("Выпускной модуль", "Graduation Module"), ("Определите направление движения мелодии:", "Listen and identify melodic direction:"),
            ("Прочитайте ноту с листа и нажмите её на клавиатуре:", "Sight-read the note and press it on the keyboard:"),
            ("Нажмите на клавиатуре ноту:", "Press the note on the keyboard:"), ("Определите лад прозвучавшего звукоряда:", "Identify the scale/mode:"),
            ("Посчитайте пульсацию долей. Какой это размер?", "What is the time signature?"),
            ("Определите интервал на слух:", "Identify the interval by ear:"), ("Определите аккорд на слух:", "Identify the chord by ear:"),
            ("Определите жанр, лад и размер прозвучавшей темы:", "Identify genre, mode, and meter:"),
            ("Высота и регистр звука", "Pitch & Register"), ("Различение высоких и низких звуков, направление мелодии.", "Distinguish high/low pitches and melodic direction."),
            ("Белые клавиши 1-й октавы", "White Keys (Octave 4)"), ("Поиск нот До–Си первой октавы на клавиатуре.", "Find C4–B4 notes on the keyboard."),
            ("Простые размеры (2/4, 3/4, 4/4)", "Simple Meters (2/4, 3/4, 4/4)"), ("Счёт сильных и слабых долей в простых тактах.", "Count strong and weak beats in simple meters."),
            ("Мажор и минор", "Major & Minor"), ("Сравнение светлого мажорного и мягкого минорного звучания.", "Compare bright major and soft minor modes."),
            ("✅ Верно:", "✅ Correct:"), ("❌ Правильно:", "❌ Correct answer:"), ("✅ Верно!", "✅ Correct!"), ("❌ Это:", "❌ Piece:"),
            ("Вопрос ", "Question "), ("ЗАЧЁТ ЗА ", "GRADE "), (" КЛАСС СДАН", " EXAM PASSED"),
            ("Отметка «⭐ Освоено» сохранена в дневнике.", "«⭐ Mastered» saved to diary."),
            ("Результат:", "Score:"), ("(нужно минимум 4).", "(min 4 required)."), (" зад.", " ex."), (" тем", " pcs"), (" ур.", " les.")
        ]: out = out.replace(a, b)
    return out

_OrigLabel, _OrigBtn, _OrigCombo, _OrigItem = QLabel, QPushButton, QComboBox, QTableWidgetItem
class QLabel(_OrigLabel):
    def __init__(self, t="", *a, **kw):
        super().__init__(_tr_inner(t), *a, **kw)
        tp = _auto_tip(t)
        if tp: self.setToolTip(tp)
    def setText(self, t): super().setText(_tr_inner(t))

_TERM_TIPS_RU = {
    "Б53": "Б53 — Большое (мажорное) трезвучие: большая терция (4 полутона) + малая терция (3 полутона).",
    "М53": "М53 — Малое (минорное) трезвучие: малая терция (3 полутона) + большая терция (4 полутона).",
    "Б6": "Б6 — Мажорный секстаккорд (1-е обращение мажорного трезвучия, снизу звучит терцовый тон).",
    "Б64": "Б64 — Мажорный квартсекстаккорд (2-е обращение мажорного трезвучия, снизу звучит квинтовый тон).",
    "М6": "М6 — Минорный секстаккорд (1-е обращение минорного трезвучия).",
    "М64": "М64 — Минорный квартсекстаккорд (2-е обращение минорного трезвучия).",
    "D7": "D7 — Доминантсептаккорд (строится на V ступени, разрешается в тонику).",
    "D65": "D65 — Доминантовый квинтсекстаккорд (1-е обращение D7, строится на VII ступени).",
    "D2": "D2 — Доминантовый секундаккорд (3-е обращение D7, септима в басу).",
    "Ум.53": "Ум.53 — Уменьшённое трезвучие (две малые терции, 6 полутонов между крайними звуками).",
    "Ув.53": "Ув.53 — Увеличенное трезвучие (две большие терции, 8 полутонов между крайними звуками).",
    "ум.VII7": "ум.VII7 — Уменьшённый вводный септаккорд (три малые терции подряд).",
    "м.VII7": "м.VII7 — Малый вводный (полууменьшённый) септаккорд.",
    "БМ7": "БМ7 — Большой мажорный септаккорд (мажорное трезвучие + большая септима).",
    "м2": "м2 — Малая секунда (1 полутон, самый острый диссонанс).",
    "б2": "б2 — Большая секунда (2 полутона, целый тон).",
    "м3": "м3 — Малая терция (3 полутона, основа минорного лада).",
    "б3": "б3 — Большая терция (4 полутона, основа мажорного лада).",
    "ч4": "ч4 — Чистая кварта (5 полутонов, 2.5 тона).",
    "ч5": "ч5 — Чистая квинта (7 полутонов, 3.5 тона).",
    "ч8": "ч8 — Чистая октава (12 полутонов, удвоение частоты звука).",
}
def _auto_tip(raw_s: str) -> str:
    if not isinstance(raw_s, str): return ""
    for code, desc in _TERM_TIPS_RU.items():
        if f"({code})" in raw_s or f" {code}" in raw_s:
            return desc
    return ""

class QPushButton(_OrigBtn):
    def __init__(self, t="", *a, **kw):
        super().__init__(_tr_inner(t), *a, **kw)
        tp = _auto_tip(t)
        if tp: self.setToolTip(tp)
    def setText(self, t): super().setText(_tr_inner(t))
class QComboBox(_OrigCombo):
    def addItem(self, t, *a, **kw): super().addItem(_tr_inner(t), *a, **kw)
class QTableWidgetItem(_OrigItem):
    def __init__(self, t="", *a, **kw):
        super().__init__(_tr_inner(t), *a, **kw)
        tp = _auto_tip(t)
        if tp: self.setToolTip(tp)

NOTE_NAMES_RU = ["До", "До♯", "Ре", "Ре♯", "Ми", "Фа", "Фа♯", "Соль", "Соль♯", "Ля", "Ля♯", "Си"]

def _midi_ru(m: int) -> str:
    oct_names = {2: "большой окт.", 3: "малой окт.", 4: "1-й окт.", 5: "2-й окт.", 6: "3-й окт."}
    o = (int(m) // 12) - 1
    return f"{NOTE_NAMES_RU[int(m) % 12]} ({oct_names.get(o, f'окт.{o}')})"

THEORY_MODULES = {
    1: [
        ("1 кл. Модуль 1: Высота и регистр звука", "Различение высоких и низких звуков, направление мелодии.", "high_low"),
        ("1 кл. Модуль 2: Белые клавиши 1-й октавы", "Поиск нот До–Си первой октавы на клавиатуре.", "find_note"),
        ("1 кл. Модуль 3: Простые размеры (2/4, 3/4, 4/4)", "Счёт сильных и слабых долей в простых тактах.", "meter_quiz"),
        ("1 кл. Модуль 4: Мажор и минор", "Сравнение светлого мажорного и мягкого минорного звучания.", "mode_quiz"),
    ],
    2: [
        ("2 кл. Модуль 1: Ноты малой и 2-й октав", "Ориентация по клавиатуре в диапазоне малой — второй октав.", "find_note"),
        ("2 кл. Модуль 2: Базовые интервалы (м2 — ч8)", "Слуховой анализ простых консонансов и секунд.", "interval_quiz"),
        ("2 кл. Модуль 3: Мажорное и минорное трезвучия", "Различение Б53 и М53 на слух.", "chord_quiz"),
    ],
    3: [
        ("3 кл. Модуль 1: Диезы и бемоли на клавиатуре", "Поиск альтерированных ступеней (фа♯, до♯, си♭, ми♭).", "find_note"),
        ("3 кл. Модуль 2: Три вида минора", "Натуральный, гармонический (VII♯) и мелодический минор.", "mode_quiz"),
        ("3 кл. Модуль 3: Обращения трезвучий (6 и 64)", "Секстаккорд и квартсекстаккорд в мажоре и миноре.", "chord_quiz"),
    ],
    4: [
        ("4 кл. Модуль 1: Сложный размер 6/8", "Сравнение двухдольной (2/4), трёхдольной (3/4) и шестидольной (6/8) пульсации.", "meter_quiz"),
        ("4 кл. Модуль 2: Тритоны (ув.4 и ум.5)", "Определение тритона среди чистых интервалов.", "interval_quiz"),
        ("4 кл. Модуль 3: Главные трезвучия с обращениями", "Полный слуховой анализ трезвучий и их обращений.", "chord_quiz"),
    ],
    5: [
        ("5 кл. Модуль 1: Доминантсептаккорд (D7)", "Отличие D7 от трезвучий на слух.", "chord_quiz"),
        ("5 кл. Модуль 2: Характерные интервалы (ув.2, ум.7)", "Определение остротяготеющих интервалов гармонического вида.", "interval_quiz"),
        ("5 кл. Модуль 3: Переменные и несимметричные размеры", "Различение размеров 3/4, 4/4 и 5/4.", "meter_quiz"),
    ],
    6: [
        ("6 кл. Модуль 1: Обращения D7 (D65, D43, D2)", "Слуховое различение септаккорда и его обращений.", "chord_quiz"),
        ("6 кл. Модуль 2: Лады народной музыки", "Дорийский, фригийский, лидийский и миксолидийский лады.", "mode_quiz"),
        ("6 кл. Модуль 3: Все диатонические и характерные интервалы", "Комплексный интервальный диктант.", "interval_quiz"),
    ],
    7: [
        ("7 кл. Модуль 1: Вводные септаккорды (ум.VII7, м.VII7)", "Уменьшённый и малый вводные септаккорды.", "chord_quiz"),
        ("7 кл. Модуль 2: Сложные размеры (5/4 и 7/8)", "Асимметричная группировка долей в такте.", "meter_quiz"),
        ("7 кл. Модуль 3: Свободная ориентация по всему диапазону", "Быстрый поиск любых нот с альтерацией в 4 октавах.", "find_note"),
    ],
    8: [
        ("8 кл. Модуль 1: Септаккорды II и VII ступеней", "Малый минорный, полууменьшённый и уменьшённый септаккорды.", "chord_quiz"),
        ("8 кл. Модуль 2: Составные интервалы (ноны и децимы)", "Слуховой анализ интервалов шире октавы (м9, б9, б10).", "interval_quiz"),
        ("8 кл. Модуль 3: Модуляционные и ладовые краски", "Сравнение натуральных, гармонических и модальных ладов.", "mode_quiz"),
    ],
    9: [
        ("9 кл. Модуль 1: Джазовые и позднеромантические септаккорды", "Большой мажорный (Maj7), увеличенное трезвучие (Aug) и ум.VII7.", "chord_quiz"),
        ("9 кл. Модуль 2: Полиметрические и сложные размеры (5/4, 6/8, 7/8)", "Продвинутый метроритмический анализ.", "meter_quiz"),
        ("9 кл. Модуль 3: Широкие интервалы и тритоны", "Слуховой контроль всего диапазона интервалов.", "interval_quiz"),
    ],
    10: [
        ("10 кл. Выпускной модуль 1: Полная аккордика курса", "Сложные септаккорды (D7, ум.VII7, м.VII7, БМ7, Ув.53).", "chord_quiz"),
        ("10 кл. Выпускной модуль 2: Сложные и составные интервалы", "Тритоны, характерные и составные интервалы (м9, б9, б10).", "interval_quiz"),
        ("10 кл. Выпускной модуль 3: Модальные и хроматические лады", "Выпускной ладовый слуховой контроль.", "mode_quiz"),
        ("10 кл. Выпускной модуль 4: Сложные размеры (5/4, 7/8, 6/8)", "Выпускной метроритмический контроль.", "meter_quiz"),
    ],
}

LIT_PIECES = [
    {"min_g": 1, "max_g": 3, "title": "П. Чайковский — Марш деревянных солдатиков", "genre": "Марш", "mode": "Мажор", "meter": "2/4", "notes": [(60,0.35),(64,0.35),(67,0.35),(72,0.35),(67,0.35),(64,0.35),(60,0.7)]},
    {"min_g": 1, "max_g": 3, "title": "П. Чайковский — Болезнь куклы", "genre": "Пьеса-плач", "mode": "Минор", "meter": "3/4", "notes": [(67,0.45),(65,0.45),(63,0.45),(62,0.45),(60,0.9)]},
    {"min_g": 1, "max_g": 3, "title": "И. Брамс — Колыбельная", "genre": "Колыбельная", "mode": "Мажор", "meter": "3/4", "notes": [(64,0.35),(64,0.35),(67,0.7),(64,0.35),(64,0.35),(67,0.7)]},
    {"min_g": 2, "max_g": 4, "title": "П. Чайковский — Вальс (Детский альбом)", "genre": "Вальс", "mode": "Мажор", "meter": "3/4", "notes": [(63,0.35),(67,0.35),(70,0.35),(75,0.7),(70,0.35)]},
    {"min_g": 2, "max_g": 4, "title": "М. Глинка — Полька", "genre": "Полька", "mode": "Мажор", "meter": "2/4", "notes": [(67,0.22),(64,0.22),(67,0.22),(72,0.22),(71,0.45),(69,0.45)]},
    {"min_g": 3, "max_g": 6, "title": "И.С. Бах — Менуэт Соль мажор", "genre": "Менуэт", "mode": "Мажор", "meter": "3/4", "notes": [(74,0.45),(67,0.22),(69,0.22),(71,0.22),(72,0.22),(74,0.45),(67,0.45)]},
    {"min_g": 4, "max_g": 7, "title": "Л. Бетховен — К Элизе", "genre": "Рондо-пьеса", "mode": "Минор", "meter": "3/8", "notes": [(76,0.22),(75,0.22),(76,0.22),(75,0.22),(76,0.22),(71,0.22),(74,0.22),(72,0.22),(69,0.55)]},
    {"min_g": 5, "max_g": 8, "title": "Э. Григ — В пещере горного короля", "genre": "Симф. скерцо-марш", "mode": "Минор", "meter": "4/4", "notes": [(59,0.25),(61,0.25),(62,0.25),(64,0.25),(66,0.25),(62,0.25),(66,0.5)]},
    {"min_g": 6, "max_g": 9, "title": "Ж. Бизе — Хабанера (опера «Кармен»)", "genre": "Хабанера", "mode": "Минор", "meter": "2/4", "notes": [(62,0.35),(61,0.2),(60,0.35),(59,0.2),(58,0.35),(57,0.5)]},
    {"min_g": 7, "max_g": 10, "title": "С. Рахманинов — Прелюдия до-диез минор", "genre": "Прелюдия-колокол", "mode": "Минор", "meter": "4/4", "notes": [(45,0.45),(44,0.45),(37,0.9)]},
    {"min_g": 8, "max_g": 10, "title": "С. Прокофьев — Танец рыцарей («Ромео и Джульетта»)", "genre": "Симф. танец", "mode": "Минор", "meter": "4/4", "notes": [(52,0.4),(55,0.2),(60,0.4),(59,0.2),(64,0.4),(63,0.2),(67,0.6)]},
    {"min_g": 8, "max_g": 10, "title": "Д. Шостакович — Вальс № 2", "genre": "Лирический вальс", "mode": "Минор", "meter": "3/4", "notes": [(67,0.45),(63,0.45),(60,0.45),(62,0.45),(63,0.45),(65,0.45),(67,0.8)]},
]

def _get_grade_modules(grade: int):
    g = max(1, min(10, int(grade)))
    return THEORY_MODULES.get(g, THEORY_MODULES[10])

def _gen_theory_question(grade: int, q_kind: str):
    g = max(1, min(10, int(grade)))
    if q_kind == "find_note":
        if g == 1:
            pool = [60, 62, 64, 65, 67, 69, 71]
        elif g == 2:
            pool = [48, 50, 52, 53, 55, 57, 59, 72, 74, 76, 77, 79]
        elif g <= 5:
            pool = [49, 51, 54, 56, 58, 61, 63, 66, 68, 70, 73, 75, 78]
        else:
            pool = list(range(41, 84))
        m = random.choice(pool)
        return {"type": "keyboard", "prompt": f"[{g} класс] Нажмите на клавиатуре ноту: {_midi_ru(m)}", "target_midi": m, "play_seq": [(m, 0.5)], "options": [], "answer": _midi_ru(m)}

    elif q_kind == "high_low":
        n1 = random.choice([55, 57, 60, 62, 64, 67])
        step = random.choice([7, 9, 12]) if g <= 2 else random.choice([2, 3, 4])
        n2 = n1 + step
        ask_high = random.choice([True, False])
        seq = [(n1, 0.45), (n2, 0.45)] if ask_high else [(n2, 0.45), (n1, 0.45)]
        ans = "Второй звук выше" if ask_high else "Второй звук ниже"
        return {"type": "choice", "prompt": f"[{g} класс] Определите направление движения мелодии:", "play_seq": seq, "options": ["Второй звук выше", "Второй звук ниже"], "answer": ans}

    elif q_kind == "mode_quiz":
        root = random.choice([60, 62, 64, 65, 67])
        if g <= 2:
            modes = [("Натуральный мажор", (0, 2, 4, 5, 7, 9, 11, 12)), ("Натуральный минор", (0, 2, 3, 5, 7, 8, 10, 12))]
        elif g <= 5:
            modes = [("Натуральный минор", (0, 2, 3, 5, 7, 8, 10, 12)), ("Гармонический минор (VII♯)", (0, 2, 3, 5, 7, 8, 11, 12)), ("Мелодический минор (VI♯, VII♯)", (0, 2, 3, 5, 7, 9, 11, 12))]
        else:
            modes = [("Дорийский лад (минор с VI♯)", (0, 2, 3, 5, 7, 9, 10, 12)), ("Фригийский лад (минор с II♭)", (0, 1, 3, 5, 7, 8, 10, 12)), ("Лидийский лад (мажор с IV♯)", (0, 2, 4, 6, 7, 9, 11, 12)), ("Миксолидийский лад (мажор с VII♭)", (0, 2, 4, 5, 7, 9, 10, 12))]
        lbl, ivs = random.choice(modes)
        return {"type": "choice", "prompt": f"[{g} класс] Определите лад прозвучавшего звукоряда:", "play_seq": [(root + iv, 0.26) for iv in ivs], "options": [x[0] for x in modes], "answer": lbl}

    elif q_kind == "meter_quiz":
        if g <= 3:
            meters = {
                "2/4": [(67, 0.32), (60, 0.32), (67, 0.32), (60, 0.32)],
                "3/4": [(72, 0.32), (64, 0.32), (67, 0.32), (72, 0.32), (64, 0.32), (67, 0.32)],
                "4/4": [(72, 0.28), (64, 0.28), (67, 0.28), (64, 0.28), (72, 0.28), (64, 0.28), (67, 0.28), (64, 0.28)],
            }
        elif g <= 6:
            meters = {
                "3/4": [(72, 0.30), (64, 0.30), (67, 0.30), (72, 0.30), (64, 0.30), (67, 0.30)],
                "6/8": [(72, 0.20), (67, 0.20), (64, 0.20), (69, 0.20), (65, 0.20), (60, 0.20)],
                "5/4": [(72, 0.26), (64, 0.26), (67, 0.26), (69, 0.26), (67, 0.26)],
            }
        else:
            meters = {
                "5/4": [(72, 0.25), (64, 0.25), (67, 0.25), (69, 0.25), (67, 0.25)],
                "6/8": [(72, 0.19), (67, 0.19), (64, 0.19), (69, 0.19), (65, 0.19), (60, 0.19)],
                "7/8": [(72, 0.19), (67, 0.19), (64, 0.19), (69, 0.19), (65, 0.19), (67, 0.19), (60, 0.19)],
            }
        m_choice = random.choice(list(meters.keys()))
        return {"type": "choice", "prompt": f"[{g} класс] Посчитайте пульсацию долей. Какой это размер?", "play_seq": meters[m_choice], "options": list(meters.keys()), "answer": m_choice}

    elif q_kind == "interval_quiz":
        if g <= 3:
            items = [("Малая секунда (м2)", 1), ("Большая секунда (б2)", 2), ("Малая терция (м3)", 3), ("Большая терция (б3)", 4), ("Чистая кварта (ч4)", 5), ("Чистая квинта (ч5)", 7), ("Чистая октава (ч8)", 12)]
        elif g <= 6:
            items = [("Тритон (ув.4 / ум.5)", 6), ("Малая секста (м6)", 8), ("Большая секста (б6)", 9), ("Малая септима (м7)", 10), ("Большая септима (б7)", 11)]
        else:
            items = [("Увеличенная секунда (ув.2)", 3), ("Тритон (ув.4 / ум.5)", 6), ("Уменьшённая септима (ум.7)", 9), ("Малая нона (м9)", 13), ("Большая нона (б9)", 14), ("Большая децима (б10)", 16)]
        lbl, semi = random.choice(items)
        r = random.choice([55, 57, 60, 62, 64])
        return {"type": "choice", "prompt": f"[{g} класс] Определите интервал на слух:", "play_seq": [(r, 0.42), (r + semi, 0.65)], "options": [x[0] for x in items], "answer": lbl}

    else:
        if g <= 2:
            items = [("Мажорное трезвучие (Б53)", (0, 4, 7)), ("Минорное трезвучие (М53)", (0, 3, 7))]
        elif g <= 4:
            items = [("Мажорное трезвучие (Б53)", (0, 4, 7)), ("Мажорный секстаккорд (Б6)", (0, 3, 8)), ("Мажорный квартсекстаккорд (Б64)", (0, 5, 9)), ("Минорный секстаккорд (М6)", (0, 4, 9)), ("Минорный квартсекстаккорд (М64)", (0, 5, 8))]
        elif g <= 7:
            items = [("Доминантсептаккорд (D7)", (0, 4, 7, 10)), ("Уменьшённое трезвучие (Ум.53)", (0, 3, 6)), ("Увеличенное трезвучие (Ув.53)", (0, 4, 8)), ("Доминантовый квинтсекстаккорд (D65)", (0, 3, 6, 8))]
        else:
            items = [("Уменьшённый вводный септаккорд (ум.VII7)", (0, 3, 6, 9)), ("Малый вводный септаккорд (м.VII7)", (0, 3, 6, 10)), ("Большой мажорный септаккорд (БМ7)", (0, 4, 7, 11)), ("Доминантовый секундаккорд (D2)", (0, 2, 6, 9))]
        lbl, ivs = random.choice(items)
        r = random.choice([53, 55, 57, 60])
        return {"type": "choice", "prompt": f"[{g} класс] Определите аккорд на слух:", "play_seq": [(r + iv, 0.34) for iv in ivs], "options": [x[0] for x in items], "answer": lbl}


class SightReadingStaff(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(135)
        self.target_midi = None
        self.clef = "treble"

    def set_note(self, midi_val):
        self.target_midi = int(midi_val) if midi_val is not None else None
        self.clef = "treble" if (self.target_midi is None or self.target_midi >= 60) else "bass"
        self.update()

    def paintEvent(self, ev):
        from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QFont
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor("#F8FAFC"))
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)

        gap = 12.0
        y_top = (h - 4 * gap) / 2.0
        x_left, x_right = 45, w - 35
        p.setPen(QPen(QColor("#64748B"), 1.5))
        for k in range(5):
            y_ln = int(round(y_top + k * gap))
            p.drawLine(x_left, y_ln, x_right, y_ln)

        p.setPen(QColor("#0284C7"))
        p.setFont(QFont("Serif", 36))
        p.drawText(x_left + 8, int(round(y_top + 3.6 * gap)), "\U0001D11E" if self.clef == "treble" else "\U0001D122")

        if self.target_midi is not None:
            names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
            steps = {'C': 0, 'D': 1, 'E': 2, 'F': 3, 'G': 4, 'A': 5, 'B': 6}
            dia = lambda n: (n // 12 - 1) * 7 + steps[names[n % 12][0]]
            base = 64 if self.clef == "treble" else 43
            ny = y_top + 4 * gap - (dia(self.target_midi) - dia(base)) * (gap / 2.0)
            nx = w / 2.0 + 25.0

            p.setPen(QPen(QColor("#475569"), 1.5))
            if ny <= y_top - gap + 0.5:
                ly = y_top - gap
                while ly >= ny - 0.5:
                    p.drawLine(int(nx - 16), int(round(ly)), int(nx + 16), int(round(ly)))
                    ly -= gap
            elif ny >= y_top + 5 * gap - 0.5:
                ly = y_top + 5 * gap
                while ly <= ny + 0.5:
                    p.drawLine(int(nx - 16), int(round(ly)), int(nx + 16), int(round(ly)))
                    ly += gap

            if "#" in names[self.target_midi % 12]:
                p.setPen(QColor("#DC2626"))
                p.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
                p.drawText(int(nx - 26), int(round(ny + 6)), "\u266f")

            p.setPen(QPen(QColor("#1D4ED8"), 2.0))
            p.setBrush(QBrush(QColor("#2563EB")))
            p.save()
            p.translate(nx, ny)
            p.rotate(-18)
            p.drawEllipse(-9, -6, 18, 12)
            p.restore()
            p.drawLine(int(nx + 8), int(round(ny)), int(nx + 8), int(round(ny - 34)))
        p.end()
class MusicSchoolDialog(QFrame):
    def __init__(self, win, start_tab=0):
        super().__init__(win)
        self.win = win
        self.settings = QSettings("NowPiano", "NowPianoV3")
        self.setWindowTitle(_st("win_title"))
        self.resize(760, 500)
        

        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        self.lbl_grade_w = QLabel(_st("lbl_grade")); top.addWidget(self.lbl_grade_w)
        self.grade_cb = QComboBox()
        for g in range(1, 11):
            self.grade_cb.addItem(_st("grade_fmt", g=g))
        self.grade_cb.currentIndexChanged.connect(self._on_grade_changed)
        top.addWidget(self.grade_cb)
        top.addStretch(1)
        btn_x = QPushButton("✕"); btn_x.setFixedSize(30, 30); btn_x.setToolTip("Закрыть / На начальный экран"); btn_x.setStyleSheet("QPushButton { background:#FEE2E2; color:#DC2626; border:1.5px solid #FCA5A5; border-radius:7px; padding:0px; font-size:15px; font-weight:800; } QPushButton:hover { background:#FECACA; color:#991B1B; }"); btn_x.clicked.connect(self._close_panel); top.addWidget(btn_x)
        lay.addLayout(top)

        self.tabs = QTabWidget()
        
        lay.addWidget(self.tabs, 1)

        self._build_theory_tab()
        self._build_lit_tab()
        self._build_exam_tab()
        self._build_diary_tab()
        self.tabs.setCurrentIndex(start_tab)
        self._on_grade_changed()

    def _play_notes(self, seq):
        ae = getattr(self.win, "audio", None)
        if ae is None or not seq: return
        def _w():
            self._self_playing = True
            for p, d in seq:
                try: ae.note_on(int(p), 92)
                except Exception: pass
                time.sleep(float(d))
                try: ae.note_off(int(p))
                except Exception: pass
                time.sleep(0.05)
            self._self_playing = False
        threading.Thread(target=_w, daemon=True).start()

    def _inc_stat(self, subj_key, grade, passed_exam=False):
        data = json.loads(self.settings.value("school/stats", "{}"))
        st = data.setdefault(str(grade), {"theory": 0, "lit": 0, "exam_passed": False})
        if subj_key in st: st[subj_key] = int(st[subj_key]) + 1
        if passed_exam: st["exam_passed"] = True
        self.settings.setValue("school/stats", json.dumps(data))
        self._refresh_diary()

    def _build_theory_tab(self):
        w = QWidget(); v = QVBoxLayout(w)
        self.th_mod_cb = QComboBox(); self.th_mod_cb.currentIndexChanged.connect(self._new_theory_task); v.addWidget(self.th_mod_cb)
        self.th_desc = QLabel(""); self.th_desc.setWordWrap(True); self.th_desc.setStyleSheet("color:#FFFFFF;"); v.addWidget(self.th_desc)
        self.th_prompt = QLabel(""); self.th_prompt.setWordWrap(True); self.th_prompt.setStyleSheet("background:#0F2963;color:#FFFFFF;border:1px solid #38BDF8;padding:12px;border-radius:10px;font-size:14px;font-weight:700;padding:6px 10px;min-height:24px;"); v.addWidget(self.th_prompt)
        rb = QHBoxLayout()
        b1 = QPushButton("🔊 Послушать"); b1.clicked.connect(lambda: self._play_notes(self.cur_th.get("play_seq", [])))
        b2 = QPushButton("🎲 Новое задание"); b2.clicked.connect(self._new_theory_task)
        rb.addWidget(b1); rb.addWidget(b2); rb.addStretch(1); v.addLayout(rb)
        self.th_opts_lay = QVBoxLayout(); v.addLayout(self.th_opts_lay)
        self.th_status = QLabel(""); self.th_status.setStyleSheet("color:#38BDF8;font-weight:700;"); v.addWidget(self.th_status); v.addStretch(1)
        self.tabs.addTab(w, _st("tab_theory"))

    def _new_theory_task(self):
        g = self.grade_cb.currentIndex() + 1
        mods = _get_grade_modules(g)
        _, desc, q_kind = mods[max(0, min(len(mods) - 1, self.th_mod_cb.currentIndex()))]
        self.th_desc.setText(desc)
        self.cur_th = _gen_theory_question(g, q_kind)
        self.th_prompt.setText(self.cur_th["prompt"])
        while self.th_opts_lay.count():
            it = self.th_opts_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        if self.cur_th["type"] == "choice":
            for opt in self.cur_th["options"]:
                b = QPushButton(opt); b.clicked.connect(lambda _c=False, o=opt: self._check_th(o)); self.th_opts_lay.addWidget(b)
        if not hasattr(self, "sr_staff"):
            self.sr_staff = SightReadingStaff(self)
            self.th_prompt.parentWidget().layout().insertWidget(3, self.sr_staff)
        if self.cur_th["type"] == "keyboard":
            self.sr_staff.setVisible(True)
            self.sr_staff.set_note(self.cur_th["target_midi"])
            self.th_prompt.setText(f"[{g} класс] Прочитайте ноту с листа и нажмите её на клавиатуре:")
        else:
            self.sr_staff.setVisible(False)
        self.th_status.setText("Выберите ответ или нажмите ноту на клавиатуре.")
        if self.cur_th["type"] != "keyboard":
            self._play_notes(self.cur_th.get("play_seq", []))

    def _check_th(self, chosen):
        g = self.grade_cb.currentIndex() + 1
        if chosen == self.cur_th["answer"]:
            self.th_status.setStyleSheet("color:#4ADE80;font-weight:700;"); self.th_status.setText(f"✅ Верно: {chosen}"); self._inc_stat("theory", g); QTimer.singleShot(1100, self._new_theory_task)
        else:
            self.th_status.setStyleSheet("color:#F87171;font-weight:700;"); self.th_status.setText(f"❌ Правильно: {self.cur_th['answer']}")

    def on_midi_note_played(self, midi_pitch: int):
        if not getattr(self, "_self_playing", False) and self.isVisible() and self.tabs.currentIndex() == 0 and getattr(self, "cur_th", {}).get("type") == "keyboard":
            if int(midi_pitch) == int(self.cur_th["target_midi"]):
                self.th_status.setStyleSheet("color:#4ADE80;font-weight:700;"); self.th_status.setText(f"✅ Верно! {_midi_ru(midi_pitch)}")
                self._inc_stat("theory", self.grade_cb.currentIndex() + 1)
                QTimer.singleShot(800, self._new_theory_task)

    def _build_lit_tab(self):
        w = QWidget(); v = QVBoxLayout(w)
        self.lit_prompt = QLabel(""); self.lit_prompt.setWordWrap(True); self.lit_prompt.setStyleSheet("background:#0F2963;color:#FFFFFF;border:1px solid #38BDF8;padding:12px;border-radius:10px;font-size:14px;font-weight:700;padding:6px 10px;min-height:24px;"); v.addWidget(self.lit_prompt)
        rb = QHBoxLayout()
        b1 = QPushButton("🔊 Прослушать тему"); b1.clicked.connect(lambda: self._play_notes(self.cur_lit["notes"]))
        b2 = QPushButton("🎲 Следующая тема"); b2.clicked.connect(self._new_lit_task)
        rb.addWidget(b1); rb.addWidget(b2); rb.addStretch(1); v.addLayout(rb)
        self.lit_opts = QVBoxLayout(); v.addLayout(self.lit_opts)
        self.lit_status = QLabel(""); self.lit_status.setStyleSheet("color:#38BDF8;font-weight:700;"); v.addWidget(self.lit_status); v.addStretch(1)
        self.tabs.addTab(w, _st("tab_lit"))

    def _new_lit_task(self):
        g = self.grade_cb.currentIndex() + 1
        pool = [p for p in LIT_PIECES if p["min_g"] <= g <= p["max_g"]] or LIT_PIECES
        prev_lit = getattr(self, "cur_lit", None)
        if len(pool) > 1 and prev_lit in pool:
            pool = [p for p in pool if p != prev_lit]
        self.cur_lit = random.choice(pool)
        self.lit_prompt.setText(f"[{g} класс] Определите жанр, лад и размер прозвучавшей темы:")
        while self.lit_opts.count():
            it = self.lit_opts.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        ok = f"{self.cur_lit['genre']} ({self.cur_lit['mode']}, {self.cur_lit['meter']})"
        dist = [f"{p['genre']} ({p['mode']}, {p['meter']})" for p in LIT_PIECES if p != self.cur_lit]
        ch = list(dict.fromkeys([ok] + random.sample(dist, min(3, len(dist)))))
        random.shuffle(ch)
        for c in ch:
            b = QPushButton(c); b.clicked.connect(lambda _x=False, a=c, k=ok: self._check_lit(a, k)); self.lit_opts.addWidget(b)
        self.lit_status.setText("")
        self._play_notes(self.cur_lit["notes"])

    def _check_lit(self, a, ok):
        g = self.grade_cb.currentIndex() + 1
        if a == ok:
            self.lit_status.setStyleSheet("color:#4ADE80;font-weight:700;"); self.lit_status.setText(f"✅ Верно! {self.cur_lit['title']}"); self._inc_stat("lit", g); QTimer.singleShot(1100, self._new_lit_task)
        else:
            self.lit_status.setStyleSheet("color:#F87171;font-weight:700;"); self.lit_status.setText(f"❌ Это: {self.cur_lit['title']} — {ok}")
    def _build_exam_tab(self):
        w = QWidget(); v = QVBoxLayout(w)
        self.ex_prog = QProgressBar(); self.ex_prog.setRange(0, 5); v.addWidget(self.ex_prog)
        self.ex_q_lbl = QLabel(""); self.ex_q_lbl.setWordWrap(True); self.ex_q_lbl.setStyleSheet("background:#0F2963;color:#FFFFFF;border:1px solid #38BDF8;padding:12px;border-radius:10px;font-size:14px;font-weight:700;padding:6px 10px;min-height:24px;"); v.addWidget(self.ex_q_lbl)
        rb = QHBoxLayout()
        b1 = QPushButton("🚀 Начать зачёт"); b1.clicked.connect(self._start_exam)
        b2 = QPushButton("🔊 Послушать"); b2.clicked.connect(lambda: self._play_notes(self.cur_ex.get("play_seq", [])))
        rb.addWidget(b1); rb.addWidget(b2); rb.addStretch(1); v.addLayout(rb)
        self.ex_opts = QVBoxLayout(); v.addLayout(self.ex_opts)
        self.ex_status = QLabel(""); self.ex_status.setStyleSheet("color:#38BDF8;font-weight:700;"); v.addWidget(self.ex_status); v.addStretch(1)
        self.tabs.addTab(w, _st("tab_exam"))

    def _start_exam(self):
        self.ex_step, self.ex_score = 0, 0
        self.ex_prog.setValue(0)
        self._next_exam_q()

    def _next_exam_q(self):
        g = self.grade_cb.currentIndex() + 1
        while self.ex_opts.count():
            it = self.ex_opts.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        if self.ex_step >= 5:
            if self.ex_score >= 4:
                self._inc_stat("theory", g, passed_exam=True)
                self.ex_q_lbl.setText(f"🏆 ЗАЧЁТ ЗА {g} КЛАСС СДАН ({self.ex_score}/5)!")
                self.ex_status.setText("Отметка «⭐ Освоено» сохранена в дневнике.")
            else:
                self.ex_q_lbl.setText(f"Результат: {self.ex_score}/5 (нужно минимум 4).")
            return
        kinds = ["high_low", "mode_quiz", "meter_quiz", "interval_quiz", "chord_quiz"] if g <= 2 else ["mode_quiz", "meter_quiz", "interval_quiz", "chord_quiz", "interval_quiz"]
        self.cur_ex = _gen_theory_question(g, kinds[self.ex_step % len(kinds)])
        self.ex_q_lbl.setText(f"Вопрос {self.ex_step + 1}/5: {self.cur_ex['prompt']}")
        for o in self.cur_ex["options"]:
            b = QPushButton(o); b.clicked.connect(lambda _c=False, ans=o: self._ans_exam(ans)); self.ex_opts.addWidget(b)
        self._play_notes(self.cur_ex.get("play_seq", []))

    def _ans_exam(self, ans):
        if ans == self.cur_ex["answer"]: self.ex_score += 1
        self.ex_step += 1; self.ex_prog.setValue(self.ex_step); self._next_exam_q()

    def _build_diary_tab(self):
        w = QWidget(); v = QVBoxLayout(w)
        self.diary_tbl = QTableWidget(10, 6)
        self.diary_tbl.setHorizontalHeaderLabels(_st("diary_cols"))
        self.diary_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.diary_tbl.setStyleSheet("QTableWidget{background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;} QHeaderView::section{background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;font-weight:700;}")
        v.addWidget(self.diary_tbl)
        self.tabs.addTab(w, _st("tab_diary"))

    def _close_panel(self):
        self.hide()
        w = self.window()
        for hw in getattr(w, "_v3_hidden_widgets", []) if w is not None else []:
            try:
                hw.setVisible(True)
                hw.show()
            except Exception:
                pass

    def _refresh_diary(self):
        data = json.loads(self.settings.value("school/stats", "{}"))
        ac_done = len(json.loads(self.settings.value("academy/completed", "[]")))
        for g in range(1, 11):
            st = data.get(str(g), {})
            self.diary_tbl.setItem(g - 1, 0, QTableWidgetItem(_st("grade_fmt", g=g)))
            self.diary_tbl.setItem(g - 1, 1, QTableWidgetItem(f"{ac_done} ур." if g == 1 else "По программе"))
            self.diary_tbl.setItem(g - 1, 2, QTableWidgetItem("Активно"))
            self.diary_tbl.setItem(g - 1, 3, QTableWidgetItem(f"{st.get('theory', 0)} зад."))
            self.diary_tbl.setItem(g - 1, 4, QTableWidgetItem(f"{st.get('lit', 0)} тем"))
            self.diary_tbl.setItem(g - 1, 5, QTableWidgetItem(_st("passed") if st.get("exam_passed") else _st("in_prog")))

    def _on_grade_changed(self):
        g = self.grade_cb.currentIndex() + 1
        self.th_mod_cb.blockSignals(True); self.th_mod_cb.clear()
        for t, _, _ in _get_grade_modules(g): self.th_mod_cb.addItem(t)
        self.th_mod_cb.blockSignals(False)
        self._new_theory_task(); self._new_lit_task(); self._start_exam(); self._refresh_diary()

def attach_music_school(win):
    def _open(idx=0):
        ap = getattr(win, "_academy_panel", None)
        if ap is not None and ap.isVisible():
            try:
                if hasattr(ap, "deactivate"): ap.deactivate()
                else: ap.hide()
            except Exception: pass
        dlg = getattr(win, "_v3_school_dlg", None)
        if dlg is not None:
            try: dlg.hide(); dlg.setParent(None); dlg.deleteLater()
            except Exception: pass
        dlg = MusicSchoolDialog(win, start_tab=idx)
        dlg.setObjectName("MusicSchoolPanel")
        dlg.setStyleSheet("""QFrame#MusicSchoolPanel {
    background: #F8FAFC;
    border: 1.5px solid #CBD5E1;
    border-radius: 12px;
    color: #0F172A;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}
QFrame#MusicSchoolPanel QLabel {
    color: #0F172A;
    background: transparent;
    font-size: 13px;
}
QFrame#MusicSchoolPanel QComboBox {
    background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;
    border: 1.5px solid #94A3B8;
    border-radius: 7px;
    padding: 4px 10px;
    font-size: 13px;
    font-weight: 600;
}
QFrame#MusicSchoolPanel QComboBox QAbstractItemView {
    background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;
    selection-background-color: #DBEAFE;
    selection-color: #1E3A8A;
}
QFrame#MusicSchoolPanel QTabWidget::pane {
    background: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 10px;
    padding: 6px;
}
QFrame#MusicSchoolPanel QTabBar::tab {
    background: #E2E8F0;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 7px 14px;
    margin-right: 4px;
    font-size: 13px;
    font-weight: 600;
}
QFrame#MusicSchoolPanel QTabBar::tab:selected {
    background: #0284C7;
    color: #FFFFFF;
    border-color: #0284C7;
}
QFrame#MusicSchoolPanel QPushButton {
    background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;
    border: 1.5px solid #93C5FD;
    border-radius: 8px;
    padding: 6px 14px;
    font-size: 13px;
    font-weight: 600;
}
QFrame#MusicSchoolPanel QPushButton:hover {
    background: #DBEAFE;
    border-color: #0284C7;
}
QFrame#MusicSchoolPanel QTableWidget {
    background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;
    gridline-color: #E2E8F0;
    font-size: 13px;
}
QFrame#MusicSchoolPanel QHeaderView::section {
    background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;
    font-weight: 700;
    padding: 5px;
    border: 1px solid #CBD5E1;
}""")
        win._v3_school_dlg = dlg
        cw = win.centralWidget() if hasattr(win, "centralWidget") else None
        lay = cw.layout() if cw is not None else None
        kb = getattr(win, "keyboard", None)
        dlg.setMinimumHeight(340)
        if lay is not None:
            win._v3_hidden_widgets = []
            for idx_i in range(lay.count()):
                w_item = lay.itemAt(idx_i).widget()
                if w_item is not None and w_item is not dlg and w_item is not kb and w_item.objectName() != "AcademyPanel":
                    if w_item.isVisible():
                        w_item.hide()
                        win._v3_hidden_widgets.append(w_item)
            lay.insertWidget(0, dlg, 1)
        if idx == 10:
            dlg.tabs.setCurrentIndex(0)
            if dlg.th_mod_cb.count() > 1:
                dlg.th_mod_cb.setCurrentIndex(1)
            dlg._new_theory_task()
        else:
            dlg.tabs.setCurrentIndex(idx)
        dlg._refresh_diary()
        dlg.setVisible(True)
        dlg.show()

    def _ensure_menu():
        mb = win.menuBar() if hasattr(win, "menuBar") else None
        if mb is None: return
        cur_l = str(_school_lang() or "ru").lower()[:2]
        found_valid = False
        for a in list(mb.actions()):
            t = a.text() or ""
            if getattr(a, "_v3_is_school_menu", False) or ("Школа" in t) or ("Music School" in t) or ("音乐学校" in t):
                if not found_valid and getattr(a, "_v3_lang", "") == cur_l:
                    found_valid = True
                else:
                    mb.removeAction(a)
        if found_valid:
            return
        m = mb.addMenu(_st("menu_title"))
        m_act = m.menuAction()
        m_act._v3_is_school_menu = True
        m_act._v3_lang = cur_l
        for lbl, i in [(_st("m_theory"), 0), (_st("m_sight"), 10), (_st("m_lit"), 1), (_st("m_exam"), 2), (_st("m_diary"), 3)]:
            a = QAction(lbl, win)
            a.triggered.connect(lambda _c=False, k=i: _open(k))
            m.addAction(a)

    _ensure_menu()
    if not getattr(win, "_v3_school_guard", False):
        win._v3_school_guard = True
        _guard = QTimer(win)
        _guard.timeout.connect(_ensure_menu)
        pass

    ae = getattr(win, "audio", None)
    if ae is not None and hasattr(ae, "note_on") and not getattr(ae, "_v3_school_nh", False):
        ae._v3_school_nh = True
        _o = ae.note_on
        def _son(p, v=85, *a, **kw):
            r = _o(p, v, *a, **kw)
            d = getattr(win, "_v3_school_dlg", None)
            if d is not None and d.isVisible():
                try: d.on_midi_note_played(int(p))
                except Exception: pass
            return r
        ae.note_on = _son


