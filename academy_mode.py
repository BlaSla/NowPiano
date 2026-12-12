from solfeggio_mode import str_solf, generate_solfeggio_task
from PyQt6.QtWidgets import QApplication
from academy_i18n import tr
import math, struct, wave, io
try:
    import winsound
except ImportError:
    winsound = None

def _make_woodblock_wav(freq: float, dur_ms: int = 38) -> bytes:
    sr = 22050
    n = int(sr * dur_ms / 1000.0)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(n):
            t = i / sr
            env = math.exp(-t * 95.0)
            # Деревянный резонанс: основной тон + обертон 2.75x
            s = env * (0.72 * math.sin(2 * math.pi * freq * t) + 0.28 * math.sin(2 * math.pi * (freq * 2.75) * t))
            val = max(-32767, min(32767, int(s * 28000)))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    return buf.getvalue()

import tempfile, os
_METRO_HI_PATH = os.path.join(tempfile.gettempdir(), "np_metro_hi.wav")
_METRO_LO_PATH = os.path.join(tempfile.gettempdir(), "np_metro_lo.wav")
with open(_METRO_HI_PATH, "wb") as _f: _f.write(_make_woodblock_wav(1180.0, 36))
with open(_METRO_LO_PATH, "wb") as _f: _f.write(_make_woodblock_wav(860.0, 36))
from curriculum_10years import FULL_CURRICULUM
import json
from PyQt6.QtCore import Qt, QSettings, QTimer, QRectF
from PyQt6.QtGui import QAction, QPainter, QColor, QPen, QFont, QPainterPath
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QProgressBar, QFrame, QSpinBox
)

CURRICULUM = list((
    {
        "id": "stage1_lesson1",
        "diagram": "hand_and_c",
        "stage": "Этап 1. Знакомство с инструментом",
        "title": "Урок 1. Правильная рука и поиск ноты До",
        "theory": "<b>Как держать руку:</b> Сядьте ровно, плечи расслаблены. Представьте, что вы мягко держите в ладони маленькое яблоко — пальцы округлые, запястье не провисает и не задрано вверх.<br><b>Где искать ноту До:</b> Посмотрите на черные клавиши — они идут группами по <b>2</b> и по <b>3</b>. Белая клавиша сразу <b>слева от двух черных</b> — это всегда <b>До</b>.",
        "task_desc": "Мягко, без резкого удара нажмите по очереди три ноты <b>До</b>: в малой, первой и второй октавах.",
        "mode": "sequence",
        "notes": list((48, 60, 72)),
        "hand": "right",
        "max_vel": 108
    },
    {
        "id": "stage1_lesson2",
        "diagram": "landmarks",
        "stage": "Этап 1. Знакомство с инструментом",
        "title": "Урок 2. Три главных ориентира: До, Соль и Фа",
        "theory": "<b>Секрет быстрого чтения нот:</b> Не нужно учить все ноты подряд. Запомните 3 «маяка» в центре клавиатуры: <b>До1</b> (посередине), <b>Соль1</b> (выше, в скрипичном ключе) и <b>Фа малой</b> (ниже, в басовом ключе). От них легко найти любую другую ноту.",
        "task_desc": "Сыграйте по очереди ноты-маяки: <b>До1 → Соль1 → До1 → Фа малой → До1</b>.",
        "mode": "sequence",
        "notes": list((60, 67, 60, 53, 60)),
        "hand": "both",
        "max_vel": 112
    },
    {
        "id": "stage1_lesson3",
        "diagram": "steps_skips",
        "stage": "Этап 1. Знакомство с инструментом",
        "title": "Урок 3. Шаг (соседняя) и скачок (через одну)",
        "theory": "<b>Как двигается мелодия:</b> Переход на соседнюю белую клавишу называется <b>шагом</b>. Прыжок через одну клавишу называется <b>скачком</b>. Играйте 2-м и 3-м пальцами.",
        "task_desc": "Сыграйте мелодию из шагов и скачков от До1: <b>До – Ре – Ми – Ре – До – Ми – До</b>.",
        "mode": "sequence",
        "notes": list((60, 62, 64, 62, 60, 64, 60)),
        "hand": "right",
        "max_vel": 115
    },
    {
        "id": "stage2_lesson1",
        "diagram": "fingers_legato",
        "stage": "Этап 2. Плавная игра и две руки",
        "title": "Урок 4. Номера пальцев и связная игра (Легато)",
        "theory": "<b>Номера пальцев:</b> Большой — <b>1</b>, указательный — <b>2</b>, средний — <b>3</b>, безымянный — <b>4</b>, мизинец — <b>5</b>.<br><b>Плавная игра (Легато):</b> Звуки должны перетекать друг в друга без пауз, как при пении.",
        "task_desc": "Плавно сыграйте вверх и вниз: <b>До (1) – Ре (2) – Ми (3) – Фа (4) – Соль (5) – Фа (4) – Ми (3) – Ре (2) – До (1)</b>.",
        "mode": "sequence",
        "notes": list((60, 62, 64, 65, 67, 65, 64, 62, 60)),
        "hand": "right",
        "max_vel": 112
    },
    {
        "id": "stage2_lesson2",
        "diagram": "two_hands",
        "stage": "Этап 2. Плавная игра и две руки",
        "title": "Урок 5. Играем двумя руками: «Ода к радости»",
        "theory": "<b>Работа двух рук:</b> Левая рука мягко нажимает нижнюю басовую ноту <b>До</b> и держит её как фундамент, а правая рука поет мелодию.",
        "task_desc": "Сыграйте мелодию правой рукой (первый и последний звуки нажмите одновременно с басом До в левой руке).",
        "mode": "steps_chords",
        "steps": list((
            {"notes": list((48, 64)), "left": list((48,)), "right": list((64,))},
            {"notes": list((64,)), "left": list(), "right": list((64,))},
            {"notes": list((65,)), "left": list(), "right": list((65,))},
            {"notes": list((67,)), "left": list(), "right": list((67,))},
            {"notes": list((67,)), "left": list(), "right": list((67,))},
            {"notes": list((65,)), "left": list(), "right": list((65,))},
            {"notes": list((64,)), "left": list(), "right": list((64,))},
            {"notes": list((62,)), "left": list(), "right": list((62,))},
            {"notes": list((48, 60)), "left": list((48,)), "right": list((60,))}
        )),
        "max_vel": 115
    },
    {
        "id": "stage3_lesson1",
        "diagram": "staff_lines",
        "stage": "Этап 3. Читаем ноты с листа",
        "title": "Урок 6. Скрипичный ключ: ноты на линейках",
        "theory": "<b>Нотный стан:</b> Это 5 линеек, которые считаются снизу вверх. <b>Скрипичный ключ</b> показывает, где живет нота <b>Соль1</b> (на 2-й линейке).<br><b>Запомните ноты прямо на линейках (снизу вверх):</b> 1-я — <b>Ми</b>, 2-я — <b>Соль</b>, 3-я — <b>Си</b>, 4-я — <b>Ре2</b>.",
        "task_desc": "Прочитайте по схеме и сыграйте ноты на линейках вверх и вниз: <b>Ми1 – Соль1 – Си1 – Ре2 – Си1 – Соль1 – Ми1</b>.",
        "mode": "sequence",
        "notes": list((64, 67, 71, 74, 71, 67, 64)),
        "hand": "right",
        "max_vel": 115
    },
    {
        "id": "stage3_lesson2",
        "diagram": "staff_spaces",
        "stage": "Этап 3. Читаем ноты с листа",
        "title": "Урок 7. Ноты в окошках (между линейками)",
        "theory": "<b>Между линейками:</b> В окошках между 5 линейками живут еще 4 ноты (снизу вверх): 1-е окошко — <b>Фа1</b>, 2-е — <b>Ля1</b>, 3-е — <b>До2</b>, 4-е — <b>Ми2</b>.<br>Вместе они складываются в слово <b>ФА-ЛЯ-ДО-МИ</b>!",
        "task_desc": "Сыграйте ноты в окошках снизу вверх и обратно: <b>Фа1 – Ля1 – До2 – Ми2 – До2 – Ля1 – Фа1</b>.",
        "mode": "sequence",
        "notes": list((65, 69, 72, 76, 72, 69, 65)),
        "hand": "right",
        "max_vel": 115
    },
    {
        "id": "stage3_lesson3",
        "diagram": "staff_bass",
        "stage": "Этап 3. Читаем ноты с листа",
        "title": "Урок 8. Басовый ключ: ноты для левой руки",
        "theory": "<b>Басовый ключ:</b> Нужен для низких нот левой руки. Две точки ключа обнимают 4-ю линейку — там живет нота <b>Фа малой октавы</b>.<br>Ниже неё располагаются ноты <b>До – Ре – Ми – Фа – Соль</b> малой октавы.",
        "task_desc": "Сыграйте левой рукой (от мизинца 5 к большому 1) басовую лесенку: <b>До3 – Ре3 – Ми3 – Фа3 – Соль3 – Фа3 – Ми3 – Ре3 – До3</b>.",
        "mode": "sequence",
        "notes": list((48, 50, 52, 53, 55, 53, 52, 50, 48)),
        "hand": "left",
        "max_vel": 115
    }
,
    {
        "id": "stage4_lesson1",
        "diagram": "sharps_flats",
        "stage": "Этап 4. Знаки альтерации и гаммы",
        "title": "Урок 9. Знак Диез (#) и черные клавиши",
        "theory": "<b>Диез (#):</b> Повышает ноту на полтона — то есть на самую близкую клавишу <b>справа</b> (обычно черную). Например, черная клавиша справа от Фа называется <b>Фа-диез (Фа#)</b>.",
        "task_desc": "Сыграйте мотив с диезами: <b>Ми1 – Фа#1 – Соль#1 – Ля1 – Соль#1 – Фа#1 – Ми1</b>.",
        "mode": "sequence",
        "notes": list((64, 66, 68, 69, 68, 66, 64)),
        "hand": "right",
        "max_vel": 115
    },
    {
        "id": "stage4_lesson2",
        "diagram": "scale_thumb",
        "stage": "Этап 4. Знаки альтерации и гаммы",
        "title": "Урок 10. Гамма До-мажор (переход 1-го пальца)",
        "theory": "<b>Секрет плавной гаммы:</b> У нас 5 пальцев, а в октаве 8 нот. Чтобы не делать скачков, сыграйте <b>До(1) – Ре(2) – Ми(3)</b>, а затем мягко подведите <b>1-й (большой) палец</b> снизу на ноту <b>Фа</b> и доиграйте до До2!",
        "task_desc": "Сыграйте гамму До-мажор вверх на целую октаву: <b>До1 – Ре1 – Ми1 – Фа1 – Соль1 – Ля1 – Си1 – До2</b>.",
        "mode": "sequence",
        "notes": list((60, 62, 64, 65, 67, 69, 71, 72)),
        "hand": "right",
        "max_vel": 115
    },
    {
        "id": "stage5_lesson1",
        "diagram": "chords",
        "stage": "Этап 5. Аккорды и классический репертуар",
        "title": "Урок 11. Первые аккорды: До-мажор и Ля-минор",
        "theory": "<b>Трезвучие:</b> Это аккорд из трех звуков, взятых через одну клавишу одновременно (пальцами <b>1 – 3 – 5</b>). Опускайте все три пальца единым мягким движением кисти, без зажима.",
        "task_desc": "Возьмите по очереди два трезвучия: <b>До-мажор (До1+Ми1+Соль1)</b>, затем <b>Ля-минор (Ля3+До1+Ми1)</b>, и снова <b>До-мажор</b>.",
        "mode": "steps_chords",
        "steps": list((
            {"notes": list((60, 64, 67)), "left": list(), "right": list((60, 64, 67))},
            {"notes": list((57, 60, 64)), "left": list(), "right": list((57, 60, 64))},
            {"notes": list((60, 64, 67)), "left": list(), "right": list((60, 64, 67))}
        )),
        "max_vel": 118
    },
    {
        "id": "stage5_lesson2", "diagram": "two_hands_elise",
        "stage": "Этап 5. Аккорды и классический репертуар",
        "title": "Урок 12. Выпускная пьеса: «К Элизе» Л. ван Бетховена",
        "theory": "<b>Выпускной этюд:</b> Знаменитая тема Бетховена строится на мягком чередовании <b>Ми2 и Ре#2</b> в правой руке с плавным ответом левой руки (<b>Ля3 – Ми3 – Ля3</b>).",
        "task_desc": "Сыграйте вступление «К Элизе» двумя руками: <b>Ми2 – Ре#2 – Ми2 – Ре#2 – Ми2 – Си1 – Ре2 – До2 – (Ля3+Ля1)</b>.",
        "mode": "steps_chords",
        "steps": list((
            {"notes": list((76,)), "left": list(), "right": list((76,))},
            {"notes": list((75,)), "left": list(), "right": list((75,))},
            {"notes": list((76,)), "left": list(), "right": list((76,))},
            {"notes": list((75,)), "left": list(), "right": list((75,))},
            {"notes": list((76,)), "left": list(), "right": list((76,))},
            {"notes": list((71,)), "left": list(), "right": list((71,))},
            {"notes": list((74,)), "left": list(), "right": list((74,))},
            {"notes": list((72,)), "left": list(), "right": list((72,))},
            {"notes": list((45, 69)), "left": list((45,)), "right": list((69,))}
        )),
        "max_vel": 115
    }
))

NOTE_NAMES_RU = list(("До", "До#", "Ре", "Ре#", "Ми", "Фа", "Фа#", "Соль", "Соль#", "Ля", "Ля#", "Си"))
def midi_to_name(m: int) -> str:
    return f"{NOTE_NAMES_RU[m % 12]}{(m // 12) - 1}"
class LessonDiagram(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.mode = "hand_and_c"
        self.setMinimumSize(620, 225); self.setMaximumHeight(235)

    def set_mode(self, mode: str):
        self.mode = mode
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QColor("#F8FAFC"))
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(1, 1, self.width() - 2, self.height() - 2, 12, 12)

        fn = getattr(self, f"_draw_{self.mode}", None)
        if callable(fn):
            fn(p)

    def set_step_notes(self, notes: list, active_notes: list, step_idx: int = 0):
        self.lesson_steps = list(notes)
        self.active_notes = set(active_notes)
        self.cur_step_idx = step_idx
        self.update()

    def _draw_brace(self, p: QPainter, x_right: float, y_top: float, y_bot: float):
        p.save()
        mid_y = (y_top + y_bot) / 2.0
        h = y_bot - y_top
        w = max(11.0, h * 0.10)
        path = QPainterPath()
        path.moveTo(x_right, y_top)
        path.cubicTo(x_right - w * 1.1, y_top + h * 0.08, x_right - w * 0.1, mid_y - h * 0.12, x_right - w * 1.25, mid_y)
        path.cubicTo(x_right - w * 0.1, mid_y + h * 0.12, x_right - w * 1.1, y_bot - h * 0.08, x_right, y_bot)
        path.cubicTo(x_right - w * 0.75, y_bot - h * 0.08, x_right + w * 0.1, mid_y + h * 0.12, x_right - w * 0.85, mid_y)
        path.cubicTo(x_right + w * 0.1, mid_y - h * 0.12, x_right - w * 0.75, y_top + h * 0.08, x_right, y_top)
        p.fillPath(path, QColor("#0F172A"))
        p.restore()

    def _draw_treble_clef(self, p: QPainter, x: float, y_line2: float, step: float):
        p.save()
        f = QFont("Segoe UI Symbol", 48)
        raw = QPainterPath()
        raw.addText(0, 0, f, "\U0001D11E")
        br = raw.boundingRect()
        if br.height() > 1:
            target_h = step * 7.1
            sc = target_h / br.height()
            p.translate(x - (br.width() * sc) / 2.0, y_line2 - target_h * 0.56)
            p.scale(sc, sc)
            p.translate(-br.left(), -br.top())
            p.fillPath(raw, QColor("#0F172A"))
        p.restore()

    def _draw_bass_clef(self, p: QPainter, x: float, y_line4: float, step: float):
        p.save()
        f = QFont("Segoe UI Symbol", 42)
        raw = QPainterPath()
        raw.addText(0, 0, f, "\U0001D122")
        br = raw.boundingRect()
        if br.height() > 1:
            target_h = step * 3.1
            sc = target_h / br.height()
            p.translate(x - (br.width() * sc) / 2.0, y_line4 - target_h * 0.18)
            p.scale(sc, sc)
            p.translate(-br.left(), -br.top())
            p.fillPath(raw, QColor("#0F172A"))
        p.restore()

    def _draw_single_note(self, p: QPainter, nx: float, ny: float, dur: float, stem_up: bool, is_cur: bool, dual: bool, is_solved: bool = False):
        p.save()
        rx = (16.0 if dual else 20.0) * (1.15 if dur >= 4.0 else 1.0)
        ry = 11.0 if dual else 14.0
        col_fill = QColor("#16A34A") if is_solved else (QColor("#38BDF8") if is_cur else (QColor("#FFFFFF") if dur >= 2.0 else QColor("#0F172A")))
        col_pen = QColor("#15803D") if is_solved else (QColor("#0284C7") if is_cur else QColor("#0F172A"))

        # Классический легкий наклон головки ноты (-18 градусов)
        p.save()
        p.translate(nx, ny)
        p.rotate(-18.0)
        p.setBrush(col_fill)
        p.setPen(QPen(col_pen, 2.0 if dur >= 2.0 else 1.5))
        p.drawEllipse(QRectF(-rx / 2.0, -ry / 2.0, rx, ry))
        if dur >= 2.0:
            # Внутренний просвет у половинной и целой ноты
            p.setBrush(QColor("#F8FAFC") if not is_cur else QColor("#E0F2FE"))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(-rx * 0.28, -ry * 0.26, rx * 0.56, ry * 0.52))
        p.restore()

        # Штиль (для всех нот короче целой, т.е. dur < 4.0)
        if dur < 3.8:
            stem_h = 30.0 if dual else 40.0
            sx = nx + (rx * 0.44) if stem_up else nx - (rx * 0.44)
            sy1 = ny
            sy2 = ny - stem_h if stem_up else ny + stem_h
            p.setPen(QPen(col_pen, 1.8))
            p.drawLine(int(sx), int(sy1), int(sx), int(sy2))

            # Флажки для восьмых (dur <= 0.6) и шестнадцатых (dur <= 0.3)
            if dur <= 0.65:
                flags_cnt = 2 if dur <= 0.35 else 1
                for fl in range(flags_cnt):
                    fy = sy2 + (fl * 6.5 if stem_up else -fl * 6.5)
                    fp = QPainterPath()
                    fp.moveTo(sx, fy)
                    if stem_up:
                        fp.cubicTo(sx + 11.0, fy + 4.0, sx + 12.0, fy + 13.0, sx + 5.0, fy + 19.0)
                    else:
                        fp.cubicTo(sx + 11.0, fy - 4.0, sx + 12.0, fy - 13.0, sx + 5.0, fy - 19.0)
                    p.setPen(QPen(col_pen, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawPath(fp)
        p.restore()

    def _draw_auto_staff(self, p: QPainter):
        w = self.width()
        h = self.height()
        steps = getattr(getattr(self, "panel", self.parent()), "steps", getattr(self, "lesson_steps", list()))
        cur_idx = getattr(getattr(self, "panel", self.parent()), "step_idx", getattr(self, "cur_step_idx", 0))
        flat = list((n for st in steps for n in (st.get("notes", st) if isinstance(st, dict) else (st if isinstance(st, (list, tuple)) else (st,)))))
        wrong_all = list((st.get("wrong_note") for st in steps if isinstance(st, dict) and st.get("wrong_note") is not None))
        all_check = flat + wrong_all
        has_bass = any(n < 60 for n in all_check)
        has_treble = any(n >= 60 for n in all_check)
        dual = has_bass and has_treble

        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        p.drawText(18, 22, tr(f"Нотный стан урока (шаг {min(cur_idx + 1, max(1, len(steps)))} из {len(steps)}):"))
        if not steps:
            return

        x0, x1 = 26, w - 24
        cursor_x = 114
        semi_map = {0:0, 1:0, 2:1, 3:1, 4:2, 5:3, 6:3, 7:4, 8:4, 9:5, 10:5, 11:6}
        sharps_set = {1, 3, 6, 8, 10}
        def note_dia(m):
            return ((int(m) // 12) - 1) * 7 + semi_map.get(int(m) % 12, 0)

        if dual:
            st_t = max(9, min(15, int((h - 76) // 12.2))); gap_b = max(8, int(st_t * 0.9)); yt = max(56, int((h - (st_t * 10 + gap_b)) // 2) + 6)
            st_b = st_t; yb = yt + st_t * 6 + gap_b
            p.setPen(QPen(QColor("#475569"), 1.2))
            for i in range(5):
                p.drawLine(x0, yt + i * st_t, x1, yt + i * st_t)
                p.drawLine(x0, yb + i * st_b, x1, yb + i * st_b)
            p.drawLine(x0, yt, x0, yb + 4 * st_b)
            self._draw_brace(p, x0 - 7, yt, yb + 4 * st_b)
            self._draw_treble_clef(p, 46, yt + 3 * st_t, st_t)
            self._draw_bass_clef(p, 46, yb + 1 * st_b, st_b)
        else:
            is_bass = has_bass and not has_treble
            st_t = max(14, min(24, int((h - 86) // 6.5))); yt = max(68, int((h - st_t * 4) // 2) + 8)
            yb, st_b = yt, st_t
            p.setPen(QPen(QColor("#475569"), 1.4))
            for i in range(5):
                p.drawLine(x0, yt + i * st_t, x1, yt + i * st_t)
            self._draw_bass_clef(p, 48, yt + 1 * st_t, st_t) if is_bass else self._draw_treble_clef(p, 48, yt + 3 * st_t, st_t)

        count_vis = max(2, int((w - cursor_x - 42) // 56))
        eff_idx = min(cur_idx, max(0, len(steps) - 1))
        start_idx = max(0, min(eff_idx - 1, len(steps) - count_vis))
        dx = min(68, max(56, int((w - cursor_x - 36) // max(1, min(count_vis, len(steps) - start_idx)))))
        active_x = cursor_x + max(0, (eff_idx - start_idx)) * dx
        p.setPen(QPen(QColor("#16A34A") if cur_idx >= len(steps) else QColor("#0284C7"), 2, Qt.PenStyle.DashLine))
        p.drawLine(active_x, 34, active_x, h - 34)
        visible = steps[start_idx:start_idx + count_vis]
        beat_acc = 0.0
        for i, st in enumerate(visible):
            real_idx = start_idx + i
            nx = cursor_x + i * dx
            is_cur = (real_idx == cur_idx)
            is_solved = isinstance(st, dict) and st.get("solved", False)
            wrong_n = st.get("wrong_note", None) if isinstance(st, dict) else None

            if isinstance(st, dict) and st.get("hidden_upper"):
                for m in st.get("left", list()):
                    use_b = (m < 60) if dual else (has_bass and not has_treble)
                    y_base = yb if use_b else yt
                    step_px = st_b if use_b else st_t
                    diff = (26 if use_b else 38) - note_dia(m)
                    ny = y_base + diff * (step_px / 2.0)
                    self._draw_single_note(p, nx, ny, dur, diff > 4, is_cur, dual, is_solved)
                qp = QPainterPath()
                qp.addText(0, 0, QFont("Segoe UI", 20, QFont.Weight.Bold), "?")
                qbr = qp.boundingRect()
                p.save()
                p.translate(nx - qbr.width() / 2.0 - qbr.left(), yt + 2 * st_t + qbr.height() / 2.0)
                p.fillPath(qp, QColor("#0284C7") if is_cur else QColor("#94A3B8"))
                p.restore()
                continue
            if isinstance(st, dict) and st.get("hidden"):
                qp = QPainterPath()
                qp.addText(0, 0, QFont("Segoe UI", 22, QFont.Weight.Bold), "?")
                qbr = qp.boundingRect()
                p.save()
                p.translate(nx - qbr.width() / 2.0 - qbr.left(), yt + 2 * st_t + qbr.height() / 2.0)
                p.fillPath(qp, QColor("#0284C7") if is_cur else QColor("#94A3B8"))
                p.restore()
                if wrong_n is not None:
                    use_b = (wrong_n < 60) if dual else (has_bass and not has_treble)
                    yb_w = yb if use_b else yt
                    sp_w = st_b if use_b else st_t
                    df_w = (26 if use_b else 38) - note_dia(wrong_n)
                    ny_w = yb_w + df_w * (sp_w / 2.0)
                    p.setBrush(QColor("#DC2626"))
                    p.setPen(QPen(QColor("#991B1B"), 1.6))
                    p.drawEllipse(QRectF(nx - 9.0, ny_w - 6.0, 18.0, 12.0))
                continue
            if isinstance(st, dict):
                ns = list(st.get("notes", list()))
                dur = float(st.get("dur", 1.0))
            else:
                ns = list(st) if isinstance(st, (list, tuple)) else list((st,))
                dur = 2.0 if (real_idx == len(steps) - 1) else 1.0
            for m in ns:
                use_bass = (m < 60) if dual else (has_bass and not has_treble)
                y_base = yb if use_bass else yt
                step_px = st_b if use_bass else st_t
                ref_top = 26 if use_bass else 38
                diff = ref_top - note_dia(m)
                ny = y_base + diff * (step_px / 2.0)

                p.setPen(QPen(QColor("#475569"), 1.3))
                if diff >= 10:
                    for d_line in range(10, int(diff) + 1, 2):
                        ly = y_base + d_line * (step_px / 2.0)
                        p.drawLine(nx - 14, int(ly), nx + 14, int(ly))
                elif diff <= -2:
                    for d_line in range(-2, int(diff) - 1, -2):
                        ly = y_base + d_line * (step_px / 2.0)
                        p.drawLine(nx - 14, int(ly), nx + 14, int(ly))

                if (m % 12) in sharps_set:
                    p.setPen(QColor("#0F172A"))
                    p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                    p.drawText(QRectF(nx - 24, ny - 10, 14, 20), Qt.AlignmentFlag.AlignCenter, "#")

                # Классическое правило направления штиля: ниже 3-й линейки (diff > 4) — вверх, на 3-й и выше (diff <= 4) — вниз
                stem_up = (diff > 4)
                self._draw_single_note(p, nx, ny, dur, stem_up, is_cur, dual, is_solved)

            if wrong_n is not None:
                use_b = (wrong_n < 60) if dual else (has_bass and not has_treble)
                yb_w = yb if use_b else yt
                sp_w = st_b if use_b else st_t
                df_w = (26 if use_b else 38) - note_dia(wrong_n)
                ny_w = yb_w + df_w * (sp_w / 2.0)
                p.setBrush(QColor("#DC2626"))
                p.setPen(QPen(QColor("#991B1B"), 1.6))
                p.drawEllipse(QRectF(nx - 9.0, ny_w - 6.0, 18.0, 12.0))
            # Тактовая черта каждые 4 четверти
            beat_acc += dur
            if beat_acc >= 3.99 and i < len(visible) - 1:
                beat_acc = 0.0
                bar_x = nx + dx * 0.52
                p.setPen(QPen(QColor("#64748B"), 1.4))
                p.drawLine(int(bar_x), yt, int(bar_x), (yb + 4 * st_b) if dual else (yt + 4 * st_t))

            wrong_n = getattr(self.parent(), "_solf_wrong_note", None)
            if is_cur and wrong_n is not None:
                use_b = (wrong_n < 60) if dual else (has_bass and not has_treble)
                yb_w = yb if use_b else yt
                sp_w = st_b if use_b else st_t
                rt_w = 26 if use_b else 38
                df_w = rt_w - note_dia(wrong_n)
                ny_w = yb_w + df_w * (sp_w / 2.0)
                p.setBrush(QColor("#DC2626"))
                p.setPen(QPen(QColor("#991B1B"), 1.6))
                p.drawEllipse(QRectF(nx - 9.0, ny_w - 6.0, 18.0, 12.0))
            lbl = tr("+".join(midi_to_name(x) for x in sorted(ns)))
            p.setPen(QColor("#0369A1") if is_cur else QColor("#475569"))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold if is_cur else QFont.Weight.Normal))
            p.drawText(QRectF(nx - 30, h - 30, 60, 28), Qt.AlignmentFlag.AlignCenter, lbl.replace("+", "\n"))

    def _draw_mini_keys(self, p: QPainter, x0: int, y0: int, w_key: int, h_key: int, highlights: dict):
        names = list(("До", "Ре", "Ми", "Фа", "Соль", "Ля", "Си"))
        for i in range(7):
            rx = x0 + i * w_key
            p.setBrush(highlights.get(i, QColor("#FFFFFF")))
            p.setPen(QPen(QColor("#64748B"), 1.2))
            p.drawRect(rx, y0, w_key, h_key)
            p.setPen(QColor("#0F172A"))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold if i in highlights else QFont.Weight.Normal))
            p.drawText(QRectF(rx, y0 + h_key - 22, w_key, 20), Qt.AlignmentFlag.AlignCenter, tr(names[i]))
        blacks = list((0, 1, 3, 4, 5))
        bw, bh = int(w_key * 0.58), int(h_key * 0.56)
        p.setBrush(QColor("#1E293B"))
        p.setPen(Qt.PenStyle.NoPen)
        for b in blacks:
            p.drawRoundedRect(x0 + (b + 1) * w_key - bw // 2, y0, bw, bh, 3, 3)

    def _draw_staff_base(self, p: QPainter, title: str, clef_symbol: str):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(16, 22, title)
        x0, x1, y_top, step = 24, 416, 52, 22
        p.setPen(QPen(QColor("#475569"), 1.4))
        for i in range(5):
            y = y_top + i * step
            p.drawLine(x0, y, x1, y)
        p.setPen(QColor("#0F172A"))
        p.setFont(QFont("Segoe UI Symbol", 42))
        p.drawText(QRectF(20, y_top - 10, 60, 100), Qt.AlignmentFlag.AlignCenter, clef_symbol)
        return y_top, step

    def _draw_note_head(self, p: QPainter, x: int, y: float, label: str, color: str):
        p.setBrush(QColor(color))
        p.setPen(QPen(QColor("#0F172A"), 1.5))
        p.drawEllipse(QRectF(x - 11, y - 8, 22, 16))
        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        p.drawText(QRectF(x - 24, 152, 48, 22), Qt.AlignmentFlag.AlignCenter, label)

    def _draw_staff_lines(self, p: QPainter):
        y_top, step = self._draw_staff_base(p, tr("Ноты на линейках (снизу вверх):"), "\U0001D11E")
        # 5-я (верх) = y_top, 4-я = y_top+step, 3-я = +2*step, 2-я = +3*step, 1-я = +4*step
        items = list((
            (115, y_top + 4 * step, "Ми1", "#BAE6FD"),
            (185, y_top + 3 * step, "Соль1", "#BBF7D0"),
            (255, y_top + 2 * step, "Си1", "#FDE68A"),
            (325, y_top + 1 * step, "Ре2", "#DDD6FE")
        ))
        for x, y, lbl, col in items:
            self._draw_note_head(p, x, y, lbl, col)

    def _draw_staff_spaces(self, p: QPainter):
        y_top, step = self._draw_staff_base(p, tr("Ноты в окошках между линейками:"), "\U0001D11E")
        items = list((
            (115, y_top + 3.5 * step, "Фа1", "#BAE6FD"),
            (185, y_top + 2.5 * step, "Ля1", "#BBF7D0"),
            (255, y_top + 1.5 * step, "До2", "#FDE68A"),
            (325, y_top + 0.5 * step, "Ми2", "#DDD6FE")
        ))
        for x, y, lbl, col in items:
            self._draw_note_head(p, x, y, lbl, col)

    def _draw_staff_bass(self, p: QPainter):
        y_top, step = self._draw_staff_base(p, tr("Басовый ключ (левая рука, малая октава):"), "\U0001D122")
        # В басовом ключе: 2-е окошко = До3 (y_top+2.5*step), 3-я лин = Ре3 (+2*step), 3-е ок = Ми3 (+1.5*step), 4-я лин = Фа3 (+1*step), 4-е ок = Соль3 (+0.5*step)
        items = list((
            (110, y_top + 2.5 * step, "До3", "#FDE68A"),
            (175, y_top + 2.0 * step, "Ре3", "#E2E8F0"),
            (240, y_top + 1.5 * step, "Ми3", "#BAE6FD"),
            (305, y_top + 1.0 * step, "Фа3", "#BBF7D0"),
            (370, y_top + 0.5 * step, "Соль3", "#DDD6FE")
        ))
        for x, y, lbl, col in items:
            self._draw_note_head(p, x, y, lbl, col)

    def _draw_hand_and_c(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(14, 20, tr("1. Округлая кисть"))
        p.setBrush(QColor("#FEE2E2"))
        p.setPen(QPen(QColor("#EF4444"), 1.5))
        p.drawEllipse(54, 92, 52, 46)
        path = QPainterPath()
        path.moveTo(22, 95)
        path.quadTo(78, 42, 132, 138)
        p.setPen(QPen(QColor("#0284C7"), 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)
        p.setPen(QColor("#475569"))
        p.setFont(QFont("Segoe UI", 8))
        p.drawText(16, 175, tr("Пальцы полусогнуты, кисть мягкая"))
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(185, 20, tr("2. До — слева от 2 черных"))
        self._draw_mini_keys(p, 185, 36, 33, 135, {0: QColor("#BAE6FD")})

    def _draw_landmarks(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(18, 22, tr("Три ноты-маяка (ориентиры в центре):"))
        names = list(("Фа", "Соль", "Ля", "Си", "До1", "Ре", "Ми", "Фа", "Соль1"))
        hl = {0: QColor("#FDE68A"), 4: QColor("#BAE6FD"), 8: QColor("#BBF7D0")}
        x0, y0, wk, hk = 22, 38, 44, 125
        for i in range(9):
            rx = x0 + i * wk
            p.setBrush(hl.get(i, QColor("#FFFFFF")))
            p.setPen(QPen(QColor("#64748B"), 1.2))
            p.drawRect(rx, y0, wk, hk)
            p.setPen(QColor("#0F172A"))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold if i in hl else QFont.Weight.Normal))
            p.drawText(QRectF(rx, y0 + hk - 24, wk, 20), Qt.AlignmentFlag.AlignCenter, tr(names[i]))
        for b in list((0, 1, 2, 4, 5, 7)):
            p.setBrush(QColor("#1E293B"))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(x0 + (b + 1) * wk - 12, y0, 24, 70, 3, 3)

    def _draw_steps_skips(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(18, 22, tr("Шаг (соседняя) и Скачок (через одну):"))
        self._draw_mini_keys(p, 20, 62, 36, 115, {0: QColor("#BAE6FD"), 1: QColor("#DDD6FE"), 2: QColor("#BBF7D0")})
        p.setPen(QPen(QColor("#7C3AED"), 2.5))
        p.drawArc(38, 42, 36, 26, 0, 180 * 16)
        p.setPen(QPen(QColor("#16A34A"), 2.5))
        p.drawArc(38, 32, 72, 36, 0, 180 * 16)
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.setPen(QColor("#7C3AED"))
        p.drawText(288, 92, "• Шаг: До → Ре")
        p.setPen(QColor("#16A34A"))
        p.drawText(288, 125, "• Скачок: До → Ми")

    def _draw_fingers_legato(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(18, 22, tr("Номера пальцев правой руки (1–5):"))
        for i, txt in enumerate(list(("1\nДо", "2\nРе", "3\nМи", "4\nФа", "5\nСоль"))):
            cx = 26 + i * 80
            p.setBrush(QColor("#E0F2FE"))
            p.setPen(QPen(QColor("#0284C7"), 1.8))
            p.drawRoundedRect(cx, 38, 66, 90, 14, 14)
            p.setPen(QColor("#0F172A"))
            p.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            p.drawText(QRectF(cx, 44, 66, 78), Qt.AlignmentFlag.AlignCenter, txt)
        p.setPen(QPen(QColor("#16A34A"), 3))
        p.drawArc(56, 132, 328, 30, 180 * 16, 180 * 16)
        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        p.drawText(QRectF(0, 166, 440, 22), Qt.AlignmentFlag.AlignCenter, tr("Плавный переход без разрыва (Легато)"))

    def _draw_two_hands(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(18, 22, "Распределение рук на клавиатуре:")
        p.setBrush(QColor("#FEF3C7"))
        p.setPen(QPen(QColor("#D97706"), 1.8))
        p.drawRoundedRect(20, 42, 190, 130, 12, 12)
        p.setPen(QColor("#92400E"))
        p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        p.drawText(QRectF(20, 52, 190, 110), Qt.AlignmentFlag.AlignCenter, "ЛЕВАЯ РУКА\nДержит мягкий бас\n(нота До3)")
        p.setBrush(QColor("#DCFCE7"))
        p.setPen(QPen(QColor("#16A34A"), 1.8))
        p.drawRoundedRect(228, 42, 192, 130, 12, 12)
        p.setPen(QColor("#166534"))
        p.drawText(QRectF(228, 52, 192, 110), Qt.AlignmentFlag.AlignCenter, "ПРАВАЯ РУКА\nВедет главную\nмелодию (Ми–Соль)")
    def _draw_sharps_flats(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(16, 22, "Диез (#) — полтона вправо (вверх):")
        self._draw_mini_keys(p, 20, 42, 36, 125, {3: QColor("#E0F2FE")})
        # Выделяем Фа# (черная клавиша индекс 3)
        p.setBrush(QColor("#F59E0B"))
        p.setPen(QPen(QColor("#B45309"), 1.5))
        p.drawRoundedRect(20 + 4 * 36 - 10, 42, 20, 70, 3, 3)
        p.setPen(QColor("#0F172A"))
        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        p.drawText(290, 85, "Фа → Фа# (черная)")
        p.drawText(290, 112, "Соль → Соль# (черная)")

    def _draw_scale_thumb(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(16, 22, "Гамма До-мажор (подкладывание 1-го пальца):")
        f1 = list(("1\nДо", "2\nРе", "3\nМи"))
        f2 = list(("1!\nФа", "2\nСоль", "3\nЛя", "4\nСи", "5\nДо2"))
        for i, t in enumerate(f1):
            cx = 16 + i * 48
            p.setBrush(QColor("#E0F2FE"))
            p.setPen(QPen(QColor("#0284C7"), 1.5))
            p.drawRoundedRect(cx, 44, 42, 85, 10, 10)
            p.setPen(QColor("#0F172A"))
            p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            p.drawText(QRectF(cx, 48, 42, 76), Qt.AlignmentFlag.AlignCenter, t)
        for i, t in enumerate(f2):
            cx = 178 + i * 48
            p.setBrush(QColor("#FEF3C7") if i == 0 else QColor("#DCFCE7"))
            p.setPen(QPen(QColor("#D97706") if i == 0 else QColor("#16A34A"), 1.5))
            p.drawRoundedRect(cx, 44, 42, 85, 10, 10)
            p.setPen(QColor("#0F172A"))
            p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            p.drawText(QRectF(cx, 48, 42, 76), Qt.AlignmentFlag.AlignCenter, t)
        p.setPen(QColor("#B45309"))
        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        p.drawText(QRectF(0, 148, 440, 24), Qt.AlignmentFlag.AlignCenter, "После 3-го пальца (Ми) мягко подведите 1-й палец под ладонь на Фа!")

    def _draw_chords(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(16, 22, "Трезвучие (3 ноты через одну клавишу):")
        self._draw_mini_keys(p, 20, 42, 36, 125, {0: QColor("#BAE6FD"), 2: QColor("#BAE6FD"), 4: QColor("#BAE6FD")})
        p.setPen(QColor("#0F172A"))
        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        p.drawText(288, 82, "До-мажор (C):")
        p.drawText(288, 104, "До + Ми + Соль")
        p.drawText(288, 132, "Пальцы: 1 – 3 – 5")

    def _draw_two_hands_elise(self, p: QPainter):
        p.setPen(QColor("#0369A1"))
        p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        p.drawText(18, 22, "Распределение рук в «К Элизе»:")
        p.setBrush(QColor("#FEF3C7"))
        p.setPen(QPen(QColor("#D97706"), 1.8))
        p.drawRoundedRect(20, 42, 190, 130, 12, 12)
        p.setPen(QColor("#92400E"))
        p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        p.drawText(QRectF(20, 52, 190, 110), Qt.AlignmentFlag.AlignCenter, "ЛЕВАЯ РУКА\nБасовая опора\n(нота Ля2)")
        p.setBrush(QColor("#DCFCE7"))
        p.setPen(QPen(QColor("#16A34A"), 1.8))
        p.drawRoundedRect(228, 42, 192, 130, 12, 12)
        p.setPen(QColor("#166534"))
        p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        p.drawText(QRectF(228, 52, 192, 110), Qt.AlignmentFlag.AlignCenter, "ПРАВАЯ РУКА\nГлавная тема\n(Ми2 – Ре#2 – Ля1)")

class AcademyPanel(QFrame):
    def __init__(self, main_win: QMainWindow):
        super().__init__(main_win)
        self.win = main_win
        import v3_music_school
        v3_music_school.attach_music_school(main_win)
        self.settings = QSettings("NowPiano", "NowPianoV3")
        self.completed = set(json.loads(self.settings.value("academy/completed", "[]")))
        self.grade_idx = 0
        self.quarter_idx = 0
        self.lesson_idx = 0
        self.step_idx = 0
        self.current_step_remaining = set()
        self.errors = 0

        self.setObjectName("AcademyPanel")
        self.setStyleSheet("#AcademyPanel{background:#FFF;border:2px solid #007AFF;border-radius:12px;margin:8px 12px;} QLabel{color:#1C1C1E;background:transparent;}")
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 12, 14, 12)
        root.setSpacing(10)

        top_bar = QHBoxLayout()
        self.badge_lbl = QLabel(tr("🎓 1–10 классы")); badge = self.badge_lbl
        badge.setStyleSheet("background:#007AFF;color:#FFF;font-weight:700;padding:5px 10px;border-radius:8px;")
        top_bar.addWidget(badge)

        self.grade_combo = QComboBox()
        self.grade_combo.setMinimumWidth(220)
        self.grade_combo.currentIndexChanged.connect(self.select_grade)
        top_bar.addWidget(self.grade_combo)

        self.quarter_combo = QComboBox()
        self.quarter_combo.setMinimumWidth(210)
        self.quarter_combo.currentIndexChanged.connect(self.select_quarter)
        top_bar.addWidget(self.quarter_combo)

        self.lesson_combo = QComboBox()
        self.lesson_combo.setMinimumWidth(240)
        self.lesson_combo.currentIndexChanged.connect(self.load_lesson)
        top_bar.addWidget(self.lesson_combo, stretch=1)

        btn_prev = QPushButton("◀")
        btn_prev.clicked.connect(self.prev_lesson)
        top_bar.addWidget(btn_prev)

        btn_next = QPushButton("▶")
        btn_next.clicked.connect(self.next_lesson)
        top_bar.addWidget(btn_next)

        btn_close = QPushButton("✕")
        btn_close.setStyleSheet("background:#FFE5E5;color:#D70015;border-color:#FFB3B3;")
        btn_close.clicked.connect(self.deactivate)
        top_bar.addWidget(btn_close)
        root.addLayout(top_bar)

        mid_row = QHBoxLayout()
        mid_row.setSpacing(12)

        left_col_box = QFrame()
        left_col_box.setMinimumWidth(360)
        left_col_box.setMaximumWidth(430)
        left_col_box.setStyleSheet("background:#F2F2F7;border:1px solid #CBD5E1;border-radius:10px;")
        left_col = QVBoxLayout(left_col_box)
        left_col.setContentsMargins(10, 8, 10, 8)
        left_col.setSpacing(6)

        self.lbl_theory = QLabel()
        self.lbl_theory.setWordWrap(True)
        self.lbl_theory.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.lbl_theory.setStyleSheet("background:transparent;padding:2px 4px;border:none;font-size:12px;color:#0F172A;")
        left_col.addWidget(self.lbl_theory, stretch=1)

        sep_line = QFrame()
        sep_line.setFrameShape(QFrame.Shape.HLine)
        sep_line.setStyleSheet("background:#CBD5E1;max-height:1px;border:none;")
        left_col.addWidget(sep_line)

        task_row = QVBoxLayout()
        task_row.setSpacing(6)
        self.lbl_task = QLabel()
        self.lbl_task.setWordWrap(True)
        self.lbl_task.setStyleSheet("font-size:14px;font-weight:600;color:#0F172A;border:none;")
        task_row.addWidget(self.lbl_task, stretch=1)

        self.btn_metro = QPushButton(tr("Метроном"))
        self.btn_metro.setCheckable(True)
        self.btn_metro.setStyleSheet("QPushButton{background:#F1F5F9;color:#334155;border:1px solid #CBD5E1;padding:6px 10px;} QPushButton:checked{background:#0284C7;color:#FFF;border-color:#0284C7;}")
        self.btn_metro.toggled.connect(self.toggle_metronome)
        task_row.addWidget(self.btn_metro)

        self.bpm_spin = QSpinBox()
        self.bpm_spin.setRange(40, 200)
        self.bpm_spin.setValue(75)
        self.bpm_spin.setSuffix(" BPM")
        self.bpm_spin.setFixedWidth(92); self.bpm_spin.setKeyboardTracking(True)
        self.bpm_spin.valueChanged.connect(self._on_bpm_changed)
        task_row.addWidget(self.bpm_spin)

        self.metro_led = QLabel("●")
        self.metro_led.setFixedWidth(18)
        self.metro_led.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.metro_led.setStyleSheet("color:#CBD5E1;font-size:16px;border:none;")
        task_row.addWidget(self.metro_led)

        self.metro_led.hide()
        demo_btns_row = QHBoxLayout(); demo_btns_row.setSpacing(8)
        self.btn_listen = QPushButton(tr("🔊 Послушать пример")); btn_listen = self.btn_listen
        btn_listen.setFixedHeight(30); btn_listen.setStyleSheet("QPushButton{background:#EFF6FF;color:#1D4ED8;border:1px solid #93C5FD;border-radius:8px;padding:4px 10px;font-weight:700;font-size:12px;} QPushButton:hover{background:#DBEAFE;}")
        btn_listen.clicked.connect(self.play_demo); demo_btns_row.addWidget(btn_listen, stretch=3)
        self.btn_retry = QPushButton(tr("🔄 Заново")); btn_retry = self.btn_retry
        btn_retry.setFixedHeight(30); btn_retry.setStyleSheet("QPushButton{background:#F1F5F9;color:#0F172A;border:1px solid #94A3B8;border-radius:8px;padding:4px 10px;font-weight:700;font-size:12px;} QPushButton:hover{background:#E2E8F0;}")
        btn_retry.clicked.connect(self._restart_current_task); demo_btns_row.addWidget(btn_retry, stretch=2)
        task_row.addLayout(demo_btns_row)

        self.lbl_feedback = QLabel(tr("Ожидание ноты..."))
        self.lbl_feedback.setMinimumWidth(140)
        self.lbl_feedback.setMinimumHeight(28)
        self.lbl_feedback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_feedback.setStyleSheet("background:#E0F2FE;color:#0369A1;font-size:14px;font-weight:700;padding:6px 14px;border-radius:8px;border:none;")
        task_row.addWidget(self.lbl_feedback)
        left_col.addLayout(task_row)

        self.progress = QProgressBar()
        self.progress.setFixedHeight(6)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("QProgressBar{background:#E2E8F0;border-radius:6px;border:none;} QProgressBar::chunk{background:#34C759;border-radius:6px;}")
        left_col.addWidget(self.progress)
        mid_row.addWidget(left_col_box, stretch=0)
        self.diagram = LessonDiagram(self)
        self.diagram.setMinimumHeight(210)
        self.diagram.setMaximumHeight(16777215)
        mid_row.addWidget(self.diagram, stretch=1)
        root.addLayout(mid_row, stretch=10)

        self._refresh_grades()
    def _cur_grade(self):
        return tuple(FULL_CURRICULUM)[self.grade_idx]

    def _cur_quarter(self):
        return tuple(self._cur_grade()["quarters"])[self.quarter_idx]

    def _cur_lessons(self):
        return tuple(self._cur_quarter()["lessons"])

    def _refresh_grades(self):
        self.grade_combo.blockSignals(True)
        self.grade_combo.clear()
        for g in FULL_CURRICULUM:
            all_l = list((l for q in g["quarters"] for l in q["lessons"]))
            done = sum(1 for l in all_l if l["id"] in self.completed)
            star = "⭐ " if done == len(all_l) else ""
            self.grade_combo.addItem(tr(f"{star}{g['grade']} класс ({done}/{len(all_l)})"))
        self.grade_combo.setCurrentIndex(self.grade_idx)
        self.grade_combo.blockSignals(False)
        self._refresh_quarters()

    def _refresh_quarters(self):
        self.quarter_combo.blockSignals(True)
        self.quarter_combo.clear()
        for q in self._cur_grade()["quarters"]:
            done = sum(1 for l in q["lessons"] if l["id"] in self.completed)
            self.quarter_combo.addItem(tr(f"{q['name']} ({done}/{len(q['lessons'])})"))
        self.quarter_combo.setCurrentIndex(self.quarter_idx)
        self.quarter_combo.blockSignals(False)
        self._refresh_lessons()

    def _refresh_lessons(self):
        self.lesson_combo.blockSignals(True)
        self.lesson_combo.clear()
        for l in self._cur_lessons():
            mark = "✅ " if l["id"] in self.completed else "📘 "
            self.lesson_combo.addItem(tr(f"{mark}{l['title']}"))
        self.lesson_combo.setCurrentIndex(self.lesson_idx)
        self.lesson_combo.blockSignals(False)

    def select_grade(self, g_idx: int):
        if 0 <= g_idx < len(FULL_CURRICULUM):
            self.grade_idx = g_idx
            self.quarter_idx = 0
            self.lesson_idx = 0
            self._refresh_quarters()
            self.load_lesson(0)

    def select_quarter(self, q_idx: int):
        if 0 <= q_idx < 4:
            self.quarter_idx = q_idx
            self.lesson_idx = 0
            self._refresh_lessons()
            self.load_lesson(0)

    def prev_lesson(self):
        if self.lesson_idx > 0:
            self.lesson_combo.setCurrentIndex(self.lesson_idx - 1)
        elif self.quarter_idx > 0:
            self.quarter_combo.setCurrentIndex(self.quarter_idx - 1)
            self.lesson_combo.setCurrentIndex(8)
        elif self.grade_idx > 0:
            self.grade_combo.setCurrentIndex(self.grade_idx - 1)
            self.quarter_combo.setCurrentIndex(3)
            self.lesson_combo.setCurrentIndex(8)

    def next_lesson(self):
        if self.lesson_idx < len(self._cur_lessons()) - 1:
            self.lesson_combo.setCurrentIndex(self.lesson_idx + 1)
        elif self.quarter_idx < 3:
            self.quarter_combo.setCurrentIndex(self.quarter_idx + 1)
        elif self.grade_idx < len(FULL_CURRICULUM) - 1:
            self.grade_combo.setCurrentIndex(self.grade_idx + 1)

    def toggle_metronome(self, active: bool):
        import threading, time
        if active:
            self._metro_running = True
            self._metro_beat = 0
            def _worker():
                next_t = time.perf_counter()
                while getattr(self, "_metro_running", False):
                    bpm = max(40, int(self.bpm_spin.value()))
                    step = 60.0 / bpm
                    is_acc = (self._metro_beat % 2 == 0)
                    self._metro_beat += 1
                    if winsound is not None:
                        winsound.PlaySound(_METRO_HI_PATH if is_acc else _METRO_LO_PATH, winsound.SND_FILENAME | winsound.SND_ASYNC)
                    col = "#EF4444" if is_acc else "#38BDF8"
                    self._metro_flash_col = col
                    next_t += step
                    sleep_s = next_t - time.perf_counter()
                    if sleep_s > 0:
                        time.sleep(sleep_s)
                    else:
                        next_t = time.perf_counter()
            threading.Thread(target=_worker, daemon=True).start()
        else:
            self._metro_running = False
            self.metro_led.setStyleSheet("color:#CBD5E1;font-size:16px;border:none;")

    def _on_bpm_changed(self, val: int):
        pass

    def _on_metro_tick(self):
        pass

    def stop_demo(self, refresh_step: bool = True):
        for t in getattr(self, "_demo_timers", list()):
            try:
                t.stop()
                t.deleteLater()
            except Exception:
                pass
        self._demo_timers = list()
        audio = getattr(self.win, "audio", None)
        if audio:
            # Снимаем правую педаль (CC 64 = 0)
            synth = getattr(audio, "fs", getattr(audio, "synth", None))
            if synth and hasattr(synth, "cc"):
                try:
                    synth.cc(0, 64, 0)
                except Exception:
                    pass
            if hasattr(audio, "note_off"):
                for n in getattr(self, "_demo_active_notes", set()):
                    try:
                        audio.note_off(n)
                    except Exception:
                        pass
        self._demo_active_notes = set()
        if hasattr(self, "btn_listen"):
            self.btn_listen.setText(tr("🔊 Послушать пример"))
        if refresh_step and self.isVisible() and self.step_idx < len(getattr(self, "steps", list())): self._prepare_step()

    def play_demo(self):
        import math
        if getattr(self, "_demo_timers", list()):
            self.stop_demo(False)
            return
        audio = getattr(self.win, "audio", None)
        kb = getattr(self.win, "keyboard", None)
        if not audio or not hasattr(audio, "note_on"):
            return
        self.stop_demo(False)
        if hasattr(self, "btn_listen"):
            self.btn_listen.setText(tr("⏹ Остановить"))

        total = len(getattr(self, "steps", list()))
        all_notes = list((dict(st) for st in self.steps if st.get("notes")))
        base_ms = 60000.0 / max(40, int(self.bpm_spin.value()))
        cur_time_ms = 0.0

        for idx, step in enumerate(self.steps):
            notes = sorted(list(step.get("notes", list())))
            dur = float(step.get("dur", 1.0))
            step_ms = base_ms * max(0.35, min(2.5, dur))
            # Легато-нахлест 115%, чтобы ноты плавно перетекали друг в друга без обрывов
            hold_ms = step_ms * (1.18 if idx < total - 1 else 1.45)

            r_notes = set(step.get("right", list()))
            l_notes = set(step.get("left", list()))
            has_new_bass = any(n < 56 for n in notes)

            t_on = QTimer(self)
            t_on.setSingleShot(True)

            def _on(ns=notes, rn=r_notes, ln=l_notes, s_i=idx, bass=has_new_bass, last=(idx == total - 1), h_ms=hold_ms):
                synth = getattr(audio, "fs", getattr(audio, "synth", None))
                if synth and hasattr(synth, "cc") and bass:
                    try:
                        # Мягкая смена правой педали на новом басу
                        synth.cc(0, 64, 0)
                        synth.cc(0, 64, 110)
                    except Exception:
                        pass

                # Живая динамика фразы: плавная волна громкости + выделение верхнего голоса мелодии
                phrase_wave = int(8 * math.sin((s_i / max(1, total - 1)) * math.pi))
                top_note = max(ns) if ns else 0
                for n in ns:
                    if n == top_note and len(ns) > 1:
                        vel = 84 + phrase_wave
                    elif n < 56:
                        vel = 74 + (phrase_wave // 2)
                    else:
                        vel = 62 + (phrase_wave // 2)
                    audio.note_on(n, max(45, min(105, vel)))
                    self._demo_active_notes.add(n)

                vis_ns = [n for n in ns]
                if isinstance(self.steps[s_i], dict) and self.steps[s_i].get("hidden"):
                    vis_ns = []
                elif isinstance(self.steps[s_i], dict) and self.steps[s_i].get("hidden_upper"):
                    vis_ns = list(self.steps[s_i].get("left", []))
                if kb and hasattr(kb, "set_active_notes"):
                    kb.set_active_notes(set(vis_ns), set(vis_ns) & rn, set(vis_ns) & ln)
                if hasattr(self.diagram, "set_step_notes"):
                    self.diagram.set_step_notes(all_notes, vis_ns, s_i)
                if last:
                    QTimer.singleShot(int(h_ms) + 120, lambda: self.stop_demo(False))

            t_on.timeout.connect(_on)
            t_on.start(int(cur_time_ms))
            self._demo_timers.append(t_on)

            t_off = QTimer(self)
            t_off.setSingleShot(True)
            def _off(ns=notes):
                if hasattr(audio, "note_off"):
                    for n in ns:
                        audio.note_off(n)
                        self._demo_active_notes.discard(n)
            t_off.timeout.connect(_off)
            t_off.start(int(cur_time_ms + hold_ms))
            self._demo_timers.append(t_off)

            cur_time_ms += step_ms

    def _set_score_area_visible(self, visible: bool):
        cw = self.win.centralWidget()
        if not cw or not cw.layout():
            return
        if not visible:
            # Запоминаем ТОЛЬКО те виджеты, которые были реально видимы до входа в обучение
            self._saved_visible_widgets = list()
            for i in range(cw.layout().count()):
                w = cw.layout().itemAt(i).widget()
                if w is not None and w is not self and w is not getattr(self.win, "keyboard", None):
                    if w.isVisible():
                        self._saved_visible_widgets.append(w)
                        w.setVisible(False)
        else:
            # Возвращаем видимость СТРОГО только тем виджетам, которые были видимы раньше
            for w in getattr(self, "_saved_visible_widgets", list()):
                try:
                    w.setVisible(True)
                except Exception:
                    pass
            self._saved_visible_widgets = list()
        cw.update()

    def deactivate(self):
        self.stop_demo()
        if hasattr(self, "btn_metro"):
            self.btn_metro.setChecked(False)
        self._metro_running = False
        self.hide()
        self._set_score_area_visible(True)
        kb = getattr(self.win, "keyboard", None)
        if kb and hasattr(kb, "set_active_notes"):
            kb.set_active_notes(set(), set(), set())
        act = getattr(self.win, "_academy_action", None)
        if act and act.isChecked():
            act.blockSignals(True)
            act.setChecked(False)
            act.blockSignals(False)

    def activate(self):
        _sd = getattr(self.win, '_v3_school_dlg', None)
        if _sd is not None: _sd.hide()
        self._ensure_solf_ui()
        if self.win.width() < 1180 or self.win.height() < 780:
            self.win.resize(1340, 830)
        self._set_score_area_visible(False)
        self.show()
        self._refresh_grades()
        self.load_lesson(self.lesson_idx)

    def _ensure_solf_ui(self):
        if hasattr(self, "mode_switch"):
            return
        self.mode_switch = QComboBox()
        self.mode_switch.addItems(list((str_solf("mode_spec"), str_solf("mode_solf"))))
        self.mode_switch.setFixedWidth(145)
        self.mode_switch.currentIndexChanged.connect(self._on_subject_changed)

        self.solf_ex_combo = QComboBox()
        self.solf_ex_combo.addItems(list((str_solf("ex_dictation"), str_solf("ex_intervals"), str_solf("ex_chords"), str_solf("ex_degrees"))))
        self.solf_ex_combo.setFixedWidth(210)
        self.solf_ex_combo.hide()
        self.solf_ex_combo.currentIndexChanged.connect(self._start_solfeggio_task)

        self.btn_solf_new = QPushButton(str_solf("btn_new"))
        self.btn_solf_new.setFixedWidth(130)
        self.btn_solf_new.hide()
        self.btn_solf_new.clicked.connect(self._start_solfeggio_task)

        # Находим именно горизонтальный QHBoxLayout верхней панели, где лежит self.grade_combo
        target_hbox = None
        for lay in self.findChildren(QHBoxLayout):
            if lay.indexOf(self.grade_combo) >= 0:
                target_hbox = lay
                break
        if target_hbox is not None:
            idx = target_hbox.indexOf(self.grade_combo) + 1
            target_hbox.insertWidget(idx, self.mode_switch)
            target_hbox.insertWidget(idx + 1, self.solf_ex_combo)
            target_hbox.insertWidget(idx + 2, self.btn_solf_new)
            # Делаем списки четверти и урока компактными по ширине, чтобы всё умещалось в 1 строку
            self.quarter_combo.setMaximumWidth(210)
            self.lesson_combo.setMaximumWidth(250)

    def _on_subject_changed(self, idx: int):
        is_solf = (idx == 1)
        self.quarter_combo.setVisible(not is_solf)
        self.lesson_combo.setVisible(not is_solf)
        self.solf_ex_combo.setVisible(is_solf)
        self.btn_solf_new.setVisible(is_solf)
        if is_solf:
            self._start_solfeggio_task()
        else:
            self.load_lesson(self.lesson_idx)

    def _start_solfeggio_task(self):
        self.stop_demo(False)
        grade = self.grade_idx + 1
        ex_idx = self.solf_ex_combo.currentIndex()
        task = generate_solfeggio_task(grade, ex_idx)
        self.steps = task.get("steps")
        self.step_idx = 0
        self.errors = 0
        self.max_vel = 127
        self._solf_wrong_note = None
        self._solf_answer_label = task.get("answer_label", "")
        if hasattr(self.diagram, "set_diagram"):
            self.diagram.set_diagram("auto_staff", self.steps)
        self.diagram.mode = "auto_staff"
        self.diagram.lesson_steps = self.steps
        self.diagram.cur_step_idx = 0
        self.lbl_theory.setText(f"<b>{task.get('title')}</b><br><br>{task.get('desc')}")
        self.lbl_task.setText(f"🎵 {task.get('desc')}")
        self.diagram.update()
        self._prepare_solf_step()
        QTimer.singleShot(300, self.play_demo)

    def _prepare_solf_step(self):
        self.progress.setMaximum(max(1, len(self.steps)))
        self.progress.setValue(min(self.step_idx, len(self.steps)))
        if self.step_idx >= len(self.steps):
            for st in self.steps:
                if isinstance(st, dict):
                    st["hidden"] = False
                    st["hidden_upper"] = False
                    st["solved"] = True
            self.diagram.lesson_steps = self.steps
            self.diagram.cur_step_idx = len(self.steps)
            self.diagram.update()
            ans = getattr(self, "_solf_answer_label", "")
            if self.errors == 0:
                base_msg = str_solf("ok_5")
                st_css = "color:#15803D;font-weight:bold;background:#DCFCE7;padding:6px 12px;border-radius:8px;"
            elif self.errors <= 2:
                base_msg = str_solf("ok_4", err=self.errors)
                st_css = "color:#0369A1;font-weight:bold;background:#E0F2FE;padding:6px 12px;border-radius:8px;"
            else:
                base_msg = str_solf("ok_3", err=self.errors)
                st_css = "color:#B45309;font-weight:bold;background:#FEF3C7;padding:6px 12px;border-radius:8px;"
            done_msg = f"{base_msg} [{ans}]" if ans else base_msg
            self.lbl_feedback.setText(done_msg)
            self.lbl_feedback.setStyleSheet(st_css)
            kb = getattr(self.win, "keyboard", None)
            if kb and hasattr(kb, "set_active_notes"):
                kb.set_active_notes(set(), set(), set())
            return

        step = tuple(self.steps)[self.step_idx]
        target_notes = set(step.get("notes", list()))
        self.current_step_remaining = set(target_notes)
        self.diagram.cur_step_idx = self.step_idx
        self.diagram.update()

        kb = getattr(self.win, "keyboard", None)
        if step.get("hidden"):
            vis_notes = set()
            self.lbl_feedback.setText(str_solf("step_ear", cur=self.step_idx + 1, tot=len(self.steps)))
            self.lbl_feedback.setStyleSheet("color:#0369A1;font-weight:bold;background:#E0F2FE;padding:6px 12px;border-radius:8px;")
        elif step.get("hidden_upper"):
            vis_notes = set(step.get("left", list()))
            self.lbl_feedback.setText(str_solf("step_chord"))
            self.lbl_feedback.setStyleSheet("color:#0369A1;font-weight:bold;background:#E0F2FE;padding:6px 12px;border-radius:8px;")
        else:
            vis_notes = set(target_notes)
            names = tr(" + ".join(midi_to_name(n) for n in sorted(vis_notes)))
            self.lbl_feedback.setText(str_solf("step_root", notes=names))
            self.lbl_feedback.setStyleSheet("color:#0369A1;font-weight:bold;background:#E0F2FE;padding:6px 12px;border-radius:8px;")

        if kb and hasattr(kb, "set_active_notes"):
            kb.set_active_notes(vis_notes, vis_notes, set())

    def _restart_current_task(self):
        self.stop_demo()
        self.step_idx = 0
        self.errors = 0
        self._solf_wrong_note = None
        if getattr(self, "mode_switch", None) and self.mode_switch.currentIndex() == 1:
            ex_idx = self.solf_ex_combo.currentIndex()
            for i, st in enumerate(self.steps):
                if isinstance(st, dict):
                    st["solved"] = False; st["wrong_note"] = None
                    if ex_idx in (0, 1, 3):
                        st["hidden"] = (i > 0)
                    elif ex_idx == 2:
                        st["hidden_upper"] = True
            self.diagram.cur_step_idx = 0
            self.diagram.update()
            self._prepare_solf_step()
            QTimer.singleShot(250, self.play_demo)
        else:
            self.load_lesson(self.lesson_idx)

    def load_lesson(self, idx: int):
        if getattr(self, 'mode_switch', None) and self.mode_switch.currentIndex() == 1:
            self._start_solfeggio_task()
            return
        self.stop_demo()
        lessons = self._cur_lessons()
        if not (0 <= idx < len(lessons)):
            return
        self.lesson_idx = idx
        lesson = lessons[idx]
        if lesson["mode"] == "steps_chords":
            self.steps = lesson["steps"]
        else:
            h = lesson.get("hand", "right")
            self.steps = list(({"notes": list((n,)), "dur": 2.0 if idx_n == len(lesson["notes"]) - 1 else 0.5, "right": list((n,)) if h in ("right", "both") else list(), "left": list((n,)) if h == "left" else list()} for idx_n, n in enumerate(lesson["notes"])))
        self.step_idx = 0
        self.errors = 0
        self.diagram.set_mode(lesson.get("diagram", "auto_staff"))
        self.lbl_theory.setText(tr(lesson["theory"]))
        self.lbl_task.setText(tr("🎯 Задание: " + lesson["task_desc"]))
        self.progress.setMaximum(len(getattr(self, "steps", list())))
        self.progress.setValue(0)
        self._prepare_step()

    def _prepare_step(self):
        if getattr(self, 'mode_switch', None) and self.mode_switch.currentIndex() == 1:
            self._prepare_solf_step()
            return
        lessons = self._cur_lessons()
        all_notes = list((tuple(st["notes"])[0] for st in self.steps if st["notes"]))
        if self.step_idx >= len(getattr(self, "steps", list())):
            kb = getattr(self.win, "keyboard", None)
            if kb and hasattr(kb, "set_active_notes"):
                kb.set_active_notes(set(), set(), set())
            self.completed.add(lessons[self.lesson_idx]["id"])
            self.settings.setValue("academy/completed", json.dumps(list(self.completed)))
            self._refresh_grades()
            if hasattr(self.diagram, "set_step_notes"):
                self.diagram.set_step_notes(all_notes, list())
            self.lbl_feedback.setText(tr(f"🎉 Урок пройден! Ошибок: {self.errors}"))
            self.lbl_feedback.setStyleSheet("background:#DCFCE7;color:#15803D;font-size:14px;font-weight:700;padding:6px 14px;border-radius:8px;border:none;")
            return
        step = self.steps[self.step_idx]
        self.current_step_remaining = set(step["notes"])
        if hasattr(self.diagram, "set_step_notes"):
            self.diagram.set_step_notes(all_notes, step["notes"], self.step_idx)
        names = " + ".join(midi_to_name(n) for n in sorted(step["notes"]))
        self.lbl_feedback.setText(tr(f"Нажмите: {names}"))
        self.lbl_feedback.setStyleSheet("background:#E0F2FE;color:#0369A1;font-size:14px;font-weight:700;padding:6px 14px;border-radius:8px;border:none;")
        kb = getattr(self.win, "keyboard", None)
        if kb and hasattr(kb, "set_active_notes"):
            kb.set_active_notes(set(step["notes"]), set(step.get("right", list())), set(step.get("left", list())))

    def handle_note_input(self, note: int, velocity: int = 80):
        if not self.isVisible() or self.step_idx >= len(getattr(self, "steps", list())):
            return
        is_solf = bool(getattr(self, "mode_switch", None) and self.mode_switch.currentIndex() == 1)
        if is_solf:
            max_vel = getattr(self, "max_vel", 127)
        else:
            lessons = self._cur_lessons()
            if not (0 <= self.lesson_idx < len(lessons)):
                return
            lesson = lessons[self.lesson_idx]
            max_vel = lesson.get("max_vel", 127)
        if note in self.current_step_remaining:
            if velocity > max_vel:
                self.lbl_feedback.setText(tr(f"Резко ({midi_to_name(note)})! Сыграйте мягче"))
                self.lbl_feedback.setStyleSheet("background:#FEF3C7;color:#B45309;font-size:14px;font-weight:700;padding:6px 14px;border-radius:8px;border:none;")
                return
            self.current_step_remaining.remove(note)
            if not self.current_step_remaining:
                self.step_idx += 1
                self._solf_wrong_note = None; self.progress.setValue(self.step_idx)
                if 0 <= self.step_idx - 1 < len(self.steps) and isinstance(self.steps[self.step_idx - 1], dict):
                    self.steps[self.step_idx - 1]["hidden"] = False
                    self.steps[self.step_idx - 1]["hidden_upper"] = False
                    self.steps[self.step_idx - 1]["solved"] = True
                self._solf_wrong_note = None
                self.diagram.cur_step_idx = 0
                self.diagram.update()
                self._prepare_step()
        else:
            self.errors += 1
            if getattr(self, "mode_switch", None) and self.mode_switch.currentIndex() == 1:
                if 0 <= self.step_idx < len(self.steps) and isinstance(self.steps[self.step_idx], dict):
                    self.steps[self.step_idx]["wrong_note"] = note
                self.diagram.update()
                t_min = min(self.current_step_remaining) if self.current_step_remaining else note
                arrow = "⬆️ (выше)" if note < t_min else "⬇️ (ниже)"
                self.lbl_feedback.setText(tr(f"Неточно ({midi_to_name(note)}) — попробуйте {arrow}"))
                self.lbl_feedback.setStyleSheet("background:#FEE2E2;color:#B91C1C;font-size:14px;font-weight:700;padding:6px 14px;border-radius:8px;border:none;")
                return
            expected = " + ".join(midi_to_name(n) for n in sorted(self.current_step_remaining))
            self.lbl_feedback.setText(tr(f"Ошибка ({midi_to_name(note)}). Нужно: {expected}"))
            self.lbl_feedback.setStyleSheet("background:#FEE2E2;color:#B91C1C;font-size:14px;font-weight:700;padding:6px 14px;border-radius:8px;border:none;")

def _ensure_academy_menu(win: QMainWindow, panel: AcademyPanel):
    try:
        mb = win.menuBar()
        if not mb:
            return
        cur_menu_title = tr("🎓 Обучение")
        existing_act = None
        for a in list(mb.actions()):
            t = a.text() or ""
            if "🎓" in t and ("Школа" not in t and "Music School" not in t and "音乐学校" not in t):
                if existing_act is None:
                    existing_act = a
                else:
                    mb.removeAction(a)
        if existing_act is not None and existing_act.text() == cur_menu_title:
            return
        if existing_act is not None:
            mb.removeAction(existing_act)

        menu_academy = mb.addMenu(cur_menu_title)
        act_toggle = QAction(tr("Открыть курс обучения (1–10 классы)"), win)
        act_toggle.setCheckable(True)
        act_toggle.setChecked(panel.isVisible())
        win._academy_action = act_toggle
        act_toggle.toggled.connect(lambda c: panel.activate() if c else panel.deactivate())
        menu_academy.addAction(act_toggle)
        menu_academy.addSeparator()
        for gi, g in enumerate(FULL_CURRICULUM):
            act_g = QAction(tr(g["name"]), win)
            act_g.triggered.connect(lambda _, idx=gi: (act_toggle.setChecked(True), panel.grade_combo.setCurrentIndex(idx), (panel._ensure_solf_ui(), panel.mode_switch.setCurrentIndex(0))))
            menu_academy.addAction(act_g)
        menu_academy.addSeparator()
        act_reset = QAction(tr("Сбросить прогресс обучения"), win)
        act_reset.triggered.connect(lambda: (panel.completed.clear(), panel.settings.setValue("academy/completed", "[]"), panel._refresh_grades(), panel.load_lesson(0)))
        menu_academy.addAction(act_reset)
        # Отдельное главное меню "🎵 Сольфеджио" рядом с "🎓 Обучение"
        for a in list(mb.actions()):
            if "🎵" in a.text():
                mb.removeAction(a)
        menu_solf = mb.addMenu(str_solf("mode_solf"))
        act_open_solf = QAction(str_solf("mode_solf") + " (1–10)", win)
        act_open_solf.triggered.connect(lambda: (act_toggle.setChecked(True), (panel._ensure_solf_ui(), panel.mode_switch.setCurrentIndex(1), panel._start_solfeggio_task())))
        menu_solf.addAction(act_open_solf)
        menu_solf.addSeparator()
        for gi in range(10):
            g_label = str_solf("grade_lbl", g=gi + 1)
            act_sg = QAction(f"🎵 {g_label}", win)
            act_sg.triggered.connect(lambda _, idx=gi: (act_toggle.setChecked(True), panel.grade_combo.setCurrentIndex(idx), (panel._ensure_solf_ui(), panel.mode_switch.setCurrentIndex(1), panel._start_solfeggio_task())))
            menu_solf.addAction(act_sg)

        panel._last_ui_lang = tr("🎓 1–10 классы")
        panel.badge_lbl.setText(tr("🎓 1–10 классы"))
        panel.btn_metro.setText(tr("Метроном"))
        panel.btn_listen.setText(tr("🔊 Послушать пример"))
        panel.btn_retry.setText(tr("🔄 Заново"))
        if hasattr(panel, "mode_switch"):
            panel.mode_switch.setItemText(0, str_solf("mode_spec"))
            panel.mode_switch.setItemText(1, str_solf("mode_solf"))
            panel.solf_ex_combo.setItemText(0, str_solf("ex_dictation"))
            panel.solf_ex_combo.setItemText(1, str_solf("ex_intervals"))
            panel.solf_ex_combo.setItemText(2, str_solf("ex_chords"))
            panel.solf_ex_combo.setItemText(3, str_solf("ex_degrees"))
            panel.btn_solf_new.setText(str_solf("btn_new"))
        panel._refresh_grades()
        if panel.isVisible():
            panel.load_lesson(panel.lesson_idx)
    except Exception:
        pass

def _fix_native_language_actions(win: QMainWindow):
    mb = win.menuBar()
    if not mb:
        return
    native_map = {
        "俄语": "Русский", "Russian": "Русский",
        "英语": "English", "Английский": "English",
        "Китайский": "中文", "Chinese": "中文"
    }
    for top_act in mb.actions():
        m = top_act.menu()
        if not m:
            continue
        for sub_act in m.actions():
            sm = sub_act.menu()
            if not sm:
                continue
            for lang_act in sm.actions():
                t = lang_act.text().strip()
                if t in native_map:
                    lang_act.setText(native_map[t])

def _global_academy_watcher():
    app = QApplication.instance()
    if not app:
        return
    for w in app.topLevelWidgets():
        if isinstance(w, QMainWindow) and hasattr(w, "keyboard"):
            _fix_native_language_actions(w)
            if not getattr(w, "_academy_panel", None):
                _install_academy_into_window(w)
            else:
                _ensure_academy_menu(w, w._academy_panel)

def _install_academy_into_window(win: QMainWindow):
    if getattr(win, "_academy_installed", False):
        return
    win._academy_installed = True
    panel = AcademyPanel(win)
    panel.setVisible(False)
    win._academy_panel = panel
    win._academy_guard_timer = QTimer(win); t_guard = win._academy_guard_timer; t_guard.timeout.connect(lambda w=win, pn=panel: _ensure_academy_menu(w, pn)); t_guard.timeout.connect(_global_academy_watcher); t_guard.start(600)
    cw = win.centralWidget()
    if cw and cw.layout():
        cw.layout().insertWidget(0, panel, stretch=1)
    mb = win.menuBar()
    if mb:
        menu_academy = mb.addMenu(tr("🎓 Обучение"))
        act_toggle = QAction(tr("Открыть курс обучения (1–10 классы)"), win)
        act_toggle.setCheckable(True)
        win._academy_action = act_toggle
        act_toggle.toggled.connect(lambda c: panel.activate() if c else panel.deactivate())
        menu_academy.addAction(act_toggle)
        menu_academy.addSeparator()
        for gi, g in enumerate(FULL_CURRICULUM):
            act_g = QAction(tr(g["name"]), win)
            act_g.triggered.connect(lambda _, idx=gi: (act_toggle.setChecked(True), panel.grade_combo.setCurrentIndex(idx), (panel._ensure_solf_ui(), panel.mode_switch.setCurrentIndex(0))))
            menu_academy.addAction(act_g)
        menu_academy.addSeparator()
        act_reset = QAction(tr("Сбросить прогресс обучения"), win)
        act_reset.triggered.connect(lambda: (panel.completed.clear(), panel.settings.setValue("academy/completed", "[]"), panel._refresh_grades(), panel.load_lesson(0)))
        menu_academy.addAction(act_reset)
        # Отдельное главное меню "🎵 Сольфеджио" рядом с "🎓 Обучение"
        for a in list(mb.actions()):
            if "🎵" in a.text():
                mb.removeAction(a)
        menu_solf = mb.addMenu(str_solf("mode_solf"))
        act_open_solf = QAction(str_solf("mode_solf") + " (1–10)", win)
        act_open_solf.triggered.connect(lambda: (act_toggle.setChecked(True), (panel._ensure_solf_ui(), panel.mode_switch.setCurrentIndex(1), panel._start_solfeggio_task())))
        menu_solf.addAction(act_open_solf)
        menu_solf.addSeparator()
        for gi in range(10):
            g_label = str_solf("grade_lbl", g=gi + 1)
            act_sg = QAction(f"🎵 {g_label}", win)
            act_sg.triggered.connect(lambda _, idx=gi: (act_toggle.setChecked(True), panel.grade_combo.setCurrentIndex(idx), (panel._ensure_solf_ui(), panel.mode_switch.setCurrentIndex(1), panel._start_solfeggio_task())))
            menu_solf.addAction(act_sg)
    if hasattr(win, "midi_input") and hasattr(win.midi_input, "note_on"):
        win.midi_input.note_on.connect(lambda n, v, ch: panel.handle_note_input(n, v))
    if hasattr(win, "keyboard") and hasattr(win.keyboard, "note_pressed"):
        win.keyboard.note_pressed.connect(lambda n: panel.handle_note_input(n, 75))

def hook_academy():
    orig_show = QMainWindow.show
    def patched_show(self, *args, **kwargs):
        orig_show(self, *args, **kwargs)
        QTimer.singleShot(80, lambda w=self: _install_academy_into_window(w))
    QMainWindow.show = patched_show





















































































