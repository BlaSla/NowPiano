import math
from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF, QSize, QEvent, QObject
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QLinearGradient, QRadialGradient,
    QFont, QPainterPath, QIcon, QPixmap
)
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton, QToolButton, QToolBar,
    QHBoxLayout, QVBoxLayout, QMenuBar, QSizePolicy, QGraphicsDropShadowEffect
)

V4_GLOBAL_QSS = """
QMainWindow {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #061436, stop:0.5 #0B2560, stop:1 #05112E);
    color: #F8FAFC;
    font-family: 'Segoe UI', sans-serif;
}
QMenuBar {
    background: rgba(6, 18, 48, 220);
    color: #E2E8F0;
    border-bottom: 1px solid rgba(56, 189, 248, 70);
    padding: 3px 10px;
    font-size: 13px;
}
QMenuBar::item {
    background: transparent;
    color: #E2E8F0;
    padding: 5px 12px;
    border-radius: 8px;
}
QMenuBar::item:selected {
    background: rgba(37, 99, 235, 160);
    color: #FFFFFF;
}
QMenu {
    background-color: #0B1E4A;
    color: #F8FAFC;
    border: 1px solid rgba(255, 255, 255, 28);
    border-radius: 10px;
    padding: 6px;
}
QMenu::item {
    padding: 7px 26px 7px 28px;
    border-radius: 6px;
}
QMenu::item:selected {
    background-color: #1D4ED8;
    color: #FFFFFF;
}
QToolBar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(14, 42, 102, 235), stop:1 rgba(7, 23, 58, 245));
    border: none;
    border-radius: 14px;
    margin: 4px 10px;
    padding: 6px 12px;
    spacing: 8px;
}
QToolBar QToolButton, QToolBar QPushButton {
    background: qradialgradient(cx:0.5, cy:0.35, radius:0.75, stop:0 #1E4EAD, stop:0.65 #0E2B6B, stop:1 #071942);
    color: #F8FAFC;
    border: none;
    border-radius: 18px;
    min-width: 34px;
    min-height: 34px;
    padding: 2px 6px;
    font-weight: 700;
    font-size: 13px;
}
QToolBar QToolButton:hover, QToolBar QPushButton:hover {
    background: qradialgradient(cx:0.5, cy:0.35, radius:0.75, stop:0 #3B82F6, stop:0.7 #1D4ED8, stop:1 #0F2E7A);
    border: 1.8px solid #BAE6FD;
    color: #FFFFFF;
}
QToolBar QToolButton:pressed, QToolBar QToolButton:checked, QToolBar QPushButton:checked {
    background: qradialgradient(cx:0.5, cy:0.4, radius:0.75, stop:0 #38BDF8, stop:1 #0284C7);
    border: 2px solid #E0F2FE;
    color: #FFFFFF;
}

QToolBar QSpinBox, QSpinBox {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid rgba(255, 255, 255, 35);
    border-radius: 10px;
    padding: 3px 22px 3px 10px;
    font-weight: 700;
    font-size: 13px;
}
QToolBar QSpinBox::up-button, QSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 18px;
    background-color: #F1F5F9;
    border-left: 1px solid #CBD5E1;
    border-bottom: 1px solid #CBD5E1;
    border-top-right-radius: 9px;
}
QToolBar QSpinBox::down-button, QSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 18px;
    background-color: #F1F5F9;
    border-left: 1px solid #CBD5E1;
    border-bottom-right-radius: 9px;
}
QToolBar QSpinBox::up-button:hover, QToolBar QSpinBox::down-button:hover,
QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background-color: #E0F2FE;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #071942;
    border: 1px solid #1E40AF;
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284C7, stop:1 #38BDF8);
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, stop:0 #FFFFFF, stop:0.6 #38BDF8, stop:1 #0284C7);
    border: 1.5px solid #BAE6FD;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
}
QStatusBar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0A2259, stop:1 #04102B);
    color: #E2E8F0;
    border-top: 1px solid rgba(56, 189, 248, 95);
    padding: 2px 12px;
    font-weight: 600;
}
"""

def _make_vector_icon(kind: str, size: int = 24) -> QIcon:
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    c_main = QColor("#E0F2FE")
    c_acc = QColor("#38BDF8")
    p.setPen(QPen(c_main, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))

    if kind == "home":
        path = QPainterPath()
        path.moveTo(size * 0.5, size * 0.16)
        path.lineTo(size * 0.86, size * 0.48)
        path.lineTo(size * 0.74, size * 0.48)
        path.lineTo(size * 0.74, size * 0.84)
        path.lineTo(size * 0.26, size * 0.84)
        path.lineTo(size * 0.26, size * 0.48)
        path.lineTo(size * 0.14, size * 0.48)
        path.closeSubpath()
        p.fillPath(path, QColor(56, 189, 248, 90))
        p.drawPath(path)
    elif kind == "score":
        p.drawRoundedRect(QRectF(size * 0.22, size * 0.16, size * 0.56, size * 0.68), 3, 3)
        for y in (0.34, 0.48, 0.62):
            p.drawLine(QPointF(size * 0.32, size * y), QPointF(size * 0.68, size * y))
    elif kind == "eye":
        path = QPainterPath()
        path.moveTo(size * 0.12, size * 0.5)
        path.quadTo(size * 0.5, size * 0.18, size * 0.88, size * 0.5)
        path.quadTo(size * 0.5, size * 0.82, size * 0.12, size * 0.5)
        p.drawPath(path)
        p.setBrush(c_acc)
        p.drawEllipse(QPointF(size * 0.5, size * 0.5), size * 0.13, size * 0.13)
    elif kind == "midi":
        heights = (0.28, 0.58, 0.80, 0.45, 0.68, 0.32)
        for idx, h in enumerate(heights):
            x = size * (0.20 + idx * 0.12)
            p.drawLine(QPointF(x, size * (0.5 - h * 0.4)), QPointF(x, size * (0.5 + h * 0.4)))
    elif kind == "school":
        cap = QPainterPath()
        cap.moveTo(size * 0.5, size * 0.20)
        cap.lineTo(size * 0.88, size * 0.38)
        cap.lineTo(size * 0.5, size * 0.56)
        cap.lineTo(size * 0.12, size * 0.38)
        cap.closeSubpath()
        p.fillPath(cap, QColor(56, 189, 248, 90))
        p.drawPath(cap)
        p.drawLine(QPointF(size * 0.28, size * 0.48), QPointF(size * 0.28, size * 0.72))
        p.drawLine(QPointF(size * 0.72, size * 0.48), QPointF(size * 0.72, size * 0.72))
        p.drawLine(QPointF(size * 0.28, size * 0.72), QPointF(size * 0.72, size * 0.72))
    elif kind == "solf":
        p.setBrush(c_main)
        p.drawEllipse(QPointF(size * 0.34, size * 0.72), size * 0.11, size * 0.08)
        p.drawEllipse(QPointF(size * 0.66, size * 0.66), size * 0.11, size * 0.08)
        p.drawLine(QPointF(size * 0.43, size * 0.72), QPointF(size * 0.43, size * 0.26))
        p.drawLine(QPointF(size * 0.75, size * 0.66), QPointF(size * 0.75, size * 0.20))
        p.drawLine(QPointF(size * 0.43, size * 0.26), QPointF(size * 0.75, size * 0.20))
    elif kind == "games":
        p.drawRoundedRect(QRectF(size * 0.16, size * 0.30, size * 0.68, size * 0.42), 8, 8)
        p.drawLine(QPointF(size * 0.32, size * 0.44), QPointF(size * 0.32, size * 0.58))
        p.drawLine(QPointF(size * 0.25, size * 0.51), QPointF(size * 0.39, size * 0.51))
        p.setBrush(c_acc)
        p.drawEllipse(QPointF(size * 0.66, size * 0.47), 2.0, 2.0)
        p.drawEllipse(QPointF(size * 0.72, size * 0.55), 2.0, 2.0)
    elif kind == "cup":
        p.drawRoundedRect(QRectF(size * 0.30, size * 0.20, size * 0.40, size * 0.36), 4, 4)
        p.drawLine(QPointF(size * 0.50, size * 0.56), QPointF(size * 0.50, size * 0.78))
        p.drawLine(QPointF(size * 0.34, size * 0.78), QPointF(size * 0.66, size * 0.78))
    elif kind == "settings":
        p.drawEllipse(QPointF(size * 0.5, size * 0.5), size * 0.26, size * 0.26)
        p.drawEllipse(QPointF(size * 0.5, size * 0.5), size * 0.10, size * 0.10)
    else:
        p.drawEllipse(QPointF(size * 0.5, size * 0.5), size * 0.32, size * 0.32)
        p.drawLine(QPointF(size * 0.5, size * 0.44), QPointF(size * 0.5, size * 0.68))
        p.drawPoint(QPointF(size * 0.5, size * 0.33))
    p.end()
    return QIcon(pm)
class _V4NeonHeader(QFrame):
    def __init__(self, win):
        super().__init__(win)
        self.win = win.window() if hasattr(win, "window") else win
        self.setFixedHeight(74)
        self.setObjectName("v4_neon_header")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 6, 18, 6)
        lay.setSpacing(10)

        # Left Brand Logo Badge
        brand = QWidget(self)
        brand.setFixedWidth(185)
        bl = QHBoxLayout(brand)
        bl.setContentsMargins(2, 0, 4, 0)
        bl.setSpacing(8)

        clef_lbl = QLabel("\U0001D11E", brand)
        clef_lbl.setStyleSheet(
            "font-size: 40px; color: #7DD3FC; background: qradialgradient(cx:0.5, cy:0.5, radius:0.55, "
            "stop:0 rgba(56,189,248,130), stop:1 rgba(15,23,42,0)); padding: 0 4px;"
        )
        title_lbl = QLabel("<b>Now</b><span style='color:#7DD3FC;'>Piano</span>", brand)
        title_lbl.setStyleSheet("font-size: 22px; color: #FFFFFF; letter-spacing: 0.5px; background: transparent;")
        bl.addWidget(clef_lbl)
        bl.addWidget(title_lbl)
        bl.addStretch(1)
        lay.addWidget(brand)

        # Top Navigation Tiles (linked directly to existing menu actions)
        nav_specs = [
            ("Открыть", "home", "Файл"),
            ("Партитура", "score", "Партитура"),
            ("Вид", "eye", "Вид"),
            ("MIDI", "midi", "MIDI"),
            ("Тренировка", "school", "Тренировка"),
            
            
        ]
        self.nav_btns = []
        for idx, (label, ikind, menu_kw) in enumerate(nav_specs):
            btn = QToolButton(self)
            btn.setText(label)
            btn.setIcon(_make_vector_icon(ikind, 22))
            btn.setIconSize(QSize(22, 22))
            btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            btn.setCheckable(True)
            btn.setChecked(idx == 0)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedSize(82, 58)
            btn.setStyleSheet(
                "QToolButton{background: rgba(15, 45, 110, 140); color: #E2E8F0; border: none; "
                "border-radius: 12px; padding: 4px 4px; font-size: 11px; font-weight: 600;}"
                "QToolButton:hover{background: rgba(37, 99, 235, 180); border-color: #7DD3FC; color: #FFFFFF;}"
                "QToolButton:checked{background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #2563EB,stop:1 #1D4ED8); "
                "border: 1.5px solid #7DD3FC; color: #FFFFFF;}"
            )
            btn.clicked.connect(lambda checked, b=btn, mk=menu_kw: self._on_nav_click(b, mk))
            lay.addWidget(btn)
            self.nav_btns.append(btn)

        lay.addStretch(1)

        # Right Slogan + Decorative Grand Piano Silhouette
        motto = QLabel("<i>Учитесь. Играйте. Развивайтесь!</i>", self)
        motto.setStyleSheet("color: #E0F2FE; font-size: 13px; font-weight: 600; background: transparent; padding-left: 16px; padding-right: 130px; font-size: 13px; color: #FFFFFF;")
        lay.addWidget(motto)

    def _on_nav_click(self, clicked_btn, menu_kw):
        for b in self.nav_btns:
            b.setChecked(b is clicked_btn)
        if not menu_kw:
            return
        mb = self.win.menuBar() if hasattr(self.win, "menuBar") else None
        if mb:
            for act in mb.actions():
                act_t = (act.text() or "").replace("&", "").lower()
                is_file_match = (menu_kw.lower() == "файл" and any(x in act_t for x in ("файл", "file", "文件")))
                if is_file_match or menu_kw.lower() in act_t:
                    m = act.menu()
                    if m:
                        if menu_kw.lower() == "файл":
                            for sub in m.actions():
                                st = (sub.text() or "").replace("&", "").lower()
                                if any(k in st for k in ("открыть", "open", "打开", "загрузить")):
                                    sub.trigger()
                                    return
                            if m.actions():
                                m.actions()[0].trigger()
                                return
                        pos = clicked_btn.mapToGlobal(QPointF(0, clicked_btn.height()).toPoint())
                        m.popup(pos)
                    else:
                        act.trigger()
                    break

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = float(self.width()), float(self.height())

        # 1. Deep midnight-blue cosmic gradient
        bg = QLinearGradient(0.0, 0.0, w, 0.0)
        bg.setColorAt(0.0, QColor("#040E29"))
        bg.setColorAt(0.18, QColor("#0A2563"))
        bg.setColorAt(0.50, QColor("#061742"))
        bg.setColorAt(0.82, QColor("#0B2A70"))
        bg.setColorAt(1.0, QColor("#030B21"))
        p.fillRect(QRectF(0.0, 0.0, w, h), bg)

        # 2. Left & right radial neon aura glows
        aura_l = QRadialGradient(75.0, h * 0.5, 145.0)
        aura_l.setColorAt(0.0, QColor(56, 189, 248, 95))
        aura_l.setColorAt(0.55, QColor(37, 99, 235, 45))
        aura_l.setColorAt(1.0, QColor(37, 99, 235, 0))
        p.fillRect(QRectF(0.0, 0.0, 260.0, h), aura_l)

        aura_r = QRadialGradient(w - 170.0, h * 0.45, 210.0)
        aura_r.setColorAt(0.0, QColor(56, 189, 248, 105))
        aura_r.setColorAt(0.5, QColor(29, 78, 216, 55))
        aura_r.setColorAt(1.0, QColor(29, 78, 216, 0))
        p.fillRect(QRectF(max(0.0, w - 420.0), 0.0, 420.0, h), aura_r)

        # 3. Flowing luminous silk ribbons (left and right waves like reference)
        for alpha, width_p, y_shift in ((35, 7.0, 0.0), (85, 3.2, 0.0), (190, 1.4, -0.5)):
            p.setPen(QPen(QColor(125, 211, 252, alpha), width_p, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(Qt.BrushStyle.NoBrush)

            # Left wave behind logo
            wl = QPainterPath()
            wl.moveTo(0.0, h * 0.78 + y_shift)
            wl.cubicTo(65.0, h * 0.22 + y_shift, 135.0, h * 0.88 + y_shift, 215.0, h * 0.42 + y_shift)
            p.drawPath(wl)

            # Right sweeping luminous wave under slogan & notes
            wr = QPainterPath()
            wr.moveTo(max(220.0, w - 210.0), h * 0.86 + y_shift)
            wr.cubicTo(w - 150.0, h * 0.92 + y_shift, w - 115.0, h * 0.14 + y_shift, w - 65.0, h * 0.24 + y_shift)
            wr.cubicTo(w - 75.0, h * 0.32 + y_shift, w - 35.0, h * 0.76 + y_shift, w, h * 0.62 + y_shift)
            p.drawPath(wr)

        # 4. Subtle faint staff lines & sparkling stars on right side
        p.setPen(QPen(QColor(147, 197, 253, 28), 0.9))
        for si in range(5):
            sy = h * 0.28 + si * 6.5
            p.drawLine(QPointF(max(240.0, w - 360.0), sy), QPointF(w - 15.0, sy))

        stars = [
            (28.0, 16.0, 2.2), (145.0, 14.0, 1.8), (185.0, 58.0, 1.6),
            (w - 320.0, 22.0, 2.0), (w - 265.0, 52.0, 2.5), (w - 230.0, 15.0, 1.7),
            (w - 140.0, 58.0, 2.0), (w - 55.0, 18.0, 2.3), (w - 24.0, 48.0, 1.6),
        ]
        p.setPen(Qt.PenStyle.NoPen)
        for sx, sy, sr in stars:
            if 0.0 <= sx <= w:
                p.setBrush(QColor(224, 242, 254, 190))
                p.drawEllipse(QPointF(sx, sy), sr, sr)
                p.setBrush(QColor(56, 189, 248, 75))
                p.drawEllipse(QPointF(sx, sy), sr * 2.4, sr * 2.4)

        # 5. Glowing floating eighth notes on the right (like reference)
        def _draw_neon_note(nx, ny, sc, beamed=False):
            p.save()
            p.translate(nx, ny)
            p.scale(sc, sc)
            # Soft cyan glow
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(56, 189, 248, 70))
            p.drawEllipse(QPointF(-2.0, 8.0), 8.5, 6.5)
            # Note head
            p.setBrush(QColor("#BAE6FD"))
            p.drawEllipse(QPointF(-2.0, 8.0), 5.2, 3.8)
            p.setPen(QPen(QColor("#E0F2FE"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(2.5, 8.0), QPointF(2.5, -14.0))
            if beamed:
                p.setBrush(QColor(56, 189, 248, 70))
                p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(QPointF(14.0, 5.0), 8.5, 6.5)
                p.setBrush(QColor("#BAE6FD"))
                p.drawEllipse(QPointF(14.0, 5.0), 5.2, 3.8)
                p.setPen(QPen(QColor("#E0F2FE"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(QPointF(18.5, 5.0), QPointF(18.5, -17.0))
                beam = QPainterPath()
                beam.moveTo(2.5, -14.0); beam.lineTo(18.5, -17.0)
                beam.lineTo(18.5, -12.5); beam.lineTo(2.5, -9.5)
                beam.closeSubpath()
                p.fillPath(beam, QColor("#E0F2FE"))
            else:
                flag = QPainterPath()
                flag.moveTo(2.5, -14.0)
                flag.cubicTo(11.0, -11.0, 12.0, -3.0, 6.0, 1.0)
                p.drawPath(flag)
            p.restore()

        if w > 720:
            _draw_neon_note(w - 115.0, h * 0.42, 0.95, beamed=True)
            _draw_neon_note(w - 82.0, h * 0.62, 0.78, beamed=False)

        # Bottom luminous cyan border
        p.setPen(QPen(QColor("#38BDF8"), 1.6))
        p.drawLine(QPointF(0.0, h - 1.0), QPointF(w, h - 1.0))
        p.end()

class _V4CollapsibleSidebar(QFrame):
    def __init__(self, win, on_toggle_cb):
        super().__init__(win)
        self.win = win.window() if hasattr(win, "window") else win
        self.on_toggle_cb = on_toggle_cb
        self.expanded = False  # Auto-collapsed by default so score width matches keyboard 1:1
        self.setObjectName("v4_sidebar")
        self.setStyleSheet(
            "QFrame#v4_sidebar { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #0A2563,stop:1 #051336); "
            "border-right: 1px solid rgba(255, 255, 255, 24); }"
        )
        lay = QVBoxLayout(self)
        lay.setContentsMargins(5, 8, 5, 8)
        lay.setSpacing(7)

        self.toggle_btn = QPushButton("»", self)
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.setFixedHeight(30)
        self.toggle_btn.setStyleSheet(
            "QPushButton{background:#0F3482;color:#7DD3FC;border: none;border-radius:8px;font-weight:800;font-size:15px;}"
            "QPushButton:hover{background:#1D4ED8;color:#FFFFFF;}"
        )
        self.toggle_btn.clicked.connect(self.toggle)
        lay.addWidget(self.toggle_btn)

        self.items = [
            ("Обучение", "school", ("обучение", "academy")),
            ("Сольфеджио", "solf", ("сольфеджио", "solfeggio")),
            ("Школа", "school", ("школа", "school")),
            ("Игры", "games", ("игры", "games")),
            ("Пианист-виртуоз", "cup", ("пианист", "виртуоз", "hanon")),
            ("Настройки", "settings", ("настройки", "settings")),
            ("О программе", "info", ("справка", "help")),
        ]
        self.btns = []
        for title, ikind, kw in self.items:
            b = QPushButton(self)
            b.setIcon(_make_vector_icon(ikind, 26))
            b.setIconSize(QSize(24, 24))
            b.setToolTip(title)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(36)
            b.setStyleSheet(
                "QPushButton{background:rgba(15,48,118,170);color:#F1F5F9;border: none;"
                "border-radius:10px;padding:4px 8px;text-align:left;font-weight:600;font-size:12px;}"
                "QPushButton:hover{background:#2563EB;border-color:#7DD3FC;color:#FFFFFF;}"
            )
            b.clicked.connect(lambda checked=False, k=kw, btn=b: self._trigger_menu(k, btn))
            lay.addWidget(b)
            self.btns.append((b, title))

        lay.addStretch(1)
        self._apply_state()

    def _trigger_menu(self, kws, btn=None):
        if isinstance(kws, str):
            kws = (kws,)
        mb = self.win.menuBar() if hasattr(self.win, "menuBar") else None
        if not mb:
            return
        matched = False
        for act in mb.actions():
            at = (act.text() or "").replace("&", "").strip().lower()
            if any(k in at for k in kws):
                m = act.menu()
                if m:
                    for sub_a in list(m.actions()):
                        st_low = (sub_a.text() or "").replace("&", "").strip().lower()
                        if any(w in st_low for w in ("тема", "theme", "оформлен", "主题")):
                            sub_a.setVisible(False)
                            m.removeAction(sub_a)
                    anchor = btn if btn is not None else self; pos = anchor.mapToGlobal(QPointF(anchor.width() + 4, 0).toPoint())
                    m.popup(pos)
                else:
                    act.trigger()
                matched = True
                break
        if not matched:
            for act in mb.actions():
                m = act.menu()
                if m:
                    for sub in m.actions():
                        st = (sub.text() or "").replace("&", "").strip().lower()
                        if any(k in st for k in kws):
                            sub.trigger()
                            matched = True
                            break
                if matched:
                    break
        if self.expanded:
            QTimer.singleShot(250, lambda: self.set_expanded(False))
    def set_expanded(self, state: bool):
        self.expanded = bool(state)
        self._apply_state()
        if callable(self.on_toggle_cb):
            self.on_toggle_cb()

    def toggle(self):
        self.set_expanded(not self.expanded)

    def _apply_state(self):
        if self.expanded:
            self.setFixedWidth(168)
            self.toggle_btn.setText("«  Свернуть")
            for b, title in self.btns:
                b.setText("  " + title)
        else:
            self.setFixedWidth(44)
            self.toggle_btn.setText("»")
            for b, _ in self.btns:
                b.setText("")


class _V4Button3DFilter(QObject):
    def _draw_symbol(self, p: QPainter, kind: str, cx: float, cy: float, r: float):
        for off_y, col in ((1.4, QColor(0, 15, 45, 130)), (0.0, QColor("#FFFFFF"))):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(col)
            if kind == "play":
                path = QPainterPath()
                path.moveTo(cx - r * 0.32, cy - r * 0.44 + off_y)
                path.lineTo(cx + r * 0.46, cy + off_y)
                path.lineTo(cx - r * 0.32, cy + r * 0.44 + off_y)
                path.closeSubpath()
                p.drawPath(path)
            elif kind == "pause":
                bw, bh = r * 0.24, r * 0.78
                p.drawRoundedRect(QRectF(cx - r * 0.36, cy - bh * 0.5 + off_y, bw, bh), 2.0, 2.0)
                p.drawRoundedRect(QRectF(cx + r * 0.12, cy - bh * 0.5 + off_y, bw, bh), 2.0, 2.0)
            elif kind == "stop":
                sz = r * 0.72
                p.drawRoundedRect(QRectF(cx - sz * 0.5, cy - sz * 0.5 + off_y, sz, sz), 2.5, 2.5)
            elif kind == "prev":
                bar_w, bh = r * 0.16, r * 0.76
                p.drawRoundedRect(QRectF(cx - r * 0.42, cy - bh * 0.5 + off_y, bar_w, bh), 1.5, 1.5)
                path = QPainterPath()
                path.moveTo(cx + r * 0.42, cy - r * 0.40 + off_y)
                path.lineTo(cx - r * 0.20, cy + off_y)
                path.lineTo(cx + r * 0.42, cy + r * 0.40 + off_y)
                path.closeSubpath()
                p.drawPath(path)
            elif kind == "rec":
                p.drawEllipse(QPointF(cx, cy + off_y), r * 0.40, r * 0.40)
            elif kind == "loop":
                pen = QPen(col, 2.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
                p.setPen(pen)
                p.setBrush(Qt.BrushStyle.NoBrush)
                arc_r = QRectF(cx - r * 0.42, cy - r * 0.34 + off_y, r * 0.84, r * 0.68)
                p.drawArc(arc_r, 30 * 16, 280 * 16)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(col)
                arr = QPainterPath()
                arr.moveTo(cx + r * 0.44, cy - r * 0.10 + off_y)
                arr.lineTo(cx + r * 0.22, cy - r * 0.32 + off_y)
                arr.lineTo(cx + r * 0.52, cy - r * 0.34 + off_y)
                arr.closeSubpath()
                p.drawPath(arr)
            elif kind == "broom":
                pen = QPen(col, 2.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
                p.setPen(pen)
                p.drawLine(QPointF(cx + r * 0.40, cy - r * 0.42 + off_y), QPointF(cx - r * 0.05, cy + r * 0.03 + off_y))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(col)
                br = QPainterPath()
                br.moveTo(cx - r * 0.16, cy - r * 0.06 + off_y)
                br.lineTo(cx + r * 0.08, cy + r * 0.18 + off_y)
                br.lineTo(cx - r * 0.18, cy + r * 0.46 + off_y)
                br.lineTo(cx - r * 0.44, cy + r * 0.20 + off_y)
                br.closeSubpath()
                p.drawPath(br)

    def _detect_kind(self, obj):
        oname = (obj.objectName() or "").lower()
        txt = (obj.text() or "").strip().lower()
        tip = (obj.toolTip() or "").lower()
        all_s = f"{oname} {txt} {tip}"
        if any(k in all_s for k in ("clear", "очист", "清空")): return "broom"
        if any(k in all_s for k in ("rec", "запис", "●", "⏺")): return "rec"
        if any(k in all_s for k in ("loop", "повтор", "цикл", "🔁")): return "loop"
        if any(k in all_s for k in ("stop", "стоп", "■", "⏹")): return "stop"
        if any(k in all_s for k in ("prev", "начал", "start", "⏮", "|◀")): return "prev"
        if any(k in all_s for k in ("pause", "пауз", "⏸", "||")): return "pause"
        if any(k in all_s for k in ("play", "пуск", "игра", "воспроизв", "▶")): return "play"
        return None
    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Paint and isinstance(obj, (QPushButton, QToolButton)):
            p = QPainter(obj)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            W, H = float(obj.width()), float(obj.height())
            is_down = obj.isDown() or obj.isChecked()
            is_hover = obj.underMouse()
            kind = self._detect_kind(obj)
            is_round = (abs(W - H) <= 5.0 and W <= 46.0) or (kind is not None and W <= 46.0)

            if is_round:
                cx, cy = W * 0.5, H * 0.5
                R = min(W, H) * 0.5 - 1.0

                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(2, 8, 24, 150))
                p.drawEllipse(QPointF(cx, cy + 1.5), R, R)

                g_rim = QLinearGradient(cx - R, cy - R, cx + R, cy + R)
                g_rim.setColorAt(0.0, QColor("#FFFFFF"))
                g_rim.setColorAt(0.28, QColor("#94A3B8"))
                g_rim.setColorAt(0.55, QColor("#E2E8F0"))
                g_rim.setColorAt(0.82, QColor("#475569"))
                g_rim.setColorAt(1.0, QColor("#CBD5E1"))
                p.setPen(QPen(QColor("#1E293B"), 0.8))
                p.setBrush(g_rim)
                p.drawEllipse(QPointF(cx, cy), R, R)

                r_in = R - 3.0
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor("#0F172A"))
                p.drawEllipse(QPointF(cx, cy), r_in + 0.6, r_in + 0.6)

                dy = 1.0 if is_down else 0.0
                g_dome = QRadialGradient(cx, cy + r_in * 0.35 + dy, r_in * 1.15)
                if kind == "rec":
                    g_dome.setColorAt(0.0, QColor("#FF4D4D") if not is_down else QColor("#FCA5A5"))
                    g_dome.setColorAt(0.55, QColor("#DC2626"))
                    g_dome.setColorAt(1.0, QColor("#7F1D1D"))
                else:
                    if is_down:
                        g_dome.setColorAt(0.0, QColor("#7DD3FC"))
                        g_dome.setColorAt(0.55, QColor("#0284C7"))
                        g_dome.setColorAt(1.0, QColor("#0C4A6E"))
                    elif is_hover:
                        g_dome.setColorAt(0.0, QColor("#60A5FA"))
                        g_dome.setColorAt(0.55, QColor("#1D4ED8"))
                        g_dome.setColorAt(1.0, QColor("#1E3A8A"))
                    else:
                        g_dome.setColorAt(0.0, QColor("#38BDF8"))
                        g_dome.setColorAt(0.52, QColor("#0369A1"))
                        g_dome.setColorAt(1.0, QColor("#082F49"))
                p.setBrush(g_dome)
                p.drawEllipse(QPointF(cx, cy + dy), r_in, r_in)

                clip = QPainterPath()
                clip.addEllipse(QPointF(cx, cy + dy), r_in - 0.5, r_in - 0.5)
                p.save()
                p.setClipPath(clip)
                g_glass = QLinearGradient(cx, cy - r_in + dy, cx, cy + r_in * 0.15 + dy)
                g_glass.setColorAt(0.0, QColor(255, 255, 255, 195))
                g_glass.setColorAt(0.65, QColor(255, 255, 255, 55))
                g_glass.setColorAt(1.0, QColor(255, 255, 255, 0))
                p.setBrush(g_glass)
                p.drawEllipse(QPointF(cx, cy - r_in * 0.42 + dy), r_in * 0.88, r_in * 0.62)
                p.setBrush(QColor(255, 255, 255, 165))
                p.drawEllipse(QPointF(cx - r_in * 0.34, cy - r_in * 0.52 + dy), 2.1, 1.3)
                p.drawEllipse(QPointF(cx - r_in * 0.14, cy - r_in * 0.60 + dy), 1.3, 0.9)
                p.restore()

                if kind is not None:
                    self._draw_symbol(p, kind, cx, cy + dy, r_in)
                elif not obj.icon().isNull():
                    pm = obj.icon().pixmap(17, 17)
                    p.drawPixmap(int(cx - 8.5), int(cy - 8.5 + dy), pm)
                elif obj.text().strip():
                    p.setPen(QColor("#FFFFFF"))
                    p.setFont(obj.font())
                    p.drawText(QRectF(0, dy, W, H), Qt.AlignmentFlag.AlignCenter, obj.text().strip())

                p.end()
                return True

            rad = 12.0
            dy = 2.0 if is_down else 0.0
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#040E26"))
            p.drawRoundedRect(QRectF(1.5, 3.0, W - 3.0, H - 3.5), rad, rad)
            cap_r = QRectF(1.5, 1.0 + dy, W - 3.0, H - 4.0)
            g_cap = QLinearGradient(cap_r.left(), cap_r.top(), cap_r.left(), cap_r.bottom())
            g_cap.setColorAt(0.0, QColor("#2563EB") if (is_hover or is_down) else QColor("#1E4FAD"))
            g_cap.setColorAt(1.0, QColor("#0F2D6E"))
            p.setPen(QPen(QColor("#7DD3FC") if (is_hover or is_down) else QColor("#38BDF8"), 1.5))
            p.setBrush(g_cap)
            p.drawRoundedRect(cap_r, rad, rad)
            ico = obj.icon()
            txt = (obj.text() or "").strip()
            p.setPen(QColor("#FFFFFF"))
            p.setFont(obj.font())
            if not ico.isNull() and txt and obj.height() >= 48:
                p.drawPixmap(int(cap_r.center().x() - 11), int(cap_r.top() + 6), ico.pixmap(22, 22))
                p.drawText(QRectF(cap_r.left() + 2, cap_r.top() + 28, cap_r.width() - 4, cap_r.height() - 30), Qt.AlignmentFlag.AlignCenter, txt)
            elif not ico.isNull() and txt:
                p.drawPixmap(int(cap_r.left() + 9), int(cap_r.center().y() - 9), ico.pixmap(18, 18))
                p.drawText(QRectF(cap_r.left() + 30, cap_r.top(), cap_r.width() - 34, cap_r.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, txt)
            elif not ico.isNull():
                p.drawPixmap(int(cap_r.center().x() - 9), int(cap_r.center().y() - 9), ico.pixmap(18, 18))
            elif txt:
                p.drawText(cap_r, Qt.AlignmentFlag.AlignCenter, txt)
            p.end()
            return True
        return False

def _style_v4_transport_buttons(win):
    if not hasattr(win, "_v4_btn3d_flt"):
        win._v4_btn3d_flt = _V4Button3DFilter(win)
    flt = win._v4_btn3d_flt

    tb = getattr(win, "_v4_tb", None) or next(iter(win.findChildren(QToolBar)), None)
    if tb is not None:
        for b in tb.findChildren((QPushButton, QToolButton)):
            oname = (b.objectName() or "").lower()
            txt = (b.text() or "").strip()
            if "clear" in oname or txt in ("Очистить", "Clear", "清空"):
                b.setStyleSheet("")
                b.setText("")
                b.setToolTip("Очистить")
            b.setMinimumSize(38, 38)
            b.setMaximumSize(38, 38)
            b.setFixedSize(38, 38)
            if not getattr(b, "_v4_3d_ok", False):
                b._v4_3d_ok = True
                b.installEventFilter(flt)
            b.update()

    for container in (getattr(win, "_v4_header", None), getattr(win, "_v4_sidebar", None)):
        if container is not None:
            for b in container.findChildren((QPushButton, QToolButton)):
                if not getattr(b, "_v4_3d_ok", False):
                    b._v4_3d_ok = True
                    b.installEventFilter(flt)
def attach_v4_skin(win):
    if getattr(win, "_v4_skin_applied", False):
        return
    win._v4_skin_applied = True
    win.setWindowTitle("NowPiano")
    win.setStyleSheet(V4_GLOBAL_QSS)

    # Style white score container with blue neon border & aligned width
    def _sync_score_and_keyboard():
        cw = win.centralWidget()
        mb = win.menuBar() if hasattr(win, "menuBar") else None; (mb.setFixedHeight(0), mb.hide()) if mb is not None else None; 
        if cw is None:
            return
        sv = getattr(win, "staff_view", None)
        kb = getattr(win, "keyboard_widget", None) or getattr(win, "piano_widget", None)
        if sv is not None:
            sv.setStyleSheet(
                "background-color: #FFFFFF; color: #0F172A; "
                "border: none; border-radius: 12px;"
            )
        # Ensure sidebar auto-collapses when score is active so left/right edges match keyboard
        sb = getattr(win, "_v4_sidebar", None)
        if sb is not None and cw.height() > 100:
            top_y = 0
            for ch in cw.children():
                if isinstance(ch, QWidget) and ch is not sb and ch.isVisible() and ch.height() > 40:
                    top_y = max(0, ch.y())
                    break
            hdr_h = getattr(win, "_v4_header").height() if getattr(win, "_v4_header", None) else 74; sb.setGeometry(0, hdr_h, sb.width(), max(120, cw.height() - hdr_h))
            tb_w = getattr(win, "_v4_tb", None)
            if tb_w is not None:
                tb_w.setGeometry(sb.width() + 6, hdr_h + 4, max(200, cw.width() - sb.width() - 14), tb_w.height())
            for ch in cw.children():
                if isinstance(ch, QWidget) and ch not in (sb, getattr(win, "_v4_header", None), tb_w) and ch.isVisible():
                    if ch.x() < sb.width():
                        ch.setGeometry(sb.width(), ch.y(), max(100, cw.width() - sb.width()), ch.height())
            sb.raise_()

    # Hide old top MenuBar cleanly
    mb = win.menuBar() if hasattr(win, "menuBar") else None
    if mb is not None:
        mb.setNativeMenuBar(False)
        mb.setFixedHeight(0)
        mb.hide()

    # Wrap centralWidget in a container: [V4Header] on top, [Sidebar | Original CentralWidget] below
    old_cw = win.centralWidget()
    if old_cw is not None and not getattr(win, "_v4_wrapped", False):
        win._v4_wrapped = True
        root_box = QWidget(win)
        root_vbox = QVBoxLayout(root_box)
        root_vbox.setContentsMargins(0, 0, 0, 0)
        root_vbox.setSpacing(0)

        hdr = _V4NeonHeader(root_box)
        win._v4_header = hdr
        root_vbox.addWidget(hdr)

        body_row = QHBoxLayout()
        body_row.setContentsMargins(0, 0, 0, 0)
        body_row.setSpacing(0)

        sb = _V4CollapsibleSidebar(root_box, None)
        win._v4_sidebar = sb
        body_row.addWidget(sb)

        right_col = QVBoxLayout()
        right_col.setContentsMargins(4, 4, 6, 4)
        right_col.setSpacing(4)

        tb = next(iter(win.findChildren(QToolBar)), None)
        if tb is not None:
            win.removeToolBar(tb)
            tb.setFloatable(False)
            tb.setMovable(False)
            tb.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            tb.setStyleSheet(
                "QToolBar { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #0A2563,stop:1 #051336); "
                "border: 1px solid rgba(255, 255, 255, 35); border-radius: 14px; padding: 5px 12px; spacing: 8px; }"
                "QToolBar QLabel { color: #E0F2FE; font-weight: 700; background: transparent; }" "QToolBar QSpinBox, QSpinBox {     background-color: #FFFFFF;     color: #0F172A;     border: 1px solid rgba(255, 255, 255, 35);     border-radius: 10px;     padding: 3px 22px 3px 10px;     font-weight: 700;     font-size: 13px; } QToolBar QSpinBox::up-button, QSpinBox::up-button {     subcontrol-origin: border;     subcontrol-position: top right;     width: 18px;     background-color: #F1F5F9;     border-left: 1px solid #CBD5E1;     border-bottom: 1px solid #CBD5E1;     border-top-right-radius: 9px; } QToolBar QSpinBox::down-button, QSpinBox::down-button {     subcontrol-origin: border;     subcontrol-position: bottom right;     width: 18px;     background-color: #F1F5F9;     border-left: 1px solid #CBD5E1;     border-bottom-right-radius: 9px; } QToolBar QSpinBox::up-button:hover, QToolBar QSpinBox::down-button:hover, QSpinBox::up-button:hover, QSpinBox::down-button:hover {     background-color: #E0F2FE; }"
            )
            right_col.addWidget(tb)
            tb.show()
            win._v4_tb = tb
            QTimer.singleShot(400, lambda t_b=tb: t_b.setStyleSheet(
                "QToolBar { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #0A2563,stop:1 #051336); "
                "border: 1px solid rgba(255, 255, 255, 35); border-radius: 14px; padding: 5px 12px; spacing: 8px; }"
                "QToolBar QLabel { color: #E0F2FE; font-weight: 700; background: transparent; }" "QToolBar QSpinBox, QSpinBox {     background-color: #FFFFFF;     color: #0F172A;     border: 1px solid rgba(255, 255, 255, 35);     border-radius: 10px;     padding: 3px 22px 3px 10px;     font-weight: 700;     font-size: 13px; } QToolBar QSpinBox::up-button, QSpinBox::up-button {     subcontrol-origin: border;     subcontrol-position: top right;     width: 18px;     background-color: #F1F5F9;     border-left: 1px solid #CBD5E1;     border-bottom: 1px solid #CBD5E1;     border-top-right-radius: 9px; } QToolBar QSpinBox::down-button, QSpinBox::down-button {     subcontrol-origin: border;     subcontrol-position: bottom right;     width: 18px;     background-color: #F1F5F9;     border-left: 1px solid #CBD5E1;     border-bottom-right-radius: 9px; } QToolBar QSpinBox::up-button:hover, QToolBar QSpinBox::down-button:hover, QSpinBox::up-button:hover, QSpinBox::down-button:hover {     background-color: #E0F2FE; }"
            ))

        old_cw.setParent(root_box)
        right_col.addWidget(old_cw, 1)
        body_row.addLayout(right_col, 1)
        root_vbox.addLayout(body_row, 1)

        win.setCentralWidget(root_box); QTimer.singleShot(120, lambda: _setup_88_keys(win)); QTimer.singleShot(120, lambda: _setup_88_keys(win))

    def _style_hand_plates():
        for attr, bg, brd in (
            ("chord_left_label", "rgba(4, 30, 38, 175)", "#34D399"),
            ("chord_right_label", "rgba(8, 24, 64, 175)", "#38BDF8"),
        ):
            lbl = getattr(win, attr, None)
            if lbl is not None:
                lbl.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
                lbl.setVisible(True)
                lbl.setMaximumHeight(34)
                lbl.setStyleSheet(
                    f"background-color: {bg}; color: #FFFFFF; border: 1.5px solid {brd}; "
                    "border-radius: 11px; padding: 4px 14px; font-weight: 800; font-size: 13px;"
                )
    _style_hand_plates()
    for _ms in (300, 900):
        QTimer.singleShot(_ms, _style_hand_plates)


def _setup_88_keys(win):
    for ch in win.findChildren(QWidget):
        if type(ch).__name__ == "PianoWidget" and not getattr(ch, "_v4_61_rendered", False):
            ch._v4_61_rendered = True
            _WHITE_PCS = (0, 2, 4, 5, 7, 9, 11)
            _BLACK_AFTER = {0: 1, 2: 3, 5: 6, 7: 8, 9: 10}

            def _v4_paint_61(ev, w_obj=ch):
                p = QPainter(w_obj)
                p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
                W, H = float(w_obj.width()), float(w_obj.height())
                # 61 keys: MIDI 36 (C2) .. 96 (C7) -> 36 white keys
                n_white = 36
                ww = W / n_white
                bw = ww * 0.60
                bh = H * 0.62

                # Collect active MIDI notes from PianoWidget or MainWindow
                active_r = set(getattr(w_obj, "right_notes", set()) or getattr(w_obj, "active_right", set()) or ())
                active_l = set(getattr(w_obj, "left_notes", set()) or getattr(w_obj, "active_left", set()) or ())
                active_any = set(getattr(w_obj, "pressed_notes", set()) or getattr(w_obj, "active_notes", set()) or ())
                for v in getattr(w_obj, "__dict__", {}).values():
                    if isinstance(v, (set, dict)) and len(v) < 30:
                        for k in v:
                            if isinstance(k, int) and 21 <= k <= 108:
                                active_any.add(k)

                # Draw 36 white keys (MIDI 36..96)
                white_midis = [m for m in range(36, 97) if (m % 12) in _WHITE_PCS]
                f_lbl = QFont("Segoe UI", max(7, min(9, int(ww * 0.42))), QFont.Weight.Bold)
                p.setFont(f_lbl)

                for i, midi in enumerate(white_midis):
                    x0 = i * ww
                    r = QRectF(x0, 0.0, ww, H - 1.0)
                    if midi in active_l:
                        fill = QColor("#34D399")
                    elif midi in active_r or midi in active_any:
                        fill = QColor("#38BDF8")
                    else:
                        fill = QColor("#FFFFFF")
                    p.setPen(QPen(QColor("#94A3B8"), 1.0))
                    p.setBrush(fill)
                    p.drawRoundedRect(r, 2.0, 2.0)

                    if midi % 12 == 0:
                        oct_num = (midi // 12) - 1
                        lbl = f"C{oct_num}"
                        br = QRectF(x0 + 2.0, H - 20.0, max(16.0, ww - 4.0), 15.0)
                        p.setPen(Qt.PenStyle.NoPen)
                        p.setBrush(QColor("#0284C7") if oct_num == 4 else QColor(226, 232, 240, 220))
                        p.drawRoundedRect(br, 3.0, 3.0)
                        p.setPen(QColor("#FFFFFF") if oct_num == 4 else QColor("#0F172A"))
                        p.drawText(br, Qt.AlignmentFlag.AlignCenter, lbl)

                # Draw 25 black keys
                for i, midi in enumerate(white_midis[:-1]):
                    pc = midi % 12
                    if pc in _BLACK_AFTER:
                        b_midi = midi + 1
                        bx = (i + 1) * ww - bw * 0.5
                        br = QRectF(bx, 0.0, bw, bh)
                        if b_midi in active_l:
                            bfill = QColor("#059669")
                        elif b_midi in active_r or b_midi in active_any:
                            bfill = QColor("#0284C7")
                        else:
                            bfill = QColor("#0F172A")
                        p.setPen(QPen(QColor("#020617"), 1.0))
                        p.setBrush(bfill)
                        p.drawRoundedRect(br, 3.0, 3.0)
                        # Subtle top highlight on black key
                        p.fillRect(QRectF(bx + 2.0, 2.0, bw - 4.0, bh - 7.0), QColor(255, 255, 255, 22))
                p.end()

            ch.paintEvent = _v4_paint_61
            ch.update()

_orig_attach_v4 = attach_v4_skin

def _make_broom_icon(size: int = 20) -> QIcon:
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    # Broom handle (diagonal)
    p.setPen(QPen(QColor("#E0F2FE"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(QPointF(size * 0.78, size * 0.16), QPointF(size * 0.44, size * 0.50))
    # Binding ring
    p.setPen(QPen(QColor("#38BDF8"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(QPointF(size * 0.34, size * 0.44), QPointF(size * 0.54, size * 0.64))
    # Broom bristles
    bristle = QPainterPath()
    bristle.moveTo(size * 0.34, size * 0.46)
    bristle.lineTo(size * 0.52, size * 0.64)
    bristle.lineTo(size * 0.34, size * 0.86)
    bristle.lineTo(size * 0.14, size * 0.66)
    bristle.closeSubpath()
    p.fillPath(bristle, QColor("#BAE6FD"))
    p.setPen(QPen(QColor("#FFFFFF"), 1.1))
    p.drawPath(bristle)
    p.drawLine(QPointF(size * 0.28, size * 0.58), QPointF(size * 0.21, size * 0.74))
    p.drawLine(QPointF(size * 0.40, size * 0.62), QPointF(size * 0.28, size * 0.80))
    p.end()
    return QIcon(pm)
def _style_v4_transport_buttons(win):
    tb = getattr(win, "_v4_tb", None) or next(iter(win.findChildren(QToolBar)), None)
    if tb is None:
        return
    for b in tb.findChildren((QPushButton, QToolButton)):
        oname = (b.objectName() or "").lower()
        txt = (b.text() or "").strip()
        tip = (b.toolTip() or "").lower()
        if "clear" in oname or txt in ("Очистить", "Clear", "清空"):
            continue
        # Record button -> crimson red neon ring & red dot like V4.1 reference
        if "rec" in oname or "запис" in tip or "record" in tip or txt in ("●", "⏺", "Rec"):
            b.setFixedSize(36, 36)
            b.setStyleSheet(
                "QPushButton,QToolButton{background:qradialgradient(cx:0.5,cy:0.4,radius:0.7,stop:0 #3B0D1D,stop:1 #16091C);"
                "color:#EF4444;border:2px solid #F43F5E;border-radius:18px;font-size:15px;font-weight:900;padding:0;}"
                "QPushButton:hover,QToolButton:hover{border-color:#FDA4AF;background:#4C0519;}"
                "QPushButton:checked,QToolButton:checked{background:#E11D48;color:#FFFFFF;border:2px solid #FFE4E6;}"
            )
        elif len(txt) <= 3 or b.icon().isNull() is False:
            # Circular 36x36 neon transport buttons (|<, Play, Stop, >|, Reset)
            if b.width() <= 54:
                b.setFixedSize(36, 36)
def attach_v4_skin(win):
    _orig_attach_v4(win)
    QTimer.singleShot(250, lambda: _setup_88_keys(win))
    QTimer.singleShot(800, lambda: _setup_88_keys(win))



class _Piano61Filter(QObject):
    def _get_range(self, obj):
        win = obj.window()
        n_keys = 61
        if win is not None:
            cb = getattr(win, "combo_keys", None)
            if cb is not None:
                txt = str(cb.currentData() or cb.currentText() or "")
                if "88" in txt: n_keys = 88
                elif "76" in txt: n_keys = 76
                elif "61" in txt: n_keys = 61
            for btn in win.findChildren(QPushButton):
                if btn.isChecked():
                    bt = (btn.text() or "").strip()
                    if bt == "88": n_keys = 88
                    elif bt == "76": n_keys = 76
                    elif bt == "61": n_keys = 61
        if n_keys == 88:
            return 21, 108, 52, [(0, "A0"), (2, "C1"), (9, "C2"), (16, "C3"), (23, "C4"), (30, "C5"), (37, "C6"), (44, "C7"), (51, "C8")]
        elif n_keys == 76:
            return 28, 103, 45, [(0, "E1"), (5, "C2"), (12, "C3"), (19, "C4"), (26, "C5"), (33, "C6"), (40, "C7")]
        return 36, 96, 36, [(0, "C2"), (7, "C3"), (14, "C4"), (21, "C5"), (28, "C6"), (35, "C7")]

    def _midi_at(self, obj, x, y):
        lo, hi, n_white, _ = self._get_range(obj)
        W, H = float(obj.width()), float(obj.height())
        ww = W / float(n_white)
        bw, bh = ww * 0.60, H * 0.60
        _WP = (0, 2, 4, 5, 7, 9, 11)
        _BA = {0: 1, 2: 3, 5: 6, 7: 8, 9: 10}
        whites = [m for m in range(lo, hi + 1) if (m % 12) in _WP]
        if y <= bh:
            for i, m in enumerate(whites[:-1]):
                if (m % 12) in _BA:
                    bx = (i + 1) * ww - bw * 0.5
                    if bx <= x <= bx + bw:
                        return m + 1
        idx = max(0, min(len(whites) - 1, int(x // max(1.0, ww))))
        return whites[idx]

    def eventFilter(self, obj, ev):
        et = ev.type()
        if et == QEvent.Type.Paint:
            lo, hi, n_white, marks = self._get_range(obj)
            p = QPainter(obj)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            W, H = float(obj.width()), float(obj.height())
            ww = W / float(n_white)
            bw, bh = ww * 0.60, H * 0.60
            _WP = (0, 2, 4, 5, 7, 9, 11)
            _BA = {0: 1, 2: 3, 5: 6, 7: 8, 9: 10}

            win = obj.window()
            active = set()
            target_notes = set()
            pressed_m = getattr(obj, "_v4_pressed_m", None)
            if pressed_m is not None:
                active.add(pressed_m)
            if win is not None:
                rem = getattr(win, "_training_event_remaining", None)
                if isinstance(rem, set):
                    target_notes.update(int(x) for x in rem)
                for h_item in (getattr(win, "_v3_hits", None) or ()):
                    try:
                        if isinstance(h_item, (list, tuple)) and len(h_item) >= 3:
                            target_notes.add(int(h_item[2]))
                        elif isinstance(h_item, int):
                            target_notes.add(int(h_item))
                    except Exception:
                        pass
                held = getattr(win, "_midi_notes", None)
                if isinstance(held, set):
                    active.update(int(x) for x in held)
                mr_obj = getattr(win, "midi_recorder", None)
                if mr_obj is not None and isinstance(getattr(mr_obj, "_v3_open", None), dict):
                    active.update(int(x) for x in mr_obj._v3_open.keys())
            for holder in (obj, obj.parent(), win):
                if holder is None: continue
                for k_attr in ("_active_notes", "_right_notes", "_left_notes", "active_notes", "pressed_notes"):
                    val = getattr(holder, k_attr, None)
                    if isinstance(val, (set, dict, list, tuple)):
                        for x in val:
                            if isinstance(x, int) and 21 <= x <= 108:
                                active.add(x)

            p.fillRect(QRectF(0.0, 0.0, W, H), QColor("#090D16"))
            top_rail = 6.0
            p.fillRect(QRectF(0.0, 0.0, W, top_rail), QColor("#111827"))
            p.fillRect(QRectF(0.0, top_rail - 2.0, W, 2.5), QColor("#991B1B"))

            whites = [m for m in range(lo, hi + 1) if (m % 12) in _WP]
            mark_dict = dict(marks)
            p.setFont(QFont("Segoe UI", max(6, min(9, int(ww * 0.42))), QFont.Weight.Bold))

            for i, m in enumerate(whites):
                is_down = (m in active)
                is_target = (m in target_notes)
                x0 = i * ww + 0.5
                kw = ww - 1.0
                y0 = top_rail + (3.0 if is_down else 0.0)
                kh = H - y0 - 2.0
                lip_h = 8.0 if is_down else 12.0

                is_active_w = (is_down or is_target)
                is_green_w = _is_bass_hand_note_v4(obj.window(), m)
                lip_h = 6.0 if is_active_w else 13.0
                face_h = kh - lip_h

                # 1. White key top 3D surface
                g_top = QLinearGradient(x0, y0, x0, y0 + face_h)
                if is_active_w:
                    if is_green_w:
                        g_top.setColorAt(0.0, QColor("#6EE7B7"))
                        g_top.setColorAt(0.25, QColor("#34D399"))
                        g_top.setColorAt(0.85, QColor("#10B981"))
                        g_top.setColorAt(1.0, QColor("#059669"))
                    else:
                        g_top.setColorAt(0.0, QColor("#7DD3FC"))
                        g_top.setColorAt(0.25, QColor("#38BDF8"))
                        g_top.setColorAt(0.85, QColor("#0284C7"))
                        g_top.setColorAt(1.0, QColor("#0369A1"))
                    p.setPen(Qt.PenStyle.NoPen)
                else:
                    g_top.setColorAt(0.0, QColor("#CBD5E1"))
                    g_top.setColorAt(0.06, QColor("#F8FAFC"))
                    g_top.setColorAt(0.88, QColor("#FFFFFF"))
                    g_top.setColorAt(1.0, QColor("#E2E8F0"))
                    p.setPen(QPen(QColor("#94A3B8"), 0.8))

                p.setBrush(g_top)
                p.drawRoundedRect(QRectF(x0, y0, kw, face_h + 2.0), 2.5, 2.5)

                # Left specular highlight & right subtle side bevel on white key
                p.fillRect(QRectF(x0 + 1.0, y0 + 2.0, 1.5, max(4.0, face_h - 4.0)), QColor(255, 255, 255, 110 if not is_active_w else 75))
                p.fillRect(QRectF(x0 + kw - 2.0, y0 + 2.0, 1.5, max(4.0, face_h - 4.0)), QColor(15, 23, 42, 24))

                # 2. White key 3D front lip (matching active color so there is no foreign underlay)
                lip_r = QRectF(x0, y0 + face_h, kw, lip_h)
                g_lip = QLinearGradient(x0, lip_r.top(), x0, lip_r.bottom())
                if is_active_w:
                    if is_green_w:
                        g_lip.setColorAt(0.0, QColor("#059669"))
                        g_lip.setColorAt(1.0, QColor("#064E3B"))
                    else:
                        g_lip.setColorAt(0.0, QColor("#0284C7"))
                        g_lip.setColorAt(1.0, QColor("#0C4A6E"))
                else:
                    g_lip.setColorAt(0.0, QColor("#CBD5E1"))
                    g_lip.setColorAt(0.45, QColor("#94A3B8"))
                    g_lip.setColorAt(1.0, QColor("#64748B"))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(g_lip)
                p.drawRoundedRect(lip_r, 2.0, 2.0)

                # Note label badge on white keys
                _n_names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
                if is_active_w:
                    nlbl = f"{_n_names[m % 12]}{(m // 12) - 1}"
                    br = QRectF(x0 + 1.0, y0 + face_h - 19.0, max(15.0, kw - 2.0), 15.0)
                    p.setPen(Qt.PenStyle.NoPen)
                    p.setBrush(QColor(15, 23, 42, 185))
                    p.drawRoundedRect(br, 3.5, 3.5)
                    p.setPen(QColor("#FFFFFF"))
                    p.drawText(br, Qt.AlignmentFlag.AlignCenter, nlbl)
                elif i in mark_dict:
                    lbl = mark_dict[i]
                    br = QRectF(x0 + 1.5, y0 + face_h - 18.0, max(14.0, kw - 3.0), 14.0)
                    p.setBrush(QColor("#0284C7") if lbl == "C4" else QColor(15, 23, 42, 26))
                    p.drawRoundedRect(br, 3.0, 3.0)
                    p.setPen(QColor("#FFFFFF") if lbl == "C4" else QColor("#334155"))
                    p.drawText(br, Qt.AlignmentFlag.AlignCenter, lbl)

            # 3. 3D Black keys with trapezoidal side bevels, front slope, and realistic drop shadow
            for i, m in enumerate(whites[:-1]):
                if (m % 12) in _BA:
                    bm = m + 1
                    is_down = (bm in active)
                    is_target = (bm in target_notes)
                    is_active_b = (is_down or is_target)
                    is_green_b = _is_bass_hand_note_v4(obj.window(), bm)
                    bx = (i + 1) * ww - bw * 0.5
                    press_dy = 3.5 if is_active_b else 0.0
                    by = top_rail + press_dy
                    cur_bh = bh - press_dy

                    # Soft ambient shadow cast onto adjacent white keys
                    p.setPen(Qt.PenStyle.NoPen)
                    p.setBrush(QColor(2, 6, 23, 42 if is_active_b else 68))
                    p.drawRoundedRect(QRectF(bx - 1.5, by + 2.0, bw + 3.5, cur_bh + 2.5), 3.0, 3.0)

                    # Outer 3D body of black key
                    g_blk = QLinearGradient(bx, by, bx + bw, by + cur_bh)
                    if is_active_b:
                        if is_green_b:
                            g_blk.setColorAt(0.0, QColor("#34D399"))
                            g_blk.setColorAt(0.55, QColor("#059669"))
                            g_blk.setColorAt(1.0, QColor("#064E3B"))
                        else:
                            g_blk.setColorAt(0.0, QColor("#38BDF8"))
                            g_blk.setColorAt(0.55, QColor("#0284C7"))
                            g_blk.setColorAt(1.0, QColor("#0C4A6E"))
                        p.setPen(Qt.PenStyle.NoPen)
                    else:
                        g_blk.setColorAt(0.0, QColor("#1E293B"))
                        g_blk.setColorAt(0.35, QColor("#0F172A"))
                        g_blk.setColorAt(1.0, QColor("#020617"))
                        p.setPen(QPen(QColor("#020617"), 0.8))

                    p.setBrush(g_blk)
                    p.drawRoundedRect(QRectF(bx, by, bw, cur_bh), 3.0, 3.0)

                    # Raised 3D top playing surface (inset trapezoid)
                    inset_x = max(2.2, bw * 0.16)
                    bevel_bot = 7.0 if is_active_b else 10.5
                    top_r = QRectF(bx + inset_x, by + 1.5, bw - 2.0 * inset_x, cur_bh - bevel_bot)
                    g_btop = QLinearGradient(top_r.left(), top_r.top(), top_r.left(), top_r.bottom())
                    if is_active_b:
                        if is_green_b:
                            g_btop.setColorAt(0.0, QColor("#A7F3D0"))
                            g_btop.setColorAt(0.45, QColor("#34D399"))
                            g_btop.setColorAt(1.0, QColor("#10B981"))
                        else:
                            g_btop.setColorAt(0.0, QColor("#BAE6FD"))
                            g_btop.setColorAt(0.45, QColor("#38BDF8"))
                            g_btop.setColorAt(1.0, QColor("#0284C7"))
                    else:
                        g_btop.setColorAt(0.0, QColor("#475569"))
                        g_btop.setColorAt(0.18, QColor("#1E293B"))
                        g_btop.setColorAt(1.0, QColor("#0F172A"))
                    p.setPen(Qt.PenStyle.NoPen)
                    p.setBrush(g_btop)
                    p.drawRoundedRect(top_r, 2.0, 2.0)

                    # Glossy top-edge highlight on black key
                    p.fillRect(QRectF(top_r.left() + 1.0, top_r.top() + 0.8, max(2.0, top_r.width() - 2.0), 1.6), QColor(255, 255, 255, 95 if not is_active_b else 155))

                    # Front angled 3D slope at bottom of black key
                    slope_r = QRectF(bx + 1.2, top_r.bottom(), bw - 2.4, bevel_bot - 1.5)
                    g_slope = QLinearGradient(slope_r.left(), slope_r.top(), slope_r.left(), slope_r.bottom())
                    if is_active_b:
                        g_slope.setColorAt(0.0, QColor("#047857") if is_green_b else QColor("#0369A1"))
                        g_slope.setColorAt(1.0, QColor("#064E3B") if is_green_b else QColor("#082F49"))
                    else:
                        g_slope.setColorAt(0.0, QColor("#334155"))
                        g_slope.setColorAt(1.0, QColor("#020617"))
                    p.setBrush(g_slope)
                    p.drawRoundedRect(slope_r, 1.8, 1.8)

                    if is_active_b:
                        _b_names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
                        blbl = f"{_b_names[bm % 12]}{(bm // 12) - 1}"
                        p.save()
                        p.setFont(QFont("Segoe UI", max(5, min(7, int(bw * 0.42))), QFont.Weight.Bold))
                        p.setPen(QColor("#FFFFFF"))
                        p.drawText(QRectF(bx - 1.0, top_r.bottom() - 14.0, bw + 2.0, 13.0), Qt.AlignmentFlag.AlignCenter, blbl)
                        p.restore()
            p.end()
            return True
        return False

def _is_bass_hand_note_v4(win, midi_val):
    m_i = int(midi_val)
    try:
        pos_s = float(getattr(win, "position", 0.0) or 0.0)
        best_res = None
        best_dt = 999.0
        for ev in (getattr(win, "events", None) or []):
            st = float(getattr(ev, "time_seconds", getattr(ev, "start", -99.0)) or -99.0)
            du = float(getattr(ev, "duration", 0.25) or 0.25)
            if (st - 0.18) <= pos_s <= (st + du + 0.18):
                ns = getattr(ev, "notes", None) or ([getattr(ev, "midi")] if getattr(ev, "midi", None) is not None else [])
                if any(int(n) == m_i for n in ns if n is not None):
                    dt = abs(pos_s - st)
                    if dt < best_dt:
                        best_dt = dt
                        h = str(getattr(ev, "hand", "") or "").upper()
                        cl = str(getattr(ev, "clef", "") or "").lower()
                        stf = getattr(ev, "staff", None)
                        if h in ("L", "LEFT") or cl == "bass" or stf == 1:
                            best_res = True
                        elif h in ("R", "RIGHT") or cl == "treble" or stf == 0:
                            best_res = False
                        else:
                            best_res = (m_i < 60)
        if best_res is not None:
            return best_res
    except Exception:
        pass
    return m_i < 60


def _install_accidental_labels_v4(win):
    from PyQt6.QtGui import QPainter
    if getattr(QPainter, "_v4_acc_lbl_ok", False):
        return
    QPainter._v4_acc_lbl_ok = True
    _orig_dt = QPainter.drawText
    _sharp_map = {1: "C#", 3: "D#", 6: "F#", 8: "G#", 10: "A#"}

    def _v4_dt_acc(self, *args, **kwargs):
        try:
            dev = self.device()
            if dev is not None and dev is getattr(win, "staff_view", None):
                txt_idx = -1
                txt_val = ""
                for idx, a in enumerate(args):
                    if isinstance(a, str) and len(a.strip()) in (1, 2) and a.strip()[0] in "ABCDEFG":
                        txt_idx = idx
                        txt_val = a.strip()
                        break
                if txt_idx >= 0 and len(txt_val) == 1:
                    x_lbl = None
                    if txt_idx >= 2 and isinstance(args[0], (int, float)):
                        x_lbl = float(args[0])
                    elif txt_idx >= 1 and hasattr(args[0], "center"):
                        x_lbl = float(args[0].center().x())
                    elif txt_idx >= 1 and hasattr(args[0], "x"):
                        x_lbl = float(args[0].x())
                    if x_lbl is not None and hasattr(dev, "_time_at_x"):
                        t_lbl = float(dev._time_at_x(x_lbl))
                        base_pc = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[txt_val]
                        for ev in (getattr(win, "events", None) or []):
                            st = float(getattr(ev, "time_seconds", getattr(ev, "start", -99.0)) or -99.0)
                            if abs(st - t_lbl) <= 0.14:
                                ns = getattr(ev, "notes", None) or ([getattr(ev, "midi")] if getattr(ev, "midi", None) is not None else [])
                                for n in ns:
                                    if n is not None:
                                        pc = int(n) % 12
                                        if pc == (base_pc + 1) % 12 and pc in _sharp_map:
                                            new_args = list(args)
                                            new_args[txt_idx] = _sharp_map[pc]
                                            return _orig_dt(self, *new_args, **kwargs)
        except Exception:
            pass
        return _orig_dt(self, *args, **kwargs)

    QPainter.drawText = _v4_dt_acc

_orig_acc_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_acc_att(win)
    QTimer.singleShot(600, lambda: _install_accidental_labels_v4(win))



_orig_v4_restore = attach_v4_skin
def attach_v4_skin(win):
    _orig_v4_restore(win)
    def _hook_all_v4():
        import re
        from PyQt6.QtWidgets import QWidget
        try:
            _style_v4_transport_buttons(win)
        except Exception:
            pass
        try:
            import v4_glossy_buttons
            v4_glossy_buttons.apply_glossy_chrome_buttons(win)
        except Exception:
            pass
        try:
            import v4_studio_record
            v4_studio_record.attach_studio_recorder(win)
        except Exception:
            pass
        try:
            import v4_expressive_piano
            v4_expressive_piano.attach_expressive_piano(win)
        except Exception:
            pass
        for w in win.findChildren(QWidget):
            try:
                txt = str(w.text() or "") if hasattr(w, "text") else ""
                if "ЛЕВАЯ РУКА" in txt or "ПРАВАЯ РУКА" in txt:
                    c = re.sub(r'border\s*:[^;]+;', 'border: none;', str(w.styleSheet() or ""), flags=re.I)
                    w.setStyleSheet(c + ' border: none;')
            except Exception:
                pass
    for ms in (300, 750, 1400):
        QTimer.singleShot(ms, _hook_all_v4)


def _enforce_61_keys_and_bpm_v4(win):
    from PyQt6.QtWidgets import QSpinBox, QWidget, QComboBox
    from PyQt6.QtCore import Qt

    # 1. Expand BPM SpinBox width so 3 digits (100, 120, 240) fit with zero clipping
    for sp in win.findChildren(QSpinBox):
        try:
            sp.setMinimumWidth(68)
            sp.setMaximumWidth(86)
            sp.setAlignment(Qt.AlignmentFlag.AlignCenter)
            sp.setStyleSheet(
                "QSpinBox { background: #FFFFFF; color: #0F172A; border: 1.5px solid #94A3B8; "
                "border-radius: 7px; padding: 2px 18px 2px 4px; font-weight: 800; font-size: 13px; "
                "selection-background-color: #0284C7; selection-color: #FFFFFF; }"
                "QSpinBox::up-button, QSpinBox::down-button { width: 16px; background: #F1F5F9; border-left: 1px solid #CBD5E1; }"
                "QSpinBox::up-button:hover, QSpinBox::down-button:hover { background: #E2E8F0; }"
            )
        except Exception:
            pass


    # Style bottom QStatusBar in the unified deep sapphire-navy V4.1 theme instead of grey
    from PyQt6.QtWidgets import QStatusBar, QLabel
    sb = win.statusBar() if hasattr(win, "statusBar") else next(iter(win.findChildren(QStatusBar)), None)
    if sb is not None:
        sb_css = (
            "QStatusBar { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #0B2A6B,stop:1 #06173D); "
            "color: #FFFFFF; border-top: 1px solid rgba(255, 255, 255, 38); padding: 3px 12px; font-weight: 700; font-size: 12px; }"
            "QStatusBar QLabel { color: #FFFFFF; background: transparent; font-weight: 700; font-size: 12px; }"
            "QStatusBar::item { border: none; }"
        )
        sb.setStyleSheet(sb_css)
        sb.setStyleSheet = lambda *a, **kw: None
        for lbl in sb.findChildren(QLabel):
            lbl.setStyleSheet("color: #FFFFFF; background: transparent; font-weight: 700; font-size: 12px;")

    # 2. Enforce 61-key range (C2=36 .. C7=96, 36 white keys) by default on startup
    if not getattr(win, "_v4_default_61_done", False):
        win._v4_default_61_done = True
        for cb in win.findChildren(QComboBox):
            try:
                for idx in range(cb.count()):
                    if "61" in (cb.itemText(idx) or ""):
                        if cb.currentIndex() != idx:
                            cb.setCurrentIndex(idx)
                        break
            except Exception:
                pass
        for owner in (win, getattr(win, "piano_view", None), getattr(win, "keyboard", None)):
            if owner is None:
                continue
            for attr, val in (("min_midi", 36), ("max_midi", 96), ("start_midi", 36), ("end_midi", 96), ("num_keys", 61)):
                if hasattr(owner, attr):
                    try: setattr(owner, attr, val)
                    except Exception: pass
            if hasattr(owner, "set_range"):
                try: owner.set_range(36, 96)
                except Exception: pass
        for w_ch in win.findChildren(QWidget):
            if getattr(w_ch, "_v4_p61", False):
                try:
                    w_ch._v4_min_midi = 36
                    w_ch._v4_max_midi = 96
                    w_ch.update()
                except Exception:
                    pass

_orig_61_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_61_att(win)
    for ms in (200, 650, 1200):
        QTimer.singleShot(ms, lambda: _enforce_61_keys_and_bpm_v4(win))


def _add_top_settings_about_v4(win):
    from PyQt6.QtWidgets import QPushButton, QToolButton, QHBoxLayout, QMenuBar, QAbstractButton
    from PyQt6.QtGui import QPainter, QColor, QPen, QPainterPath, QIcon, QPixmap, QAction
    from PyQt6.QtCore import Qt, QSize, QPointF, QRectF

    if getattr(win, "_v4_top_sa_done", False):
        return

    # Find the "Тренировка" button in the top header banner to get its parent layout and exact style
    train_btn = None
    for b in win.findChildren(QAbstractButton):
        txt = (b.text() or "").strip()
        if getattr(b, "_v4_nav_role", "") == "training" or any(k in txt for k in ("Тренировка", "Training", "训练")):
            train_btn = b
            break
    if train_btn is None or train_btn.parentWidget() is None:
        return

    hdr = train_btn.parentWidget()
    lay = hdr.layout()
    if lay is None:
        return
    win._v4_top_sa_done = True

    def _make_top_icon(kind, sz=22):
        pm = QPixmap(sz, sz)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setPen(QPen(QColor("#E0F2FE"), 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        c = sz * 0.5
        if kind == "gear":
            import math
            p.drawEllipse(QPointF(c, c), sz * 0.16, sz * 0.16)
            p.drawEllipse(QPointF(c, c), sz * 0.30, sz * 0.30)
            for k_i in range(8):
                ang = k_i * (math.pi / 4.0)
                p.drawLine(
                    QPointF(c + math.cos(ang) * sz * 0.30, c + math.sin(ang) * sz * 0.30),
                    QPointF(c + math.cos(ang) * sz * 0.41, c + math.sin(ang) * sz * 0.41)
                )
        else:
            p.drawEllipse(QPointF(c, c), sz * 0.38, sz * 0.38)
            p.setBrush(QColor("#38BDF8"))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(c, sz * 0.31), 1.3, 1.3)
            p.setPen(QPen(QColor("#E0F2FE"), 1.9, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(c, sz * 0.45), QPointF(c, sz * 0.69))
        p.end()
        return QIcon(pm)

    def _trigger_by_keywords(kws):
        from PyQt6.QtWidgets import QMenu, QMenuBar, QAbstractButton
        from PyQt6.QtCore import QPoint
        is_set = any(k in ("настройк", "settings", "设置") for k in kws)

        # Find our top button to anchor dropdown menu right below it
        anchor_btn = None
        for b in win.findChildren(QAbstractButton):
            if getattr(b, "_v4_is_top_sa", False) and getattr(b, "_v4_nav_role", "") == ("settings" if is_set else "about"):
                anchor_btn = b
                break

        if is_set:
            # 1. Check any QMenu containing BPM / Language / Keyboard size items
            for m in win.findChildren(QMenu):
                acts_txt = " ".join((a.text() or "") for a in m.actions())
                if any(x in acts_txt for x in ("BPM", "Темп", "Tempo", "速度", "Язык", "Language", "语言", "61", "88")):
                    pos = anchor_btn.mapToGlobal(QPoint(0, anchor_btn.height() + 4)) if anchor_btn else QPoint(400, 100)
                    m.popup(pos)
                    return
            # 2. Check hidden sidebar buttons with attached menu
            for b2 in win.findChildren(QAbstractButton):
                if not getattr(b2, "_v4_is_top_sa", False) and hasattr(b2, "menu") and b2.menu() is not None:
                    acts_txt = " ".join((a.text() or "") for a in b2.menu().actions())
                    if any(x in acts_txt for x in ("BPM", "Темп", "Tempo", "速度", "Язык", "Language", "语言", "61", "88")):
                        pos = anchor_btn.mapToGlobal(QPoint(0, anchor_btn.height() + 4)) if anchor_btn else QPoint(400, 100)
                        b2.menu().popup(pos)
                        return

        # 3. Fallback: trigger matching QAction in QMenuBar or method on win
        mb = win.menuBar() if hasattr(win, "menuBar") else next(iter(win.findChildren(QMenuBar)), None)
        if mb is not None:
            for act in mb.actions():
                m = act.menu()
                for sub in (m.actions() if m else [act]):
                    st = (sub.text() or "").replace("&", "").strip().lower()
                    if any(k in st for k in kws):
                        sub.trigger()
                        return
        for mname in (("_open_settings", "open_settings", "_show_settings", "_settings_dialog") if is_set else ("_open_about", "open_about", "_show_about", "_about_dialog")):
            fn = getattr(win, mname, None)
            if callable(fn):
                fn()
                return

    # Find index right after train_btn in header layout
    ins_idx = lay.indexOf(train_btn)
    if ins_idx < 0:
        ins_idx = lay.count()
    else:
        ins_idx += 1

    for kind, label, kws in (
        ("gear", "Настройки", ("настройк", "settings", "параметр")),
        ("info", "О программе", ("о программе", "about", "справка")),
    ):
        btn = QToolButton(hdr)
        btn._v4_is_top_sa = True; btn._v4_nav_role = "settings" if kind == "gear" else "about"
        btn.setText(label)
        btn.setIcon(_make_top_icon(kind, 22))
        btn.setIconSize(QSize(22, 22))
        btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedSize(train_btn.width(), train_btn.height())
        btn.setStyleSheet(train_btn.styleSheet())
        btn.clicked.connect(lambda _=False, kw=kws: _trigger_by_keywords(kw))
        if hasattr(lay, "insertWidget"):
            lay.insertWidget(ins_idx, btn)
            ins_idx += 1
        else:
            lay.addWidget(btn)

_orig_sa_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_sa_att(win)
    for ms in (400, 950):
        QTimer.singleShot(ms, lambda: _add_top_settings_about_v4(win))


def _anchor_settings_menu_to_top_v4(win):
    from PyQt6.QtWidgets import QMenu, QAbstractButton
    from PyQt6.QtCore import QPoint

    top_set_btn = None
    for b in win.findChildren(QAbstractButton):
        if getattr(b, "_v4_is_top_sa", False) and (getattr(b, "_v4_nav_role", "") == "settings" or any(k in (b.text() or "") for k in ("Настройки", "Settings", "设置"))):
            top_set_btn = b
            break
    if top_set_btn is None:
        return

    if not getattr(QMenu, "_v4_set_menu_anchored", False):
        QMenu._v4_set_menu_anchored = True
        _orig_popup = QMenu.popup
        _orig_exec = QMenu.exec

        def _retarget_pos(menu_obj, pos):
            try:
                acts_txt = " ".join((a.text() or "") for a in menu_obj.actions())
                if any(k in acts_txt for k in ("Темп", "Tempo", "速度", "BPM", "Размер клавиатуры", "Keyboard Size", "键盘尺寸", "Язык", "Язык", "语言", "88", "61")):
                    for b in win.findChildren(QAbstractButton):
                        if getattr(b, "_v4_is_top_sa", False) and (getattr(b, "_v4_nav_role", "") == "settings" or any(k in (b.text() or "") for k in ("Настройки", "Settings", "设置"))):
                            menu_obj.setStyleSheet(
                                "QMenu { background: #0B2559; color: #FFFFFF; border: 1px solid rgba(255,255,255,45); "
                                "border-radius: 10px; padding: 6px; font-weight: 600; font-size: 13px; }"
                                "QMenu::item { padding: 7px 18px; border-radius: 6px; }"
                                "QMenu::item:selected { background: #0284C7; color: #FFFFFF; }"
                            )
                            return b.mapToGlobal(QPoint(0, b.height() + 4))
            except Exception:
                pass
            return pos

        def _v4_menu_popup(self, pos, at=None):
            new_pos = _retarget_pos(self, pos)
            return _orig_popup(self, new_pos, at) if at is not None else _orig_popup(self, new_pos)

        def _v4_menu_exec(self, *args, **kwargs):
            if args and isinstance(args[0], QPoint):
                new_args = list(args)
                new_args[0] = _retarget_pos(self, args[0])
                return _orig_exec(self, *new_args, **kwargs)
            return _orig_exec(self, *args, **kwargs)

        QMenu.popup = _v4_menu_popup
        QMenu.exec = _v4_menu_exec

_orig_sm_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_sm_att(win)
    for ms in (500, 1100):
        QTimer.singleShot(ms, lambda: _anchor_settings_menu_to_top_v4(win))

import v4_i18n
_orig_i18n_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_i18n_att(win)
    QTimer.singleShot(350, lambda: v4_i18n.attach_i18n_sync(win))


def _hide_sidebar_settings_about_v4(win):
    from PyQt6.QtWidgets import QAbstractButton
    for b in win.findChildren(QAbstractButton):
        if getattr(b, "_v4_is_top_sa", False):
            continue
        txt = (b.text() or "").strip().lower()
        tp = (b.toolTip() or "").strip().lower()
        if any(k in txt or k in tp for k in ("настройк", "settings", "设置", "о программе", "about", "关于")):
            try:
                b.hide()
            except Exception:
                pass

_orig_hsa_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_hsa_att(win)
    for ms in (350, 850, 1500):
        QTimer.singleShot(ms, lambda: _hide_sidebar_settings_about_v4(win))


def _sync_sidebar_i18n_v4(win):
    from PyQt6.QtWidgets import QAbstractButton
    try:
        import v4_i18n
        idx = v4_i18n._detect_lang_idx(win)
    except Exception:
        return
    _sb_map = {
        "обучение": ("Обучение", "Learning", "教学"),
        "learning": ("Обучение", "Learning", "教学"),
        "教学": ("Обучение", "Learning", "教学"),
        "сольфеджио": ("Сольфеджио", "Solfeggio", "视唱练耳"),
        "solfeggio": ("Сольфеджио", "Solfeggio", "视唱练耳"),
        "视唱练耳": ("Сольфеджио", "Solfeggio", "视唱练耳"),
        "школа": ("Школа", "School", "音乐学校"),
        "school": ("Школа", "School", "音乐学校"),
        "音乐学校": ("Школа", "School", "音乐学校"),
        "игры": ("Игры", "Games", "音乐游戏"),
        "games": ("Игры", "Games", "音乐游戏"),
        "音乐游戏": ("Игры", "Games", "音乐游戏"),
        "пианист-виртуоз": ("Пианист-виртуоз", "Virtuoso Pianist", "大师钢琴家"),
        "virtuoso pianist": ("Пианист-виртуоз", "Virtuoso Pianist", "大师钢琴家"),
        "大师钢琴家": ("Пианист-виртуоз", "Virtuoso Pianist", "大师钢琴家"),
        "поиск вируса": ("Поиск вируса", "Virus Scan", "病毒扫描"),
        "virus scan": ("Поиск вируса", "Virus Scan", "病毒扫描"),
        "病毒扫描": ("Поиск вируса", "Virus Scan", "病毒扫描"),
    }
    for b in win.findChildren(QAbstractButton):
        try:
            raw = (b.text() or "").strip()
            low = raw.lower()
            if "свернуть" in low or "collapse" in low or "收起" in low:
                pref = "« " if "«" in raw else ("< " if "<" in raw else "")
                target = pref + ("Свернуть", "Collapse", "收起")[idx]
                if raw != target: b.setText(target)
                continue
            if "развернуть" in low or "expand" in low or "展开" in low:
                pref = "» " if "»" in raw else ("> " if ">" in raw else "")
                target = pref + ("Развернуть", "Expand", "展开")[idx]
                if raw != target: b.setText(target)
                continue
            for k, triple in _sb_map.items():
                if low == k or low.endswith(" " + k):
                    if raw != triple[idx]:
                        b.setText(triple[idx])
                    break
        except Exception:
            pass

_orig_sb_i18n_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_sb_i18n_att(win)
    t_sb = QTimer(win)
    t_sb.setInterval(300)
    t_sb.timeout.connect(lambda: _sync_sidebar_i18n_v4(win))
    t_sb.start()


def _ensure_top_sa_and_sb_alive_v4(win):
    from PyQt6.QtWidgets import QAbstractButton
    try:
        import v4_i18n
        idx = v4_i18n._detect_lang_idx(win)
    except Exception:
        idx = 0

    # Check if top Settings/About buttons are still present and visible
    top_btns = [b for b in win.findChildren(QAbstractButton) if getattr(b, "_v4_is_top_sa", False)]
    seen_roles = set()
    alive = False
    for b in top_btns:
        try:
            role = getattr(b, "_v4_nav_role", "settings")
            if role in seen_roles:
                b.hide()
                b.deleteLater()
                continue
            seen_roles.add(role)
            if b.parentWidget() is not None:
                b.show()
                alive = True
                lbl = ("Настройки", "Settings", "设置")[idx] if role == "settings" else ("О программе", "About", "关于")[idx]
                if b.text() != lbl:
                    b.setText(lbl)
        except Exception:
            pass

    if not alive:
        win._v4_top_sa_done = False
        try:
            _add_top_settings_about_v4(win)
        except Exception:
            pass

    # Ensure sidebar stays visible and translated on Chinese/English switch
    sb_w = getattr(win, "_v4_sidebar", None)
    if sb_w is not None:
        try:
            if not sb_w.isVisible():
                sb_w.show()
            _sync_sidebar_i18n_v4(win)
        except Exception:
            pass

_orig_alive_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_alive_att(win)
    t_al = QTimer(win)
    t_al.setInterval(400)
    t_al.timeout.connect(lambda: _ensure_top_sa_and_sb_alive_v4(win))
    t_al.start()


def _install_statusbar_kb_switcher_v4(win):
    from PyQt6.QtWidgets import QStatusBar, QWidget, QHBoxLayout, QLabel, QPushButton, QComboBox, QMenu
    from PyQt6.QtCore import Qt, QTimer

    sb = win.statusBar() if hasattr(win, "statusBar") else next(iter(win.findChildren(QStatusBar)), None)
    if sb is None or getattr(sb, "_v4_kb_sw_installed", False):
        return
    sb._v4_kb_sw_installed = True

    box = QWidget(sb)
    lay = QHBoxLayout(box)
    lay.setContentsMargins(6, 1, 8, 1)
    lay.setSpacing(5)

    lbl = QLabel("Клавиатура:", box)
    lbl.setStyleSheet("color: #E0F2FE; background: transparent; font-weight: 700; font-size: 12px;")
    lay.addWidget(lbl)

    btns = {}
    ranges = {
        61: (36, 96),   # C2 .. C7
        76: (28, 103),  # E1 .. G7
        88: (21, 108),  # A0 .. C8
    }

    def _apply_kb_size(sz):
        win._v4_cur_kb_size = sz
        lo, hi = ranges.get(sz, (36, 96))
        # Update comboboxes or menu actions if present
        for cb in win.findChildren(QComboBox):
            try:
                for i in range(cb.count()):
                    if str(sz) in (cb.itemText(i) or ""):
                        if cb.currentIndex() != i:
                            cb.setCurrentIndex(i)
                        break
            except Exception:
                pass
        for m in win.findChildren(QMenu):
            for act in m.actions():
                at = act.text() or ""
                if str(sz) in at and any(w in at.lower() for w in ("клавиш", "key", "键")):
                    try:
                        if not act.isChecked():
                            act.trigger()
                    except Exception:
                        pass
        # Update keyboard & window attributes
        for owner in (win, getattr(win, "piano_view", None), getattr(win, "keyboard", None)):
            if owner is None:
                continue
            for attr, val in (("min_midi", lo), ("max_midi", hi), ("start_midi", lo), ("end_midi", hi), ("num_keys", sz)):
                if hasattr(owner, attr):
                    try: setattr(owner, attr, val)
                    except Exception: pass
            if hasattr(owner, "set_range"):
                try: owner.set_range(lo, hi)
                except Exception: pass
            if hasattr(owner, "update"):
                try: owner.update()
                except Exception: pass
        for w_ch in win.findChildren(QWidget):
            if getattr(w_ch, "_v4_p61", False):
                try:
                    w_ch._v4_min_midi = lo
                    w_ch._v4_max_midi = hi
                    w_ch.update()
                except Exception:
                    pass
        _refresh_styles()

    def _refresh_styles():
        cur_sz = getattr(win, "_v4_cur_kb_size", 61)
        try:
            import v4_i18n
            idx = v4_i18n._detect_lang_idx(win)
        except Exception:
            idx = 0
        lbl.setText(("Клавиатура:", "Keyboard:", "键盘：")[idx])
        for k_sz, b in btns.items():
            if k_sz == cur_sz:
                b.setStyleSheet(
                    "QPushButton { background: #0284C7; color: #FFFFFF; border: 1px solid #7DD3FC; "
                    "border-radius: 5px; padding: 1px 7px; font-weight: 800; font-size: 11px; }"
                )
            else:
                b.setStyleSheet(
                    "QPushButton { background: rgba(255, 255, 255, 22); color: #CBD5E1; border: 1px solid rgba(255, 255, 255, 38); "
                    "border-radius: 5px; padding: 1px 7px; font-weight: 700; font-size: 11px; }"
                    "QPushButton:hover { background: rgba(56, 189, 248, 55); color: #FFFFFF; }"
                )

    for sz in (61, 76, 88):
        b = QPushButton(str(sz), box)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setFixedHeight(20)
        b.clicked.connect(lambda _=False, s=sz: _apply_kb_size(s))
        lay.addWidget(b)
        btns[sz] = b

    # Hide redundant native left status QLabels that show static "Клавиатура: 61 клавиш"
    for old_l in sb.findChildren(QLabel):
        if old_l is not lbl and old_l.parentWidget() is sb:
            txt_l = (old_l.text() or "").lower()
            if any(k in txt_l for k in ("клавиатур", "keyboard", "键盘", "61", "88")):
                old_l.hide()

    sb.clearMessage()
    sb.insertWidget(0, box)
    _refresh_styles()

    t_kb = QTimer(win)
    t_kb.setInterval(350)
    def _sync_sb_kb():
        if sb.currentMessage():
            sb.clearMessage()
        for old_l in sb.findChildren(QLabel):
            if old_l is not lbl and old_l.parentWidget() is sb and old_l.isVisible():
                txt_l = (old_l.text() or "").lower()
                if any(k in txt_l for k in ("клавиатур", "keyboard", "键盘", "61", "76", "88")):
                    old_l.hide()
        _refresh_styles()
    t_kb.timeout.connect(_sync_sb_kb)
    t_kb.start()

_orig_kbsw_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_kbsw_att(win)
    for ms in (450, 1000):
        QTimer.singleShot(ms, lambda: _install_statusbar_kb_switcher_v4(win))

import v4_modes_theme
_orig_mt_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_mt_att(win)
    QTimer.singleShot(500, lambda: v4_modes_theme.attach_modes_theme(win))


def _hide_extra_digital_score_box_v4(win):
    from PyQt6.QtWidgets import QWidget
    from PyQt6.QtGui import QPainter
    sv = getattr(win, "staff_view", None)
    if sv is None:
        return
    keep = {
        sv,
        getattr(win, "_academy_panel", None),
        getattr(win, "piano_view", None),
        getattr(win, "keyboard", None),
        getattr(win, "chord_left_label", None),
        getattr(win, "chord_right_label", None),
    }
    for w in win.findChildren(QWidget):
        if getattr(w, "_v4_p61", False):
            keep.add(w)
            if not w.isVisible():
                try: w.show()
                except Exception: pass
    for attr in ("chord_left_label", "chord_right_label", "piano_view", "keyboard"):
        kw = getattr(win, attr, None)
        if kw is not None and not kw.isVisible():
            try: kw.show()
            except Exception: pass

    pv = getattr(win, "pdf_view", None)
    if pv is not None and pv not in keep and pv.isVisible():
        try: pv.hide()
        except Exception: pass

    if not getattr(QPainter, "_v4_nodup_ds", False):
        QPainter._v4_nodup_ds = True
        _orig_dt_ds = QPainter.drawText
        def _v4_dt_nodup(self, *args, **kwargs):
            for a in args:
                if isinstance(a, str):
                    up = a.strip().upper()
                    if up in ("DIGITAL SCORE", "ЦИФРОВАЯ ПАРТИТУРА", "数字乐谱"):
                        return None
            return _orig_dt_ds(self, *args, **kwargs)
        QPainter.drawText = _v4_dt_nodup

_orig_hds_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_hds_att(win)
    for ms in (250, 700, 1400):
        QTimer.singleShot(ms, lambda: _hide_extra_digital_score_box_v4(win))





def _compact_keyboard_proportionally_v4(win):
    from PyQt6.QtWidgets import QWidget, QSizePolicy
    from PyQt6.QtCore import QEvent, QObject, QTimer

    def _apply_kb_h():
        try:
            wh = max(560, int(win.height()))
            # Compact proportional keyboard height (~20% of window height, 112..142px) so digital score gets more vertical space
            target_h = max(145, min(350, int(wh * 0.285)))
            for w in win.findChildren(QWidget):
                if getattr(w, "_v4_p61", False) or w is getattr(win, "piano_view", None) or w is getattr(win, "keyboard", None):
                    w.setMinimumHeight(target_h)
                    w.setMaximumHeight(target_h)
                    w.setFixedHeight(target_h)
                    w.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                    w.update()
            sv = getattr(win, "staff_view", None)
            if sv is not None:
                sv.update()
        except Exception:
            pass

    class _KbResizeWatcher(QObject):
        def eventFilter(self, obj, ev):
            if ev.type() in (QEvent.Type.Resize, QEvent.Type.WindowStateChange, QEvent.Type.Show):
                QTimer.singleShot(15, _apply_kb_h)
            return False

    if not getattr(win, "_v4_kb_comp_ok", False):
        win._v4_kb_comp_ok = True
        flt = _KbResizeWatcher(win)
        win._v4_kb_comp_flt = flt
        win.installEventFilter(flt)
    _apply_kb_h()

_orig_ckb_att = attach_v4_skin
def attach_v4_skin(win):
    _orig_ckb_att(win)
    for ms in (300, 800):
        QTimer.singleShot(ms, lambda: _compact_keyboard_proportionally_v4(win))



