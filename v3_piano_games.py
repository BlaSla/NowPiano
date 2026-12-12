import json, random, time
from PyQt6.QtCore import Qt, QRectF, QSettings, QTimer
from PyQt6.QtGui import QAction, QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QVBoxLayout, QWidget
)

try:
    from academy_i18n import get_cur_lang as _game_lang
except Exception:
    def _game_lang():
        return "ru"

GAME_I18N = {
    "ru": {
        "menu": "🎮 Игры",
        "g_fall": "🌠 Нотопад (Аркада)",
        "g_echo": "🦜 Музыкальное эхо (Память)",
        "g_sprint": "⚡ Спринт с листа (60 сек)",
        "g_hunter": "⚔️ Охотник за аккордами", "g_chords": "🎹 Мастер аккордов (Запоминание)", "g_jam": "🎷 Аккомпанемент и Джем", "g_smart": "🪄 Подбор баса и ритма", "sm_hint": "🪄 Наиграйте любую мелодию правой рукой (от C4) — программа подберёт аккорд, нарисует ритм левой руки в Piano Roll и подсветит клавиши!", "sm_auto": "🔊 Авто-бас: ВКЛ", "sm_manual": "🔇 Авто-бас: ВЫКЛ (играю сам)", "jam_hint": "🎹 Мелодия звучит сама — а вы подыгрываете ей аккордами по подсвеченным клавишам в такт!", "jam_stop": "⏹ Стоп", "jam_style": "Стиль:", "ch_hint": "🎹 Этап 1: запомните форму аккорда на клавишах → Этап 2: сыграйте его по памяти без подсветки!", "btn_hint": "💡 Подсказка", "ch_learn": "👀 Этап 1 (Показ):", "ch_mem": "🧠 Этап 2 (По памяти!):", "ch_mast": "⭐ Выучено",
        "title": "🎮 Музыкальные игры для фортепиано",
        "level": "Сложность:",
        "lvl_easy": "Новичок (белые клавиши)",
        "lvl_mid": "Пианист (все клавиши)",
        "lvl_pro": "Виртуоз (быстрый темп)",
        "btn_start": "▶ Старт / Заново",
        "btn_replay": "🔊 Повторить звук",
        "score": "Очки",
        "best": "Рекорд",
        "combo": "Комбо",
        "wave": "Волна",
        "time": "Время",
        "fall_hint": "Нажимайте клавиши пианино в момент, когда падающая нота пересекает синюю линию!",
        "echo_listen": "👂 Слушайте и запоминайте мелодию...",
        "echo_play": "🎹 Ваш ход! Повторите мелодию по памяти на клавиатуре.",
        "echo_ok": "✅ Отлично! Следующая волна (+1 нота)...",
        "echo_err": "❌ Ошибка! Попробуйте снова или нажмите «Старт».",
        "sprint_hint": "⚡ Читайте ноту со стана и нажимайте её на клавиатуре как можно быстрее (60 сек)!",
        "sprint_over": "🏁 Время вышло! Ваш результат:",
        "hunter_hint": "⚔️ Прослушайте звучание и поймайте правильный интервал или аккорд!",
    },
    "en": {
        "menu": "🎮 Games",
        "g_fall": "🌠 Falling Notes (Arcade)",
        "g_echo": "🦜 Musical Echo (Memory)",
        "g_sprint": "⚡ Sight-Reading Sprint (60s)",
        "g_hunter": "⚔️ Chord & Interval Hunter", "g_chords": "🎹 Chord Master (Memory)", "g_jam": "🎷 Chord Jam & Improvisation", "g_smart": "🪄 Smart Bass & Rhythm Coach", "sm_hint": "🪄 Play any melody with your right hand (C4+) — the app detects the harmony, draws left-hand rhythm patterns in Piano Roll, and highlights bass keys!", "sm_auto": "🔊 Auto-Bass: ON", "sm_manual": "🔇 Auto-Bass: OFF (I play)", "jam_hint": "🎷 Improvise freely on the highlighted safe scale keys over the live backing track!", "jam_stop": "⏹ Stop", "jam_style": "Style:", "ch_hint": "🎹 Step 1: memorize the chord on the keys → Step 2: play it from memory without highlights!", "btn_hint": "💡 Hint", "ch_learn": "👀 Step 1 (Show):", "ch_mem": "🧠 Step 2 (From Memory!):", "ch_mast": "⭐ Mastered",
        "title": "🎮 Piano Music Games",
        "level": "Difficulty:",
        "lvl_easy": "Beginner (White Keys)",
        "lvl_mid": "Pianist (All Keys)",
        "lvl_pro": "Virtuoso (Fast Tempo)",
        "btn_start": "▶ Start / Restart",
        "btn_replay": "🔊 Replay Sound",
        "score": "Score",
        "best": "Best",
        "combo": "Combo",
        "wave": "Wave",
        "time": "Time",
        "fall_hint": "Press the piano keys right as each falling note crosses the blue hit line!",
        "echo_listen": "👂 Listen and memorize the melody...",
        "echo_play": "🎹 Your turn! Repeat the melody from memory on the keyboard.",
        "echo_ok": "✅ Awesome! Next wave (+1 note)...",
        "echo_err": "❌ Missed! Try again or click Start.",
        "sprint_hint": "⚡ Sight-read the note on the staff and press it on the keyboard as fast as you can (60s)!",
        "sprint_over": "🏁 Time is up! Your score:",
        "hunter_hint": "⚔️ Listen closely and catch the matching interval or chord!",
    },
    "zh": {
        "menu": "🎮 音乐游戏",
        "g_fall": "🌠 音符瀑布 (街机模式)",
        "g_echo": "🦜 音乐回声 (听觉记忆)",
        "g_sprint": "⚡ 视奏冲刺 (60秒挑战)",
        "g_hunter": "⚔️ 和弦与音程猎手", "g_chords": "🎹 和弦大师 (记忆训练)", "g_jam": "🎷 即兴伴奏与爵士即兴", "g_smart": "🪄 智能低音与节奏编配", "sm_hint": "🪄 用右手弹奏任意旋律（C4以上）——系统自动分析织体和声、在钢琴卷帘中生成左手节奏型并高亮低音琴键！", "sm_auto": "🔊 自动低音：开", "sm_manual": "🔇 自动低音：关（自己弹）", "jam_hint": "🎷 跟随实时伴奏，在琴键高亮的「安全音阶」上自由即兴演奏！", "jam_stop": "⏹ 停止", "jam_style": "伴奏风格:", "ch_hint": "🎹 第一步：记住琴键上的和弦手型 → 第二步：无提示凭记忆弹出该和弦！", "btn_hint": "💡 提示", "ch_learn": "👀 第一步（示教）：", "ch_mem": "🧠 第二步（凭记忆）：", "ch_mast": "⭐ 已掌握",
        "title": "🎮 钢琴音乐互动游戏",
        "level": "难度:",
        "lvl_easy": "入门 (白键模式)",
        "lvl_mid": "进阶 (全键盘模式)",
        "lvl_pro": "大师 (高速挑战)",
        "btn_start": "▶ 开始 / 重新开始",
        "btn_replay": "🔊 重听声音",
        "score": "得分",
        "best": "最高纪录",
        "combo": "连击",
        "wave": "关卡",
        "time": "剩余时间",
        "fall_hint": "当下落音符经过蓝色判定线时，立即按下对应的钢琴琴键！",
        "echo_listen": "👂 请仔细聆听并记住旋律...",
        "echo_play": "🎹 轮到你了！请凭记忆在键盘上弹奏刚才的旋律。",
        "echo_ok": "✅ 太棒了！进入下一关（+1个音符）...",
        "echo_err": "❌ 按错了！请再试一次或点击重新开始。",
        "sprint_hint": "⚡ 快速识读五线谱上的音符并按下对应琴键（60秒限时）！",
        "sprint_over": "🏁 时间到！你的最终得分：",
        "hunter_hint": "⚔️ 聆听音响，快速选出对应的音程或和弦！",
    }
}

def _gt(k: str) -> str:
    l = str(_game_lang() or "ru").lower()[:2]
    d = GAME_I18N.get(l, GAME_I18N["ru"])
    return d.get(k, GAME_I18N["ru"].get(k, k))

NOTE_LABELS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
NOTE_LABELS_LAT = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

def _nlabel(m: int) -> str:
    l = str(_game_lang() or "ru").lower()[:2]
    oct_n = (int(m) // 12) - 1
    if False:
        ru_oct = {2: "", 3: "", 4: "", 5: "", 6: ""}.get(oct_n, f"окт.{oct_n}")
        return f"{NOTE_LABELS[int(m) % 12]} ({ru_oct})"
    return f"{NOTE_LABELS_LAT[int(m) % 12]}{oct_n}"
from PyQt6.QtCore import QPoint

def _get_kb_range_and_geom(win, canvas_widget):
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

    if kb is not None and kb.width() > 50:
        tl = canvas_widget.mapFromGlobal(kb.mapToGlobal(QPoint(0, 0)))
        kb_x0 = float(tl.x())
        kb_w = float(kb.width())
    else:
        kb_x0 = 16.0
        kb_w = float(max(200, canvas_widget.width() - 32))

    blacks = (1, 3, 6, 8, 10)
    whites = [m for m in range(lo, hi + 1) if (m % 12) not in blacks]
    n_w = max(1, len(whites))
    ww = kb_w / n_w
    bw = ww * 0.60

    rects = {}
    w_idx = 0
    for m in range(lo, hi + 1):
        if (m % 12) not in blacks:
            rects[m] = (kb_x0 + w_idx * ww, ww, False)
            w_idx += 1
        else:
            cx = kb_x0 + w_idx * ww
            rects[m] = (cx - bw * 0.5, bw, True)
    return lo, hi, rects


CHORD_TIPS = {
    "ru": {
        "Major (Б53)": "Б53 — Большое (мажорное) трезвучие: основание + большая терция (4 полутона) + малая терция (3 полутона).",
        "Minor (М53)": "М53 — Малое (минорное) трезвучие: основание + малая терция (3 полутона) + большая терция (4 полутона).",
        "Dom 7th (D7)": "D7 — Доминантсептаккорд: мажорное трезвучие + малая септима (4 + 3 + 3 полутона). Требует разрешения в тонику.",
        "Maj7 (БМ7)": "БМ7 — Большой мажорный септаккорд: мажорное трезвучие + большая септима (4 + 3 + 4 полутона). Мягкое джазовое звучание.",
        "Dim (Ум.53)": "Ум.53 — Уменьшённое трезвучие: две малые терции подряд (3 + 3 полутона). Острое напряжённое звучание.",
        "Aug (Ув.53)": "Ув.53 — Увеличенное трезвучие: две большие терции подряд (4 + 4 полутона). Светлое загадочное звучание.",
        "Sus4": "Sus4 — Аккорд с задержанием: вместо терции звучит чистая кварта (5 + 2 полутона).",
    },
    "en": {
        "Major (Б53)": "Major Triad (M53): root + major 3rd (4 semitones) + minor 3rd (3 semitones). Bright, stable sound.",
        "Minor (М53)": "Minor Triad (m53): root + minor 3rd (3 semitones) + major 3rd (4 semitones). Soft, lyrical sound.",
        "Dom 7th (D7)": "Dominant 7th (V7): major triad + minor 7th (4 + 3 + 3 semitones). Strong pull toward the tonic.",
        "Maj7 (БМ7)": "Major 7th (Maj7): major triad + major 7th (4 + 3 + 4 semitones). Warm, dreamy jazz color.",
        "Dim (Ум.53)": "Diminished Triad (Dim): two minor 3rds stacked (3 + 3 semitones). Tense, dramatic sound.",
        "Aug (Ув.53)": "Augmented Triad (Aug): two major 3rds stacked (4 + 4 semitones). Floating, mysterious color.",
        "Sus4": "Suspended 4th (Sus4): replaces the 3rd with a perfect 4th (5 + 2 semitones).",
    },
    "zh": {
        "Major (Б53)": "大三和弦 (M53)：根音 + 大三度（4个半音）+ 小三度（3个半音），音响明亮稳定。",
        "Minor (М53)": "小三和弦 (m53)：根音 + 小三度（3个半音）+ 大三度（4个半音），音响柔和抒情。",
        "Dom 7th (D7)": "属七和弦 (D7)：大三和弦 + 小七度（4 + 3 + 3 半音），具有强烈的解决倾向。",
        "Maj7 (БМ7)": "大大七和弦 (Maj7)：大三和弦 + 大七度（4 + 3 + 4 半音），温暖梦幻的爵士色彩。",
        "Dim (Ум.53)": "减三和弦 (Dim)：两个小三度叠加（3 + 3 半音），音响紧张戏剧化。",
        "Aug (Ув.53)": "增三和弦 (Aug)：两个大三度叠加（4 + 4 半音），充满悬浮神秘感。",
        "Sus4": "挂四和弦 (Sus4)：用纯四度替代三度（5 + 2 半音）。",
    }
}

def _chord_tip(cname: str) -> str:
    l = str(_game_lang() or "ru").lower()[:2]
    mp = CHORD_TIPS.get(l, CHORD_TIPS["ru"])
    return mp.get(cname, "")

class FallingNotesCanvas(QWidget):
    def __init__(self, play_fn, on_score_cb, parent=None):
        super().__init__(parent)
        self.play_fn = play_fn
        self.on_score_cb = on_score_cb
        self.setMinimumHeight(185)
        self.notes = []
        self.running = False
        self.score = 0
        self.combo = 0
        self.lives = 5
        self.diff = 0
        self.spawn_cd = 0
        self.flash_text = ""
        self.flash_col = QColor("#16A34A")
        self.tmr = QTimer(self)
        self.tmr.timeout.connect(self._tick)

    def start_game(self, diff: int = 0):
        self.diff = diff
        self.notes.clear()
        self.score = 0
        self.combo = 0
        self.lives = 5
        self.spawn_cd = 10
        self.flash_text = ""
        self.running = True
        self.tmr.start(30)
        self.on_score_cb(self.score, self.combo, self.lives)
        self.update()

    def stop_game(self):
        self.running = False
        self.tmr.stop()
        self.update()

    def _win(self):
        w = self.window()
        return w

    def _pool(self):
        lo, hi, _ = _get_kb_range_and_geom(self._win(), self)
        c_lo = max(lo, 48 if self.diff >= 2 else 60)
        c_hi = min(hi, 84 if self.diff >= 2 else 76)
        if c_hi <= c_lo:
            c_lo, c_hi = lo, hi
        if self.diff == 0:
            return [m for m in range(c_lo, c_hi + 1) if (m % 12) not in (1, 3, 6, 8, 10)]
        return list(range(c_lo, c_hi + 1))

    def _tick(self):
        if not self.running:
            return
        self.spawn_cd -= 1
        if self.spawn_cd <= 0:
            m = random.choice(self._pool())
            self.notes.append({"midi": m, "y": 14.0, "hit": False})
            self.spawn_cd = 42 if self.diff == 0 else (34 if self.diff == 1 else 25)
        spd = 2.4 if self.diff == 0 else (3.1 if self.diff == 1 else 4.0)
        hit_y = self.height() - 34.0
        alive = []
        for n in self.notes:
            n["y"] += spd
            if not n["hit"] and n["y"] > hit_y + 24.0:
                self.combo = 0
                self.lives -= 1
                self.flash_text = "MISS"
                self.flash_col = QColor("#DC2626")
                self.on_score_cb(self.score, self.combo, self.lives)
                if self.lives <= 0:
                    self.running = False
                    self.tmr.stop()
            elif n["y"] < self.height() + 20:
                alive.append(n)
        self.notes = alive
        self.update()

    def on_note_hit(self, midi_pitch: int) -> bool:
        if not self.running:
            return False
        hit_y = self.height() - 34.0
        best_n = None
        best_dist = 999.0
        for n in self.notes:
            if not n["hit"] and n["midi"] == midi_pitch:
                d = abs(n["y"] - hit_y)
                if d < 42.0 and d < best_dist:
                    best_dist = d
                    best_n = n
        if best_n is not None:
            best_n["hit"] = True
            self.combo += 1
            mult = 4 if self.combo >= 12 else (2 if self.combo >= 5 else 1)
            pts = (20 if best_dist < 16 else 10) * mult
            self.score += pts
            self.flash_text = f"+{pts} (x{mult})" if mult > 1 else f"+{pts}"
            self.flash_col = QColor("#16A34A")
            self.on_score_cb(self.score, self.combo, self.lives)
            self.update()
            return True
        return False

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.setBrush(QColor("#F8FAFC"))
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)

        lo, hi, rects = _get_kb_range_and_geom(self._win(), self)
        for m, (kx, kw, is_blk) in rects.items():
            if not is_blk:
                p.setPen(QPen(QColor("#E2E8F0"), 1))
                p.drawLine(int(kx), 8, int(kx), h - 8)
                if m % 12 == 0:
                    p.setPen(QColor("#0369A1"))
                    p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                    p.drawText(QRectF(kx - 4, h - 22, kw + 8, 18), Qt.AlignmentFlag.AlignCenter, _nlabel(m))

        hit_y = h - 34.0
        p.setPen(QPen(QColor("#0284C7"), 2.5))
        p.drawLine(10, int(hit_y), w - 10, int(hit_y))

        for n in self.notes:
            if n["hit"] or n["midi"] not in rects:
                continue
            kx, kw, is_blk = rects[n["midi"]]
            bw_draw = max(12.0, kw - 2.0)
            bx_draw = kx + (kw - bw_draw) * 0.5
            p.setPen(QPen(QColor("#BAE6FD"), 1, Qt.PenStyle.DashLine))
            p.drawLine(int(kx + kw * 0.5), int(n["y"] + 10), int(kx + kw * 0.5), h - 2)
            p.setBrush(QColor("#1E3A8A") if is_blk else QColor("#0284C7"))
            p.setPen(QPen(QColor("#0369A1"), 1.5))
            p.drawRoundedRect(QRectF(bx_draw, n["y"] - 11, bw_draw, 22.0), 5, 5)
            p.setPen(QColor("#FFFFFF"))
            p.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
            p.drawText(QRectF(bx_draw - 4, n["y"] - 11, bw_draw + 8, 22.0), Qt.AlignmentFlag.AlignCenter, _nlabel(n["midi"]))

        if self.flash_text:
            p.setPen(self.flash_col)
            p.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
            p.drawText(QRectF(w - 150, 10, 135, 24), Qt.AlignmentFlag.AlignRight, self.flash_text)
        if self.lives <= 0:
            p.setPen(QColor("#DC2626"))
            p.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
            p.drawText(QRectF(0, 0, w, h - 20), Qt.AlignmentFlag.AlignCenter, f"GAME OVER — {_gt('score')}: {self.score}")
class JamPianoRollCanvas(QWidget):
    def __init__(self, panel, parent=None):
        super().__init__(parent)
        self.panel = panel
        self.setMinimumHeight(145)
        self.phase = 0.0
        self.anim_tmr = QTimer(self)
        self.anim_tmr.timeout.connect(self._anim_step)

    def start_anim(self):
        self.phase = 0.0
        self.anim_tmr.start(30)

    def stop_anim(self):
        self.anim_tmr.stop()
        self.update()

    def _anim_step(self):
        if not self.panel.jam_running:
            self.stop_anim()
            return
        _, ms = self.panel._jam_prog()
        self.phase += 30.0 / max(200.0, float(ms))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.setBrush(QColor("#0F172A"))
        p.setPen(QPen(QColor("#334155"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)

        lo, hi, rects = _get_kb_range_and_geom(self.panel.win, self)
        for m, (kx, kw, is_blk) in rects.items():
            if not is_blk:
                p.setPen(QPen(QColor("#1E293B"), 1))
                p.drawLine(int(kx), 6, int(kx), h - 6)

        hit_y = h - 18.0
        p.setPen(QPen(QColor("#22C55E"), 2.5))
        p.drawLine(8, int(hit_y), w - 8, int(hit_y))

        prog, _ = self.panel._jam_prog()
        shift = 0
        beat_h = 34.0
        cur_pos = float(max(0, self.panel.jam_step - 1)) + (self.phase % 1.0)

        # Отрисовываем текущие и будущие 12 долей (3 такта вперёд): аккорды (синие блоки) + мелодию (золотые блоки)
        base_step = max(0, self.panel.jam_step - 1)
        for offset in range(-1, 13):
            st_idx = base_step + offset
            if st_idx < 0:
                continue
            bar = (st_idx // 4) % len(prog)
            beat = st_idx % 4
            cname, chord_keys, mel_notes = prog[bar]
            dy_beats = float(st_idx) - cur_pos
            y_bot = hit_y - dy_beats * beat_h

            # Блок аккорда в начале такта (beat == 0) на всю длину такта (4 доли)
            if beat == 0:
                bar_h = beat_h * 3.75
                y_top = y_bot - bar_h
                if y_bot > 0 and y_top < h:
                    first_x = None
                    for cn in chord_keys:
                        m_adj = cn + shift
                        if m_adj in rects:
                            kx, kw, is_blk = rects[m_adj]
                            if first_x is None:
                                first_x = kx
                            bw = max(10.0, kw - 2.0)
                            bx = kx + (kw - bw) * 0.5
                            p.setBrush(QColor("#0284C7") if not is_blk else QColor("#38BDF8"))
                            p.setPen(QPen(QColor("#BAE6FD"), 1))
                            p.drawRoundedRect(QRectF(bx, y_top, bw, bar_h), 5, 5)
                    if first_x is not None:
                        p.setPen(QColor("#E0F2FE"))
                        p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                        p.drawText(QRectF(first_x, max(4.0, y_top + 4.0), 170, 18), Qt.AlignmentFlag.AlignLeft, cname)

            # Правая рука (золотые полосы Piano Roll): либо одиночная мелодия, либо аккорды правой руки
            for mel_m in mel_notes[beat]:
                if mel_m in rects and y_bot > 0 and (y_bot - beat_h * 0.85) < h:
                    kx, kw, _ = rects[mel_m]
                    bw = max(9.0, kw - 3.0)
                    bx = kx + (kw - bw) * 0.5
                    p.setBrush(QColor("#F59E0B"))
                    p.setPen(QPen(QColor("#FDE68A"), 1))
                    p.drawRoundedRect(QRectF(bx, y_bot - beat_h * 0.82, bw, beat_h * 0.78), 4, 4)


class DigitalLeadSheetWidget(QWidget):
    def __init__(self, panel, parent=None):
        super().__init__(parent)
        self.panel = panel
        self.setMinimumHeight(150)
        self._bar_rects = list()

    def start(self): self.update()
    def stop(self): self.update()

    def mousePressEvent(self, event):
        pos = event.position()
        for rect, real_idx in self._bar_rects:
            if rect.contains(pos):
                self.panel._sm_cycle_bar_chord(real_idx)
                return
        super().mousePressEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(1, 1, w - 2, h - 2, 10, 10)
        self._bar_rects = list()

        bars = getattr(self.panel, "sm_bars", list())
        if not bars:
            p.setPen(QColor("#64748B"))
            p.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            p.drawText(QRectF(12, 12, w - 24, h - 24), Qt.AlignmentFlag.AlignCenter,
                       "🎼 Наиграйте мелодию правой рукой (от C4) — такты появятся здесь. Клик по такту меняет аккорд!")
            return

        cols = min(8, max(4, len(bars)))
        visible = bars[-cols:]
        start_num = len(bars) - len(visible) + 1
        cw = (w - 24.0) / cols
        cur_play = getattr(self.panel, "sm_play_bar", -1)

        for idx, b in enumerate(visible):
            real_idx = len(bars) - len(visible) + idx
            x = 12.0 + idx * cw + 3.0
            bw = cw - 6.0
            rc = QRectF(x, 10, bw, h - 20)
            self._bar_rects.append((rc, real_idx))
            is_cur = (real_idx == cur_play)
            p.setBrush(QColor("#DBEAFE") if is_cur else QColor("#F8FAFC"))
            p.setPen(QPen(QColor("#0284C7") if is_cur else QColor("#94A3B8"), 2.0 if is_cur else 1.2))
            p.drawRoundedRect(rc, 8, 8)

            p.setPen(QColor("#64748B"))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            p.drawText(QRectF(x + 6, 12, bw - 12, 15), Qt.AlignmentFlag.AlignLeft, f"Такт {start_num + idx} (клик ↻)")

            p.setPen(QColor("#0369A1"))
            p.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
            p.drawText(QRectF(x + 4, 28, bw - 8, 25), Qt.AlignmentFlag.AlignCenter, b.get("sym", "C"))

            mel_txt = " ".join(NOTE_LABELS[m % 12] for m in b.get("mel", ())[:4])
            p.setPen(QColor("#B45309"))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            p.drawText(QRectF(x + 4, 55, bw - 8, 19), Qt.AlignmentFlag.AlignCenter, f"Пр: {mel_txt}")

            bass_txt = " → ".join("+".join(NOTE_LABELS[x % 12] for x in (n if isinstance(n, (tuple, list)) else (n,))) for n in b.get("bass_seq", ()) if n)
            p.setPen(QColor("#15803D"))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            p.drawText(QRectF(x + 4, 76, bw - 8, 22), Qt.AlignmentFlag.AlignCenter, f"Лев: {bass_txt}")

            cands = b.get("cands", ())
            if len(cands) > 1:
                alt_txt = " / ".join(x.__getitem__(0) for x in cands)
                p.setPen(QColor("#64748B"))
                p.setFont(QFont("Segoe UI", 7))
                p.drawText(QRectF(x + 4, 100, bw - 8, 18), Qt.AlignmentFlag.AlignCenter, f"Варианты: {alt_txt}")

class PianoGamesPanel(QFrame):
    def __init__(self, win, start_tab: int = 0):
        super().__init__(win)
        self.win = win
        self.settings = QSettings("NowPiano", "GamesV3")
        self.setObjectName("PianoGamesPanel")
        self.setMinimumHeight(340)
        self.setStyleSheet("""
            QFrame#PianoGamesPanel { background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8; border:1.5px solid #CBD5E1; border-radius:12px; color:#0F172A; font-family:'Segoe UI',Arial; font-size:13px; }
            QFrame#PianoGamesPanel QLabel { color:#0F172A; background:transparent; font-size:13px; }
            QFrame#PianoGamesPanel QComboBox { background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8; color:#0F172A; border:1.5px solid #94A3B8; border-radius:7px; padding:4px 10px; font-weight:600; }
            QFrame#PianoGamesPanel QTabWidget::pane { background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8; border:1.5px solid #CBD5E1; border-radius:10px; padding:6px; }
            QFrame#PianoGamesPanel QTabBar::tab { background:#E2E8F0; color:#1E293B; border:1px solid #CBD5E1; border-bottom:none; border-top-left-radius:8px; border-top-right-radius:8px; padding:7px 14px; margin-right:4px; font-weight:600; }
            QFrame#PianoGamesPanel QTabBar::tab:selected { background:#0284C7; color:#FFFFFF; border-color:#0284C7; }
            QFrame#PianoGamesPanel QPushButton { background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8; color:#0369A1; border:1.5px solid #93C5FD; border-radius:8px; padding:6px 14px; font-weight:600; }
            QFrame#PianoGamesPanel QPushButton:hover { background:#DBEAFE; }
        """)
        lay = QVBoxLayout(self); lay.setContentsMargins(12, 8, 12, 8); lay.setSpacing(6)
        top = QHBoxLayout()
        lbl_t = QLabel(_gt("title")); lbl_t.setStyleSheet("font-size:15px;font-weight:700;color:#0369A1;")
        top.addWidget(lbl_t); top.addSpacing(12); top.addWidget(QLabel(_gt("level")))
        self.diff_cb = QComboBox(); self.diff_cb.addItems((_gt("lvl_easy"), _gt("lvl_mid"), _gt("lvl_pro")))
        self.diff_cb.currentIndexChanged.connect(self._on_diff_changed)
        top.addWidget(self.diff_cb); top.addStretch(1)
        btn_x = QPushButton("✕"); btn_x.setFixedSize(30, 30)
        btn_x.setStyleSheet("QPushButton { background:#FEE2E2; color:#DC2626; border:1.5px solid #FCA5A5; border-radius:7px; padding:0px; font-size:15px; font-weight:800; } QPushButton:hover { background:#FECACA; }")
        btn_x.clicked.connect(self._close_panel); top.addWidget(btn_x); lay.addLayout(top)
        self.tabs = QTabWidget(); lay.addWidget(self.tabs)

        w1 = QWidget(); v1 = QVBoxLayout(w1); h1 = QHBoxLayout()
        b_f_start = QPushButton(_gt("btn_start"))
        self.lbl_f_stat = QLabel(f"{_gt('score')}: 0 | {_gt('combo')}: 0 | ❤️❤️❤️❤️❤️")
        self.lbl_f_stat.setStyleSheet("font-weight:700;color:#0369A1;")
        h1.addWidget(b_f_start); h1.addSpacing(12); h1.addWidget(self.lbl_f_stat); h1.addStretch(1)
        v1.addLayout(h1); v1.addWidget(QLabel(_gt("fall_hint")))
        self.fall_canvas = FallingNotesCanvas(self._play_note, self._on_fall_stat)
        b_f_start.clicked.connect(lambda: self.fall_canvas.start_game(self.diff_cb.currentIndex()))
        v1.addWidget(self.fall_canvas); self.tabs.addTab(w1, _gt("g_fall"))

        w2 = QWidget(); v2 = QVBoxLayout(w2); h2 = QHBoxLayout()
        b_e_start = QPushButton(_gt("btn_start")); b_e_rep = QPushButton(_gt("btn_replay"))
        self.lbl_e_stat = QLabel(f"{_gt('wave')}: 1 | {_gt('score')}: 0")
        self.lbl_e_stat.setStyleSheet("font-weight:700;color:#0369A1;")
        h2.addWidget(b_e_start); h2.addWidget(b_e_rep); h2.addSpacing(12); h2.addWidget(self.lbl_e_stat); h2.addStretch(1)
        v2.addLayout(h2)
        self.lbl_e_msg = QLabel(_gt("echo_listen"))
        self.lbl_e_msg.setStyleSheet("font-size:14px;font-weight:700;background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;padding:8px 12px;border-radius:8px;")
        v2.addWidget(self.lbl_e_msg); v2.addStretch(1)
        self.echo_seq = list(); self.echo_pos = 0; self.echo_score = 0; self.echo_wave = 1; self.echo_accept = False
        b_e_start.clicked.connect(self._start_echo); b_e_rep.clicked.connect(self._play_echo)
        self.tabs.addTab(w2, _gt("g_echo"))
        w3 = QWidget(); v3 = QVBoxLayout(w3); h3 = QHBoxLayout()
        b_s_start = QPushButton(_gt("btn_start"))
        self.lbl_s_stat = QLabel(f"{_gt('time')}: 60s | {_gt('score')}: 0")
        self.lbl_s_stat.setStyleSheet("font-weight:700;color:#0369A1;")
        h3.addWidget(b_s_start); h3.addSpacing(12); h3.addWidget(self.lbl_s_stat); h3.addStretch(1)
        v3.addLayout(h3)
        self.lbl_s_note = QLabel(_gt("sprint_hint"))
        self.lbl_s_note.setStyleSheet("font-size:18px;font-weight:800;color:#1D4ED8;background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;padding:12px;border-radius:8px;")
        self.lbl_s_note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v3.addWidget(self.lbl_s_note); v3.addStretch(1)
        self.sp_time = 60; self.sp_score = 0; self.sp_target = None
        self.sp_tmr = QTimer(self); self.sp_tmr.timeout.connect(self._tick_sprint)
        b_s_start.clicked.connect(self._start_sprint); self.tabs.addTab(w3, _gt("g_sprint"))

        w4 = QWidget(); v4 = QVBoxLayout(w4); h4 = QHBoxLayout()
        b_h_rep = QPushButton(_gt("btn_replay")); b_h_next = QPushButton(_gt("btn_start"))
        self.lbl_h_stat = QLabel(f"{_gt('score')}: 0"); self.lbl_h_stat.setStyleSheet("font-weight:700;color:#0369A1;")
        h4.addWidget(b_h_rep); h4.addWidget(b_h_next); h4.addSpacing(12); h4.addWidget(self.lbl_h_stat); h4.addStretch(1)
        v4.addLayout(h4); v4.addWidget(QLabel(_gt("hunter_hint")))
        self.h_btns_lay = QHBoxLayout(); v4.addLayout(self.h_btns_lay)
        self.lbl_h_res = QLabel(""); self.lbl_h_res.setStyleSheet("font-weight:700;")
        v4.addWidget(self.lbl_h_res); v4.addStretch(1)
        self.h_score = 0; self.h_ans = ""; self.h_seq = list()
        b_h_rep.clicked.connect(self._play_hunter); b_h_next.clicked.connect(self._next_hunter)
        self.tabs.addTab(w4, _gt("g_hunter"))
        w5 = QWidget(); v5 = QVBoxLayout(w5); h5 = QHBoxLayout()
        b_c_rep = QPushButton(_gt("btn_replay")); b_c_hint = QPushButton(_gt("btn_hint")); b_c_next = QPushButton(_gt("btn_start"))
        self.lbl_c_stat = QLabel(f"{_gt('score')}: 0 | {_gt('ch_mast')}: 0 / 12")
        self.lbl_c_stat.setStyleSheet("font-weight:700;color:#0369A1;")
        h5.addWidget(b_c_rep); h5.addWidget(b_c_hint); h5.addWidget(b_c_next); h5.addSpacing(12); h5.addWidget(self.lbl_c_stat); h5.addStretch(1)
        v5.addLayout(h5); v5.addWidget(QLabel(_gt("ch_hint")))
        self.lbl_c_task = QLabel("")
        self.lbl_c_task.setStyleSheet("font-size:16px;font-weight:800;color:#1E3A8A;background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;padding:10px 14px;border-radius:8px;border:1.5px solid #93C5FD;")
        self.lbl_c_task.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v5.addWidget(self.lbl_c_task)
        self.lbl_c_prog = QLabel("")
        self.lbl_c_prog.setStyleSheet("font-size:14px;font-weight:700;color:#15803D;")
        self.lbl_c_prog.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v5.addWidget(self.lbl_c_prog); v5.addStretch(1)
        self.cm_score = 0; self.cm_notes = list(); self.cm_target = set(); self.cm_hit = set(); self.cm_is_mem = False; self.cm_hinted = False; self.cm_id = ""; self.cm_root = 60; self.cm_cname = ""; self.cm_form = ""
        b_c_rep.clicked.connect(self._cm_play_audio); b_c_hint.clicked.connect(self._cm_show_hint); b_c_next.clicked.connect(lambda: self._cm_next(reset_level=True))
        self.tabs.addTab(w5, _gt("g_chords"))
        w6 = QWidget(); v6 = QVBoxLayout(w6); h6 = QHBoxLayout()
        b_j_start = QPushButton(_gt("btn_start")); b_j_stop = QPushButton(_gt("jam_stop"))
        self.jam_style_cb = QComboBox()
        self.jam_style_cb.addItems(("Ода к радости (Бетховен)", "В лесу родилась ёлочка", "Jingle Bells (Праздничная)", "Лирический минор (Am – F – C – G)"))
        self.lbl_j_stat = QLabel(f"{_gt('score')}: 0")
        self.lbl_j_stat.setStyleSheet("font-weight:700;color:#0369A1;")
        self.jam_mode_cb = QComboBox()
        self.jam_mode_cb.addItems(("👐 Классический (Правая: мелодия 1 нотой + Левая: аккорд)", "🎹 Аккордами (Правая: мелодия аккордами + Левая: 1 басовая нота)"))
        
        h6.addWidget(b_j_start); h6.addWidget(b_j_stop); h6.addSpacing(6); h6.addWidget(self.jam_style_cb); h6.addWidget(self.jam_mode_cb); h6.addSpacing(10); h6.addWidget(self.lbl_j_stat); h6.addStretch(1)
        v6.addLayout(h6); v6.addWidget(QLabel(_gt("jam_hint")))
        self.lbl_j_chord = QLabel("🎵 C Major (До мажор)")
        self.lbl_j_chord.setStyleSheet("font-size:17px;font-weight:800;color:#0369A1;background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;padding:10px 14px;border-radius:8px;border:1.5px solid #93C5FD;")
        self.lbl_j_chord.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v6.addWidget(self.lbl_j_chord)
        self.jam_roll = JamPianoRollCanvas(self)
        v6.addWidget(self.jam_roll)
        self.jam_running = False; self.jam_step = 0; self.jam_score = 0; self.jam_safe_pcs = set((0, 2, 4, 7, 9))
        self.jam_tmr = QTimer(self); self.jam_tmr.timeout.connect(self._jam_tick)
        b_j_start.clicked.connect(self._jam_start); b_j_stop.clicked.connect(self._jam_stop)
        self.tabs.addTab(w6, _gt("g_jam"))
        w7 = QWidget(); v7 = QVBoxLayout(w7); h7 = QHBoxLayout()
        self.sm_pat_cb = QComboBox()
        self.sm_pat_cb.addItems(("1. Опора (1 бас в такт)", "2. Бас — Квинта (1 – 5)", "3. Вальс 3/4 (Ум-па-па)", "4. Арпеджио-волна (1 – 5 – 8 – 5)"))
        self.sm_auto_btn = QPushButton(_gt("sm_auto"))
        self.sm_auto_btn.setCheckable(True); self.sm_auto_btn.setChecked(True)
        self.sm_auto_btn.toggled.connect(lambda chk: self.sm_auto_btn.setText(_gt("sm_auto") if chk else _gt("sm_manual")))
        self.sm_rh_chord_btn = QPushButton("🎹 Пр. рука: Аккордами")
        self.sm_rh_chord_btn.setCheckable(True); self.sm_rh_chord_btn.setChecked(True)
        self.sm_rh_chord_btn.toggled.connect(lambda chk: self.sm_rh_chord_btn.setText("🎹 Пр. рука: Аккордами" if chk else "🎵 Пр. рука: 1 нотой"))
        b_sm_play = QPushButton("▶ Прослушать")
        b_sm_send = QPushButton("🎹 В главный Piano Roll / PDF")
        b_sm_clr = QPushButton("🗑 Очистить")
        b_sm_play.clicked.connect(self._sm_play_all)
        b_sm_send.clicked.connect(self._sm_export_to_main)
        b_sm_clr.clicked.connect(self._sm_clear)
        h7.addWidget(self.sm_pat_cb); h7.addWidget(self.sm_rh_chord_btn); h7.addWidget(self.sm_auto_btn); h7.addWidget(b_sm_play); h7.addWidget(b_sm_send); h7.addWidget(b_sm_clr); h7.addStretch(1)
        v7.addLayout(h7); v7.addWidget(QLabel(_gt("sm_hint")))
        self.lbl_sm_chord = QLabel("🎹 Сыграйте любую ноту правой рукой (от C4)...")
        self.lbl_sm_chord.setStyleSheet("font-size:16px;font-weight:800;color:#0369A1;background: #0F2963; color: #FFFFFF; border: 1px solid #38BDF8;padding:8px 12px;border-radius:8px;border:1.5px solid #93C5FD;")
        self.lbl_sm_chord.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v7.addWidget(self.lbl_sm_chord)
        self.sm_roll = DigitalLeadSheetWidget(self)
        v7.addWidget(self.sm_roll)
        self.sm_root = 48; self.sm_is_min = False; self.sm_chord_name = "C Major (До мажор)"; self.sm_recent_rh = list(); self.sm_beat_idx = 0
        self.tabs.addTab(w7, _gt("g_smart"))
        self.tabs.setCurrentIndex(start_tab)
        if start_tab == 3: self._next_hunter()
        elif start_tab == 4: self._cm_next(reset_level=True)
        self.tabs.currentChanged.connect(lambda idx: self._next_hunter() if idx == 3 else (self._cm_next(reset_level=True) if idx == 4 else (self.sm_roll.start() if idx == 6 else None)))

    def _play_note(self, m: int, dur: float = 0.35):
        ae = getattr(self.win, "audio", None)
        if ae is not None and hasattr(ae, "note_on"):
            self._is_demo_playing = True
            try:
                ae.note_on(m, 95)
            finally:
                self._is_demo_playing = False
            QTimer.singleShot(int(dur * 1000), lambda p=m: ae.note_off(p) if hasattr(ae, "note_off") else None)

    def _on_fall_stat(self, sc, cb, lv):
        best = max(sc, int(self.settings.value("best_fall", 0)))
        self.settings.setValue("best_fall", best)
        self.lbl_f_stat.setText(f"{_gt('score')}: {sc} ({_gt('best')}: {best}) | {_gt('combo')}: x{cb} | {'❤️' * max(0, lv)}")

    def _on_diff_changed(self, idx: int):
        tab = self.tabs.currentIndex() if hasattr(self, "tabs") else -1
        if tab == 0 and getattr(self.fall_canvas, "running", False):
            self.fall_canvas.start_game(idx)
        elif tab == 1 and getattr(self, "echo_seq", None):
            self._start_echo()
        elif tab == 2 and getattr(self, "sp_target", None) is not None:
            self._next_sprint_note()
        elif tab == 3:
            self._next_hunter()

    def _white_pool(self):
        lo, hi, _ = _get_kb_range_and_geom(self.win, self)
        c_lo = max(lo, 48 if self.diff_cb.currentIndex() >= 2 else 60)
        c_hi = min(hi, 84 if self.diff_cb.currentIndex() >= 2 else 76)
        if c_hi <= c_lo: c_lo, c_hi = lo, hi
        return [m for m in range(c_lo, c_hi + 1) if (m % 12) not in (1, 3, 6, 8, 10)] or list((60, 62, 64, 65, 67, 69, 71, 72))

    def _all_keys_pool(self):
        lo, hi, _ = _get_kb_range_and_geom(self.win, self)
        c_lo = max(lo, 48 if self.diff_cb.currentIndex() >= 2 else 60)
        c_hi = min(hi, 84 if self.diff_cb.currentIndex() >= 2 else 76)
        if c_hi <= c_lo: c_lo, c_hi = lo, hi
        return list(range(c_lo, c_hi + 1))

    def _start_echo(self):
        d = self.diff_cb.currentIndex()
        self.echo_wave = 1; self.echo_score = 0
        pool = self._white_pool() if d == 0 else self._all_keys_pool()
        start_len = 3 if d == 0 else (4 if d == 1 else 5)
        self.echo_seq = list(random.choice(pool) for _ in range(start_len))
        self._play_echo()

    def _play_echo(self):
        d = self.diff_cb.currentIndex()
        step_ms = 480 if d == 0 else (380 if d == 1 else 280)
        self.echo_accept = False; self.echo_pos = 0
        self.lbl_e_msg.setText(_gt("echo_listen"))
        self.lbl_e_stat.setText(f"{_gt('wave')}: {self.echo_wave} | {_gt('score')}: {self.echo_score}")
        for i, m in enumerate(self.echo_seq):
            QTimer.singleShot(i * step_ms + 150, lambda p=m: self._play_note(p, 0.32))
        QTimer.singleShot(len(self.echo_seq) * step_ms + 220, self._enable_echo_input)

    def _enable_echo_input(self):
        self.echo_accept = True; self.lbl_e_msg.setText(_gt("echo_play"))

    def _start_sprint(self):
        self.sp_time = 60; self.sp_score = 0; self._next_sprint_note(); self.sp_tmr.start(1000)

    def _next_sprint_note(self):
        d = self.diff_cb.currentIndex()
        pool = self._white_pool() if d == 0 else self._all_keys_pool()
        self.sp_target = random.choice(pool)
        self.lbl_s_note.setText(f"🎹  {_nlabel(self.sp_target)}  (MIDI {self.sp_target})")
        self.lbl_s_stat.setText(f"{_gt('time')}: {self.sp_time}s | {_gt('score')}: {self.sp_score}")

    def _tick_sprint(self):
        self.sp_time -= 1
        if self.sp_time <= 0:
            self.sp_tmr.stop(); self.sp_target = None
            best = max(self.sp_score, int(self.settings.value("best_sprint", 0)))
            self.settings.setValue("best_sprint", best)
            self.lbl_s_note.setText(f"{_gt('sprint_over')} {self.sp_score} ({_gt('best')}: {best})")
        else:
            self.lbl_s_stat.setText(f"{_gt('time')}: {self.sp_time}s | {_gt('score')}: {self.sp_score}")

    def _next_hunter(self):
        while self.h_btns_lay.count():
            it = self.h_btns_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        d = self.diff_cb.currentIndex()
        if d == 0:
            chords = (("Major (Б53)", (0, 4, 7)), ("Minor (М53)", (0, 3, 7)), ("Dom 7th (D7)", (0, 4, 7, 10)))
            roots = (60, 65, 67)
        elif d == 1:
            chords = (("Major (Б53)", (0, 4, 7)), ("Minor (М53)", (0, 3, 7)), ("Dom 7th (D7)", (0, 4, 7, 10)), ("Dim (Ум.53)", (0, 3, 6)), ("Aug (Ув.53)", (0, 4, 8)))
            roots = (55, 57, 60, 62, 65)
        else:
            chords = (("Major (Б53)", (0, 4, 7)), ("Minor (М53)", (0, 3, 7)), ("Dom 7th (D7)", (0, 4, 7, 10)), ("Maj7 (БМ7)", (0, 4, 7, 11)), ("Dim (Ум.53)", (0, 3, 6)), ("Aug (Ув.53)", (0, 4, 8)), ("Sus4", (0, 5, 7)))
            roots = (48, 50, 52, 53, 55, 57, 60, 62, 64)
        lbl, ivs = random.choice(chords)
        r = random.choice(roots)
        self.h_ans = lbl; self.h_seq = list(r + x for x in ivs)
        for name, _ in chords:
            b = QPushButton(name); b.setToolTip(_chord_tip(name)); b.clicked.connect(lambda _c=False, ch=name: self._ans_hunter(ch)); self.h_btns_lay.addWidget(b)
        self._play_hunter()

    def _play_hunter(self):
        step_ms = 180 if self.diff_cb.currentIndex() < 2 else 110
        for i, m in enumerate(self.h_seq):
            QTimer.singleShot(i * step_ms, lambda p=m: self._play_note(p, 0.55))

    def _ans_hunter(self, ch: str):
        if ch == self.h_ans:
            pts = 15 + self.diff_cb.currentIndex() * 5
            self.h_score += pts; self.lbl_h_res.setText(f"✅ {ch} (+{pts})"); self.lbl_h_stat.setText(f"{_gt('score')}: {self.h_score}")
            QTimer.singleShot(450, self._next_hunter)
        else:
            self.lbl_h_res.setText(f"❌ {self.h_ans}")

    def _cm_levels(self):
        return [
            ("Уровень 1: Мажор (C, G, F)", [(0, "Major (Б53)", (0,4,7), "4+3"), (7, "Major (Б53)", (0,4,7), "4+3"), (5, "Major (Б53)", (0,4,7), "4+3")]),
            ("Уровень 2: Минор (Am, Em, Dm)", [(9, "Minor (М53)", (0,3,7), "3+4"), (4, "Minor (М53)", (0,3,7), "3+4"), (2, "Minor (М53)", (0,3,7), "3+4")]),
            ("Уровень 3: Диезные мажоры (D, A, E)", [(2, "Major (Б53)", (0,4,7), "4+3"), (9, "Major (Б53)", (0,4,7), "4+3"), (4, "Major (Б53)", (0,4,7), "4+3")]),
            ("Уровень 4: Бемольные мажоры (B♭, E♭, A♭)", [(10, "Major (Б53)", (0,4,7), "4+3"), (3, "Major (Б53)", (0,4,7), "4+3"), (8, "Major (Б53)", (0,4,7), "4+3")]),
            ("Уровень 5: Миноры с альтерацией (Bm, F♯m, Cm)", [(11, "Minor (М53)", (0,3,7), "3+4"), (6, "Minor (М53)", (0,3,7), "3+4"), (0, "Minor (М53)", (0,3,7), "3+4")]),
            ("Уровень 6: Септаккорды (G7, C7, F7)", [(7, "Dom 7th (D7)", (0,4,7,10), "4+3+3"), (0, "Dom 7th (D7)", (0,4,7,10), "4+3+3"), (5, "Dom 7th (D7)", (0,4,7,10), "4+3+3")]),
        ]

    def _cm_next(self, reset_level: bool = False):
        levels = self._cm_levels()
        lvl = int(self.settings.value("cm_lvl", 0)) % len(levels)
        if reset_level or not hasattr(self, "cm_queue") or not self.cm_queue:
            lvl_name, items = levels[lvl]
            self.cm_lvl_name = lvl_name
            self.cm_lives = 3
            # Фаза 1: показ 3 аккордов уровня -> Фаза 2: экзамен этих же 3 аккордов вперемешку по памяти!
            exam = list(items); random.shuffle(exam)
            self.cm_queue = [(False, it) for it in items] + [(True, it) for it in exam]
            self.cm_total_steps = len(self.cm_queue)

        is_mem, (rpc, cname, ivs, fm) = self.cm_queue.pop(0)
        self.cm_is_mem = is_mem
        self.cm_cname = cname; self.cm_form = fm; self.cm_hinted = False

        lo, hi, _ = _get_kb_range_and_geom(self.win, self)
        cands = [m for m in range(max(lo + 7, 48), min(hi - 14, 84) + 1) if (m % 12) == rpc]
        root = random.choice(cands) if cands else max(lo + 12, 60)
        self.cm_root = root
        self.cm_notes = [root + x for x in ivs if (root + x) <= hi]
        self.cm_target = set(self.cm_notes)
        self.cm_hit = set()

        step_num = self.cm_total_steps - len(self.cm_queue) + 1
        hearts = "❤️" * max(0, self.cm_lives)
        self.lbl_c_stat.setText(f"🏅 {self.cm_lvl_name} | Шаг {step_num}/{self.cm_total_steps} | {hearts} | {_gt('score')}: {self.cm_score}")
        if is_mem:
            self.lbl_c_task.setText(f"🧠 ЭКЗАМЕН ПО ПАМЯТИ (без подсказки!):   {_nlabel(root)} — {cname}   ({fm})")
            self._cm_play_audio()
        else:
            ns = " + ".join(_nlabel(m) for m in self.cm_notes)
            self.lbl_c_task.setText(f"👀 ЗАПОМНИТЕ АККОРД:   {_nlabel(root)} — {cname}   [ {ns} | {fm} ]")
            self._cm_show_hint(mark=False)
        self.lbl_c_task.setToolTip(_chord_tip(cname))
        self.lbl_c_prog.setText(f"Нажато нот: 0 / {len(self.cm_target)}")

    def _cm_play_audio(self):
        for i, m in enumerate(self.cm_notes):
            QTimer.singleShot(i * 140, lambda p=m: self._play_note(p, 0.5))

    def _cm_show_hint(self, mark: bool = True):
        if mark:
            self.cm_hinted = True
            ns = " + ".join(_nlabel(m) for m in self.cm_notes)
            self.lbl_c_task.setText(f"💡 {_nlabel(self.cm_root)} — {self.cm_cname}   [ {ns} | {self.cm_form} ]")
        kb = getattr(self.win, "keyboard", None)
        if kb is not None and hasattr(kb, "set_active_notes"):
            try: kb.set_active_notes(set(self.cm_notes), set(self.cm_notes), set())
            except Exception: pass
        self._cm_play_audio()
        QTimer.singleShot(1100, lambda: kb.set_active_notes(set(self.cm_hit), set(), set(self.cm_hit)) if (kb is not None and hasattr(kb, "set_active_notes")) else None)

    def _jam_prog(self):
        st = self.jam_style_cb.currentIndex()
        mode = self.jam_mode_cb.currentIndex()
        if st == 0:
            bars = (
                ("C Major (До мажор)", (48, 52, 55), ((60,64,67), (60,64,67), (60,65,69), (60,64,67))),
                ("G Major (Соль мажор)", (43, 47, 50), ((59,62,67), (59,62,65), (60,64,67), (59,62,67))),
                ("C Major (До мажор)", (48, 52, 55), ((60,64,67), (60,64,67), (62,65,69), (60,64,67))),
                ("G7 (Соль септаккорд)", (43, 47, 53), ((60,64,67), (59,62,67), (59,62,65), (60,64,67))),
            )
            ms = 620
        elif st == 1:
            bars = (
                ("C Major (До мажор)", (48, 52, 55), ((60,64,67), (60,65,69), (60,65,69), (60,64,67))),
                ("F Major (Фа мажор)", (41, 45, 48), ((60,65,69), (60,65,69), (60,64,67), (60,64,67))),
                ("G7 (Соль септаккорд)", (43, 47, 53), ((59,62,67), (59,62,65), (60,64,67), (59,62,67))),
                ("C Major (До мажор)", (48, 52, 55), ((60,64,67), (60,64,67), (60,64,67), (64,67,72))),
            )
            ms = 620
        elif st == 2:
            bars = (
                ("C Major (До мажор)", (48, 52, 55), ((60,64,67), (60,64,67), (60,64,67), (60,64,67))),
                ("F Major (Фа мажор)", (41, 45, 48), ((60,65,69), (60,65,69), (60,65,69), (60,64,67))),
                ("G7 (Соль септаккорд)", (43, 47, 53), ((60,64,67), (59,62,67), (60,64,67), (59,62,67))),
                ("C Major (До мажор)", (48, 52, 55), ((60,64,67), (60,64,67), (60,64,67), (60,64,67))),
            )
            ms = 580
        else:
            bars = (
                ("A Minor (Ля минор)", (45, 48, 52), ((60,64,69), (64,69,72), (69,72,76), (64,69,74))),
                ("F Major (Фа мажор)", (41, 45, 48), ((65,69,72), (60,65,69), (60,65,69), (60,65,69))),
                ("C Major (До мажор)", (48, 52, 55), ((60,64,67), (60,64,67), (60,64,67), (60,64,67))),
                ("G Major (Соль мажор)", (43, 47, 50), ((59,62,67), (59,62,67), (62,67,71), (62,67,69))),
            )
            ms = 640
        out = []
        for cname, bass_ch, beat_chords in bars:
            if mode == 0:
                # Классический: левая рука — аккорд (3 ноты), правая рука — мелодия (1 нота)
                lh_use = bass_ch
                rh_use = tuple((bc[-1],) for bc in beat_chords)
            else:
                # Аккордами: левая рука — 1 басовая нота в ритм, правая рука — мелодия аккордами (3 ноты)
                lh_use = (bass_ch[0],)
                rh_use = beat_chords
            out.append((cname, lh_use, rh_use))
        return out, ms

    def _jam_start(self):
        self.jam_running = True; self.jam_step = 0; self.jam_roll.start_anim(); self._jam_tick()
        _, ms = self._jam_prog(); self.jam_tmr.start(ms)

    def _jam_stop(self):
        self.jam_running = False; self.jam_tmr.stop(); self.jam_roll.stop_anim()
        kb = getattr(self.win, "keyboard", None)
        if kb is not None and hasattr(kb, "set_active_notes"):
            try: kb.set_active_notes(set(), set(), set())
            except Exception: pass

    def _jam_tick(self):
        if not self.jam_running or self.tabs.currentIndex() != 5:
            self._jam_stop(); return
        prog, _ = self._jam_prog()
        bar = (self.jam_step // 4) % len(prog)
        beat = self.jam_step % 4
        cname, chord_keys, mel_notes = prog[bar]
        self.jam_step += 1
        self.jam_roll.phase = 0.0

        lo, hi, _ = _get_kb_range_and_geom(self.win, self)
        shift = 0
        target_ch = set((n + shift) for n in chord_keys if lo <= (n + shift) <= hi)
        self.jam_safe_pcs = set(x % 12 for x in target_ch)

        kb = getattr(self.win, "keyboard", None)
        if kb is not None and hasattr(kb, "set_active_notes"):
            try: kb.set_active_notes(target_ch, target_ch, set())
            except Exception: pass

        cur_beat_notes = mel_notes[beat]
        lh_notes = target_ch
        rh_notes = set(n for n in cur_beat_notes if lo <= n <= hi)
        hl_notes = lh_notes | rh_notes
        if beat == 0:
            for bn in lh_notes:
                self._play_note(bn, 0.42)
        for mn in cur_beat_notes:
            self._play_note(mn, 0.42)
        if kb is not None and hasattr(kb, "set_active_notes"):
            try: kb.set_active_notes(hl_notes, hl_notes, set())
            except Exception: pass
        self.jam_safe_pcs = set(x % 12 for x in hl_notes)
        ns_txt = " + ".join(_nlabel(x) for x in sorted(hl_notes))
        self.lbl_j_chord.setText(f"🎵 {cname}  [ {ns_txt} ]   {'● ' * (beat + 1)}{'○ ' * (3 - beat)}")

    def _build_steps_for(self, r: int, is_min: bool):
        third = r + (3 if is_min else 4)
        fifth = r + 7
        oct_n = r + 12
        pat = self.sm_pat_cb.currentIndex()
        if pat == 0: return ((r,), (), (), ())
        elif pat == 1: return ((r,), (fifth,), (r,), (fifth,))
        elif pat == 2: return ((r,), (third, fifth), (third, fifth), (r,))
        return ((r,), (fifth,), (oct_n,), (fifth,))

    def _smart_pattern_steps(self):
        return self._build_steps_for(getattr(self, "sm_root", 48), getattr(self, "sm_is_min", False))

    def _harmonize_rh_note(self, mel_m: int, root_pc: int, is_min: bool):
        if not getattr(self, "sm_rh_chord_btn", None) or not self.sm_rh_chord_btn.isChecked():
            return (mel_m,)
        # Строим аккорд под мелодической нотой так, чтобы мелодия звучала верхним голосом
        ivs = (0, 3, 7) if is_min else (0, 4, 7)
        tones = []
        for iv in ivs:
            n = mel_m - 12
            while (n % 12) != ((root_pc + iv) % 12):
                n += 1
            if n < mel_m - 2:
                tones.append(n)
        tones.append(mel_m)
        return tuple(sorted(set(tones))[-3:])

    def _sm_cands_for_notes(self, notes_list):
        # Анализируем все ноты такта и подбираем 3 лучших варианта гармонии (классический, лирический минор, яркий)
        pcs = set(n % 12 for n in notes_list)
        all_chords = (
            ("C", "C Major (До мажор)", 48, False, set((0, 4, 7))),
            ("Am", "A Minor (Ля минор)", 45, True, set((9, 0, 4))),
            ("F", "F Major (Фа мажор)", 41, False, set((5, 9, 0))),
            ("G7", "G7 (Соль септаккорд)", 43, False, set((7, 11, 2, 5))),
            ("Dm", "D Minor (Ре минор)", 50, True, set((2, 5, 9))),
            ("Em", "E Minor (Ми минор)", 52, True, set((4, 7, 11))),
            ("Cmaj7", "C Maj7 (До маж. септ)", 48, False, set((0, 4, 7, 11))),
            ("Fmaj7", "F Maj7 (Фа маж. септ)", 41, False, set((5, 9, 0, 4))),
        )
        scored = sorted(all_chords, key=lambda ch: (len(pcs & ch.__getitem__(4)), 1 if (notes_list.__getitem__(0) % 12) in ch.__getitem__(4) else 0), reverse=True)
        return scored[:3]

    def _sm_clear(self):
        self.sm_bars = list(); self.sm_cur_mel = list(); self.sm_play_bar = -1
        self.lbl_sm_chord.setText("🎹 Наиграйте мелодию правой рукой — программа подберёт аккорд, бас и ритм!")
        self.sm_roll.update()

    def _sm_cycle_bar_chord(self, bar_idx: int):
        bars = getattr(self, "sm_bars", list())
        if not (0 <= bar_idx < len(bars)): return
        b = bars.__getitem__(bar_idx)
        cands = b.get("cands", ())
        if not cands: return
        nxt_i = (b.get("cand_idx", 0) + 1) % len(cands)
        sym, cname, r, is_m, _ = cands.__getitem__(0).__getitem__(nxt_i)
        steps = self._build_steps_for(r, is_m)
        b["cand_idx"] = nxt_i; b["sym"] = sym; b["cname"] = cname; b["root"] = r; b["is_min"] = is_m
        b["steps"] = steps; b["bass_seq"] = [g if g else None for g in steps]
        self.sm_roll.update()
        self.lbl_sm_chord.setText(f"🔄 Такт {bar_idx + 1}: выбран вариант {sym} ({cname})")
        for i, mn in enumerate(b["mel"][:4]):
            rh_ch = self._harmonize_rh_note(mn, r % 12, is_m)
            for rn in rh_ch: QTimer.singleShot(i * 280, lambda p=rn: self._play_note(p, 0.25))
            for bn in steps[i % 4]: QTimer.singleShot(i * 280, lambda p=bn: self._play_note(p, 0.25))

    def _analyze_melody_note(self, m: int):
        if not hasattr(self, "sm_bars"): self.sm_bars = list()
        if not hasattr(self, "sm_cur_mel"): self.sm_cur_mel = list()
        self.sm_cur_mel.append(m)
        beat_in_bar = (len(self.sm_cur_mel) - 1) % 4
        if beat_in_bar == 0 or not self.sm_bars:
            bar_notes = list((m,))
            cands = self._sm_cands_for_notes(bar_notes)
            sym, cname, r, is_m, _ = cands.__getitem__(0)
            steps = self._build_steps_for(r, is_m)
            self.sm_bars.append({"sym": sym, "cname": cname, "root": r, "is_min": is_m, "mel": bar_notes, "cands": cands, "cand_idx": 0, "steps": steps, "bass_seq": [g if g else None for g in steps]})
        else:
            b = self.sm_bars[-1]
            b["mel"].append(m)
            cands = self._sm_cands_for_notes(b["mel"])
            sym, cname, r, is_m, _ = cands.__getitem__(0)
            steps = self._build_steps_for(r, is_m)
            b["sym"] = sym; b["cname"] = cname; b["root"] = r; b["is_min"] = is_m; b["cands"] = cands; b["cand_idx"] = 0
            b["steps"] = steps; b["bass_seq"] = [g if g else None for g in steps]

        cur_b = self.sm_bars[-1]
        r, is_m, sym, cname, steps = cur_b["root"], cur_b["is_min"], cur_b["sym"], cur_b["cname"], cur_b["steps"]
        self.sm_root = r; self.sm_is_min = is_m
        lo, hi, _ = _get_kb_range_and_geom(self.win, self)
        rh_harm = self._harmonize_rh_note(m, r % 12, is_m)
        all_hl = set(x for grp in steps for x in grp if lo <= x <= hi) | set(x for x in rh_harm if lo <= x <= hi)
        kb = getattr(self.win, "keyboard", None)
        if kb is not None and hasattr(kb, "set_active_notes"):
            try: kb.set_active_notes(all_hl, all_hl, set())
            except Exception: pass
        pat_str = " → ".join("+".join(_nlabel(x) for x in grp) for grp in steps if grp)
        self.lbl_sm_chord.setText(f"🎵 Такт {len(self.sm_bars)}: {sym} ({cname}) | Пр: {'+'.join(_nlabel(x) for x in rh_harm)} | Лев: [{pat_str}]")
        self.sm_roll.update()
        if self.sm_auto_btn.isChecked():
            for rn in rh_harm:
                if rn != m: self._play_note(rn, 0.34)
            for bn in steps[beat_in_bar]:
                self._play_note(bn, 0.36)

    def _sm_play_all(self):
        bars = getattr(self, "sm_bars", list())
        if not bars: return
        t_ms = 0
        for b_idx, b in enumerate(bars):
            QTimer.singleShot(t_ms, lambda bi=b_idx: (setattr(self, "sm_play_bar", bi), self.sm_roll.update()))
            for beat in range(4):
                if beat < len(b["mel"]):
                    for rn in self._harmonize_rh_note(b["mel"][beat], b["root"] % 12, b["is_min"]):
                        QTimer.singleShot(t_ms, lambda p=rn: self._play_note(p, 0.32))
                for bn in b["steps"][beat]:
                    QTimer.singleShot(t_ms, lambda p=bn: self._play_note(p, 0.32))
                t_ms += 360
        QTimer.singleShot(t_ms + 100, lambda: (setattr(self, "sm_play_bar", -1), self.sm_roll.update()))

    def _sm_export_to_main(self):
        bars = getattr(self, "sm_bars", [])
        if not bars:
            return
        try:
            from types import SimpleNamespace
            evs = []
            t = 0.0
            dt = 0.42
            for b in bars:
                for beat in range(4):
                    if beat < len(b["mel"]):
                        evs.append(SimpleNamespace(midi=int(b["mel"][beat]), start=t, time_seconds=t, duration=dt * 0.9, hand="right", velocity=95))
                    for bn in b["steps"][beat]:
                        evs.append(SimpleNamespace(midi=int(bn), start=t, time_seconds=t, duration=dt * 0.9, hand="left", velocity=82))
                    t += dt
            self.win.events = evs
            self._close_panel()
            for w_name in ("staff_view", "pianoroll", "roll", "keyboard"):
                wg = getattr(self.win, w_name, None)
                if wg is not None and hasattr(wg, "update"):
                    wg.update()
        except Exception:
            pass

    def on_midi_note_played(self, m: int):
        if getattr(self, '_is_demo_playing', False):
            return
        idx = self.tabs.currentIndex()
        if idx == 0:
            self.fall_canvas.on_note_hit(m)
        elif idx == 1 and self.echo_accept and self.echo_seq:
            if m == self.echo_seq.pop(0):
                if not self.echo_seq:
                    self.echo_accept = False
                    self.echo_score += self.echo_wave * 30
                    self.echo_wave += 1
                    pool = self._white_pool() if self.diff_cb.currentIndex() == 0 else list(range(60, 75))
                    self.echo_seq = list(random.choice(pool) for _ in range(self.echo_wave + 2))
                    self.lbl_e_msg.setText(_gt("echo_ok"))
                    QTimer.singleShot(900, self._play_echo)
            else:
                self.echo_accept = False; self.lbl_e_msg.setText(_gt("echo_err"))
        elif idx == 2 and self.sp_target is not None and m == self.sp_target:
            self.sp_score += 10; self._next_sprint_note()
        elif idx == 6 and m >= 48:
            self._analyze_melody_note(m)
        elif idx == 5 and self.jam_running and (m % 12) in self.jam_safe_pcs:
            self.jam_score += 5; self.lbl_j_stat.setText(f"{_gt('score')}: {self.jam_score} 🎶")
        elif idx == 4 and self.cm_target:
            target_match = (m in self.cm_target) or (self.cm_is_mem and (m % 12) in {x % 12 for x in self.cm_target})
            if target_match:
                matched_note = m if m in self.cm_target else next(x for x in self.cm_target if (x % 12) == (m % 12))
                self.cm_hit.add(matched_note)
                kb = getattr(self.win, "keyboard", None)
                if kb is not None and hasattr(kb, "set_active_notes"):
                    try: kb.set_active_notes(set(self.cm_hit), set(), set(self.cm_hit))
                    except Exception: pass
                self.lbl_c_prog.setText(f"✅ Нажато нот: {len(self.cm_hit)} / {len(self.cm_target)}")
                if self.cm_hit >= self.cm_target:
                    self.cm_score += 40 if (self.cm_is_mem and not self.cm_hinted) else 15
                    if not self.cm_queue:
                        lvl = int(self.settings.value("cm_lvl", 0))
                        self.settings.setValue("cm_lvl", (lvl + 1) % len(self._cm_levels()))
                        self.lbl_c_task.setText(f"🏆 ПОБЕДА! {self.cm_lvl_name} ПРОЙДЕН! Переход на следующий уровень...")
                        self.lbl_c_prog.setText("🎉 Все аккорды уровня сыграны по памяти!")
                        QTimer.singleShot(1400, lambda: self._cm_next(reset_level=True))
                    else:
                        QTimer.singleShot(600, self._cm_next)
            elif self.cm_is_mem:
                self.cm_lives -= 1
                if self.cm_lives <= 0:
                    self.lbl_c_task.setText(f"💔 Попытки закончились! Повторяем {self.cm_lvl_name} заново...")
                    QTimer.singleShot(1200, lambda: self._cm_next(reset_level=True))
                else:
                    hearts = "❤️" * self.cm_lives
                    self.lbl_c_prog.setText(f"❌ Не та нота! Осталось жизней: {hearts}")

    def _close_panel(self):
        self.fall_canvas.stop_game(); self.sp_tmr.stop(); self._jam_stop(); self.sm_roll.stop(); self.hide()
        w = self.window()
        for hw in getattr(w, "_v3_hidden_widgets", ()) if w is not None else ():
            try: hw.setVisible(True); hw.show()
            except Exception: pass

def attach_piano_games(win):
    def _open_game(tab_idx=0):
        if tab_idx == 6 and hasattr(win, '_v3_open_arranger'):
            win._v3_open_arranger()
            return
        for attr in ("_academy_panel", "_v3_school_dlg"):
            other = getattr(win, attr, None)
            if other is not None and other.isVisible():
                try:
                    if hasattr(other, "deactivate"): other.deactivate()
                    elif hasattr(other, "_close_panel"): other._close_panel()
                    else: other.hide()
                except Exception: pass
        gp = getattr(win, "_v3_games_panel", None)
        if gp is not None:
            try: gp.fall_canvas.stop_game(); gp.sp_tmr.stop(); gp.hide(); gp.setParent(None); gp.deleteLater()
            except Exception: pass
        gp = PianoGamesPanel(win, start_tab=tab_idx); win._v3_games_panel = gp
        cw = win.centralWidget() if hasattr(win, "centralWidget") else None
        lay = cw.layout() if cw is not None else None
        kb = getattr(win, "keyboard", None)
        if lay is not None:
            if not getattr(win, "_v3_hidden_widgets", None): win._v3_hidden_widgets = list()
            for i in range(lay.count()):
                wi = lay.itemAt(i).widget()
                if wi is not None and wi is not gp and wi is not kb and wi.isVisible():
                    wi.hide()
                    if wi not in win._v3_hidden_widgets: win._v3_hidden_widgets.append(wi)
            lay.insertWidget(0, gp, 1)
        gp.show()
        if tab_idx == 0: gp.fall_canvas.start_game(0)
        elif tab_idx == 1: gp._start_echo()
        elif tab_idx == 2: gp._start_sprint()
        elif tab_idx == 5: gp._jam_start()
        elif tab_idx == 6: gp.sm_roll.start()

    mb = win.menuBar() if hasattr(win, "menuBar") else None
    if mb is not None:
        cur_l = str(_game_lang() or "ru").lower()[:2]; ok_m = False
        for a in list(mb.actions()):
            if getattr(a, "_v3_is_games_menu", False) or ("🎮" in (a.text() or "")):
                if not ok_m and getattr(a, "_v3_lang", "") == cur_l: ok_m = True
                else: mb.removeAction(a)
        if not ok_m:
            gm = mb.addMenu(_gt("menu"))
            ga = gm.menuAction(); ga._v3_is_games_menu = True; ga._v3_lang = cur_l
            for lbl, idx in ((_gt("g_fall"), 0), (_gt("g_echo"), 1), (_gt("g_sprint"), 2), (_gt("g_hunter"), 3), (_gt("g_chords"), 4), (_gt("g_jam"), 5), (_gt("g_smart"), 6)):
                act = QAction(lbl, win); act.triggered.connect(lambda _c=False, k=idx: _open_game(k)); gm.addAction(act)

    ae = getattr(win, "audio", None)
    if ae is not None and hasattr(ae, "note_on") and not getattr(ae, "_v3_games_nh", False):
        ae._v3_games_nh = True; _o = ae.note_on
        def _gon(p, v=85, *a, **kw):
            r = _o(p, v, *a, **kw)
            gp = getattr(win, "_v3_games_panel", None)
            if gp is not None and gp.isVisible():
                try: gp.on_midi_note_played(int(p))
                except Exception: pass
            return r
        ae.note_on = _gon














