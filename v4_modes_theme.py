from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QPainter, QColor, QPen, QPainterPath, QIcon, QPixmap, QPalette
from PyQt6.QtWidgets import (
    QApplication, QWidget, QFrame, QLabel, QPushButton, QToolButton,
    QToolBar, QStatusBar, QHBoxLayout, QComboBox, QSpinBox, QAbstractButton,
    QMenu, QStyledItemDelegate
)

_V4_ACADEMY_QSS = """
QFrame#AcademyPanel {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0B2252, stop:1 #061333);
    border: 1px solid rgba(56, 189, 248, 65);
    border-radius: 10px;
    color: #F8FAFC;
}
QFrame#AcademyPanel QLabel {
    color: #FFFFFF;
    background: transparent;
}
QFrame#AcademyPanel QFrame {
    color: #0F172A;
}
QFrame#AcademyPanel QFrame QLabel {
    color: #0F172A;
}
QFrame#AcademyPanel QComboBox {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254);
    color: #FFFFFF;
    border: 1.5px solid rgba(147, 197, 253, 140);
    border-radius: 9px;
    padding: 4px 26px 4px 12px;
    font-weight: 700;
    font-size: 12px;
    min-height: 26px;
}
QFrame#AcademyPanel QComboBox:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #38BDF8, stop:0.45 #0284C7, stop:0.55 #0369A1, stop:1 #0C4A6E);
    border: 1.5px solid #FFFFFF;
}
QFrame#AcademyPanel QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 22px;
    border-left: 1px solid rgba(147, 197, 253, 85);
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    background: rgba(255, 255, 255, 18);
}
QFrame#AcademyPanel QComboBox::down-arrow {
    width: 0px;
    height: 0px;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #E0F2FE;
}
QFrame#AcademyPanel QSpinBox {
    background: #FFFFFF;
    color: #0F172A;
    border: 1.5px solid #94A3B8;
    border-radius: 7px;
    padding: 2px 18px 2px 6px;
    font-weight: 800;
    min-width: 86px;
    min-height: 24px;
}
"""

def _install_blue_combobox_popups_v4():
    if not getattr(QComboBox, "_v4_paint_del_ok", False):
        QComboBox._v4_paint_del_ok = True
        from PyQt6.QtWidgets import QStyledItemDelegate, QStyle

        class _V4BlueComboDelegate(QStyledItemDelegate):
            def paint(self, painter, option, index):
                painter.save()
                is_sel = bool(option.state & (QStyle.StateFlag.State_Selected | QStyle.StateFlag.State_MouseOver))
                painter.fillRect(option.rect, QColor("#0284C7" if is_sel else "#0B2252"))
                painter.setPen(QColor("#FFFFFF"))
                r_txt = option.rect.adjusted(10, 0, -8, 0)
                painter.drawText(r_txt, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, str(index.data() or ""))
                painter.restore()

        _orig_sp2 = QComboBox.showPopup
        def _v4_sp_delegate(self):
            try:
                v = self.view()
                if v is not None:
                    if not isinstance(v.itemDelegate(), _V4BlueComboDelegate):
                        v.setItemDelegate(_V4BlueComboDelegate(v))
                    v.setStyleSheet("background-color: #0B2252; border: 1px solid #38BDF8;")
                    if v.parentWidget() is not None:
                        v.parentWidget().setStyleSheet("background-color: #0B2252; border: 1px solid #38BDF8;")
            except Exception:
                pass
            return _orig_sp2(self)
        QComboBox.showPopup = _v4_sp_delegate
    app = QApplication.instance()
    if app is not None and not getattr(app, "_v4_fusion_blue_ok", False):
        app._v4_fusion_blue_ok = True
        try:
            pass
        except Exception:
            pass
        pal = app.palette()
        for role in (QPalette.ColorRole.Base, QPalette.ColorRole.Window, QPalette.ColorRole.AlternateBase):
            pal.setColor(role, QColor("#0B2252"))
        for role in (QPalette.ColorRole.Text, QPalette.ColorRole.WindowText, QPalette.ColorRole.ButtonText):
            pal.setColor(role, QColor("#FFFFFF"))
        pal.setColor(QPalette.ColorRole.Highlight, QColor("#0284C7"))
        pal.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF"))
        app.setPalette(pal)

    if not getattr(QComboBox, "_v4_show_popup_patched", False):
        QComboBox._v4_show_popup_patched = True
        _orig_show_popup = QComboBox.showPopup
        def _v4_blue_show_popup(self):
            try:
                if not getattr(self, "_v4_del_ok", False):
                    self._v4_del_ok = True
                    pass
                v = self.view()
                if v is not None:
                    vpal = v.palette()
                    for r in (QPalette.ColorRole.Base, QPalette.ColorRole.Window, QPalette.ColorRole.AlternateBase):
                        vpal.setColor(r, QColor("#0B2252"))
                    for r in (QPalette.ColorRole.Text, QPalette.ColorRole.WindowText, QPalette.ColorRole.ButtonText):
                        vpal.setColor(r, QColor("#FFFFFF"))
                    vpal.setColor(QPalette.ColorRole.Highlight, QColor("#0284C7"))
                    vpal.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF"))
                    v.setPalette(vpal)
                    v.setStyleSheet(
                        "QListView { background-color: #0B2252; color: #FFFFFF; border: 1px solid #38BDF8; outline: 0px; }"
                        "QListView::item { background-color: #0B2252; color: #FFFFFF; padding: 5px 10px; border: none; }"
                        "QListView::item:selected, QListView::item:hover { background-color: #0284C7; color: #FFFFFF; }"
                    )
                    if v.parentWidget() is not None:
                        v.parentWidget().setStyleSheet("background-color: #0B2252; border: 1px solid #38BDF8;")
            except Exception:
                pass
            return _orig_show_popup(self)
        QComboBox.showPopup = _v4_blue_show_popup

def _get_transport_bar(win):
    return getattr(win, "_v4_tb", None) or next(iter(win.findChildren(QToolBar)), None)
def _ensure_player_toggle_btn(win):
    if getattr(win, "_v4_player_toggle_btn", None) is not None:
        return win._v4_player_toggle_btn

    ref_btn = None
    for b in win.findChildren(QAbstractButton):
        if getattr(b, "_v4_is_top_sa", False) or getattr(b, "_v4_nav_role", "") in ("about", "settings", "training"):
            ref_btn = b
            if getattr(b, "_v4_nav_role", "") == "about":
                break
    if ref_btn is None or ref_btn.parentWidget() is None or ref_btn.parentWidget().layout() is None:
        return None

    hdr = ref_btn.parentWidget()
    lay = hdr.layout()

    pm = QPixmap(22, 22)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.setPen(QPen(QColor("#E0F2FE"), 1.6))
    p.setBrush(QColor(56, 189, 248, 70))
    p.drawRoundedRect(2, 3, 18, 16, 4, 4)
    tri = QPainterPath()
    tri.moveTo(8.5, 7.0)
    tri.lineTo(15.5, 11.0)
    tri.lineTo(8.5, 15.0)
    tri.closeSubpath()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#FFFFFF"))
    p.drawPath(tri)
    p.end()

    btn = QToolButton(hdr)
    btn._v4_is_player_toggle = True
    btn.setText("Плеер")
    btn.setIcon(QIcon(pm))
    btn.setIconSize(QSize(22, 22))
    btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.setFixedSize(ref_btn.width(), ref_btn.height())
    btn.setStyleSheet(ref_btn.styleSheet())

    def _toggle_tb(_=False):
        tb = _get_transport_bar(win)
        if tb is None:
            return
        tb.setVisible(not tb.isVisible())

    btn.clicked.connect(_toggle_tb)
    ins_idx = lay.indexOf(ref_btn)
    if ins_idx >= 0 and hasattr(lay, "insertWidget"):
        lay.insertWidget(ins_idx + 1, btn)
    else:
        lay.addWidget(btn)

    win._v4_player_toggle_btn = btn
    return btn

def _move_academy_metro_to_bottom_v4(win, ap):
    sb = win.statusBar() if hasattr(win, "statusBar") else next(iter(win.findChildren(QStatusBar)), None)
    if sb is None or ap is None:
        return

    holder = getattr(win, "_v4_acad_metro_holder", None)
    if ap.isVisible():
        if holder is None:
            metro_b = None
            for b in ap.findChildren(QPushButton):
                bt = (b.text() or "").lower()
                if any(k in bt for k in ("метроном", "metronome", "节拍器")):
                    metro_b = b
                    break
            bpm_sp = next(iter(ap.findChildren(QSpinBox)), None)
            if metro_b is None and bpm_sp is None:
                return

            holder = QWidget(sb)
            lay = QHBoxLayout(holder)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(6)

            if metro_b is not None:
                metro_b.setParent(holder)
                metro_b.setFixedHeight(22)
                metro_b.setStyleSheet(
                    "QPushButton { background: rgba(255,255,255,220); color: #0F172A; border: 1px solid #94A3B8; "
                    "border-radius: 6px; padding: 1px 10px; font-weight: 700; font-size: 11px; }"
                    "QPushButton:checked { background: #10B981; color: #FFFFFF; border-color: #6EE7B7; }"
                )
                metro_b.show()
                lay.addWidget(metro_b)

            if bpm_sp is not None:
                bpm_sp.setParent(holder)
                bpm_sp.setMinimumWidth(82)
                bpm_sp.setMaximumWidth(96)
                bpm_sp.setFixedHeight(22)
                bpm_sp.setAlignment(Qt.AlignmentFlag.AlignCenter)
                bpm_sp.setStyleSheet(
                    "QSpinBox { background: #FFFFFF; color: #0F172A; border: 1.5px solid #94A3B8; "
                    "border-radius: 6px; padding: 1px 16px 1px 4px; font-weight: 800; font-size: 11px; }"
                )
                bpm_sp.show()
                lay.addWidget(bpm_sp)

            win._v4_acad_metro_holder = holder

        for b_m in holder.findChildren(QPushButton):
            if any(k in (b_m.text() or "").lower() for k in ("метроном", "metronome", "节拍器")):
                _apply_classic_metronome_icon(b_m)

        for w_ch in sb.findChildren(QWidget):
            if w_ch is not holder and w_ch.layout() is not None and any((b.text() or "").strip() == "88" for b in w_ch.findChildren(QPushButton)):
                if holder.parentWidget() is not w_ch:
                    w_ch.layout().addSpacing(18)
                    w_ch.layout().addWidget(holder)
                break

        if not holder.isVisible():
            holder.show()
    else:
        if holder is not None and holder.isVisible():
            holder.hide()

def _dock_academy_into_score_slot(win, ap):
    sv = getattr(win, "staff_view", None)
    tb = _get_transport_bar(win)
    pbtn = _ensure_player_toggle_btn(win)

    try:
        import v4_i18n
        idx = v4_i18n._detect_lang_idx(win)
    except Exception:
        idx = 0
    if pbtn is not None:
        lbl = ("Плеер", "Player", "播放器")[idx]
        if pbtn.text() != lbl:
            pbtn.setText(lbl)

    is_ap_open = bool(ap is not None and ap.isVisible())
    if tb is not None:
        prev_ap_state = getattr(win, "_v4_prev_ap_open", None)
        if prev_ap_state != is_ap_open:
            win._v4_prev_ap_open = is_ap_open
            tb.setVisible(not is_ap_open)

    if sv is None or ap is None:
        return
    sv_parent = sv.parentWidget()
    if sv_parent is None:
        return

    if is_ap_open:
        if ap.parentWidget() is not sv_parent:
            if ap.parentWidget() is not None and ap.parentWidget().layout() is not None:
                ap.parentWidget().layout().removeWidget(ap)
            ap.setParent(sv_parent)
            ap.show()

        target_rect = sv.geometry()
        if target_rect.width() > 50 and target_rect.height() > 50:
            if ap.geometry() != target_rect:
                ap.setGeometry(target_rect)
        ap.raise_()
    else:
        pr = getattr(win, "pianoroll_view", None)
        if pr is not None and pr.isVisible():
            if sv is not None and sv.isVisible():
                sv.hide()
            return
        if not sv.isVisible():
            sv.show()
def style_all_learning_modes(win):
    _install_blue_combobox_popups_v4()
    for attr in ("_v4_header", "_v4_sidebar"):
        w = getattr(win, attr, None)
        if w is not None and not w.isVisible():
            try: w.show()
            except Exception: pass

    for m in win.findChildren(QMenu):
        if not getattr(m, "_v4_menu_fixed", False):
            m._v4_menu_fixed = True
            try:
                m.setStyleSheet(
                    "QMenu { background-color: #0B2252; color: #FFFFFF; border: 1px solid #38BDF8; border-radius: 8px; padding: 4px; }"
                    "QMenu::item { padding: 6px 16px; border-radius: 5px; background-color: transparent; color: #FFFFFF; }"
                    "QMenu::item:selected { background-color: #0284C7; color: #FFFFFF; }"
                )
            except Exception:
                pass

    try:
        import v4_i18n
        idx = v4_i18n._detect_lang_idx(win)
        lang_code = ("ru", "en", "zh")[idx]
    except Exception:
        lang_code = "ru"

    ap = win.findChild(QFrame, "AcademyPanel") or getattr(win, "_academy_panel", None)
    if ap is not None:
        try:
            if not getattr(ap, "_v4_mode_styled_clean", False):
                ap._v4_mode_styled_clean = True
                ap.setStyleSheet(_V4_ACADEMY_QSS)

            if getattr(ap, "lang", None) != lang_code:
                if hasattr(ap, "set_lang"):
                    try: ap.set_lang(lang_code)
                    except Exception: pass
                elif hasattr(ap, "_retranslate"):
                    try:
                        ap.lang = lang_code
                        ap._retranslate()
                    except Exception:
                        pass

            for b in ap.findChildren(QPushButton):
                bt = (b.text() or "").strip()
                if bt in ("X", "✕", "✖", "×"):
                    b.setText("✕")
                    b.setFixedSize(30, 30)
                    b.setCursor(Qt.CursorShape.PointingHandCursor)
                    b.setStyleSheet(
                        "QPushButton { background: qradialgradient(cx:0.45, cy:0.35, radius:0.65, fx:0.4, fy:0.25, "
                        "stop:0 #F87171, stop:0.45 #DC2626, stop:0.88 #991B1B, stop:1 #450A0A); "
                        "color: #FFFFFF; border: 2px solid #CBD5E1; border-radius: 15px; "
                        "font-weight: 900; font-size: 13px; padding: 0px; }"
                        "QPushButton:hover { border-color: #FFFFFF; "
                        "background: qradialgradient(cx:0.45, cy:0.35, radius:0.65, fx:0.4, fy:0.25, "
                        "stop:0 #FCA5A5, stop:0.45 #EF4444, stop:0.88 #B91C1C, stop:1 #7F1D1D); }"
                        "QPushButton:pressed { padding-top: 2px; }"
                    )
                elif bt in ("◀", "▶", "<", ">", "◄", "►"):
                    b.setText("◀" if bt in ("◀", "<", "◄") else "▶")
                    b.setFixedSize(30, 30)
                    b.setCursor(Qt.CursorShape.PointingHandCursor)
                    b.setStyleSheet(
                        "QPushButton { background: qradialgradient(cx:0.45, cy:0.35, radius:0.65, fx:0.4, fy:0.25, "
                        "stop:0 #93C5FD, stop:0.35 #3B82F6, stop:0.82 #1E3A8A, stop:1 #0F172A); "
                        "color: #FFFFFF; border: 2px solid #CBD5E1; border-radius: 15px; "
                        "font-weight: 900; font-size: 12px; padding: 0px; }"
                        "QPushButton:hover { border-color: #FFFFFF; "
                        "background: qradialgradient(cx:0.45, cy:0.35, radius:0.65, fx:0.4, fy:0.25, "
                        "stop:0 #BAE6FD, stop:0.35 #0284C7, stop:0.82 #1D4ED8, stop:1 #1E3A8A); }"
                        "QPushButton:pressed { padding-top: 2px; }"
                    )

            badge = getattr(ap, "badge_lbl", None)
            if badge is not None:
                badge.setStyleSheet(
                    "QLabel { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
                    "stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254); "
                    "color: #FFFFFF; border: 1.5px solid rgba(147, 197, 253, 140); "
                    "border-radius: 9px; padding: 4px 12px; font-weight: 800; font-size: 12px; min-height: 24px; }"
                )
            for b in ap.findChildren(QPushButton):
                bt = (b.text() or "").strip()
                if any(k in bt for k in ("Послушать", "Listen", "试听", "Остановить", "Stop", "停止", "Заново", "Retry", "重来")):
                    b.setFixedHeight(30)
                    b.setCursor(Qt.CursorShape.PointingHandCursor)
                    b.setStyleSheet(
                        "QPushButton { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
                        "stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254); "
                        "color: #FFFFFF; border: 1.5px solid rgba(147, 197, 253, 150); "
                        "border-radius: 9px; padding: 4px 12px; font-weight: 700; font-size: 12px; }"
                        "QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
                        "stop:0 #38BDF8, stop:0.45 #0284C7, stop:0.55 #0369A1, stop:1 #0C4A6E); "
                        "border: 1.5px solid #FFFFFF; }"
                        "QPushButton:pressed { padding-top: 5px; }"
                    )
            _move_academy_metro_to_bottom_v4(win, ap)
            gp_open = _dock_games_into_score_slot(win)
            ms_open = _dock_school_into_score_slot(win) if gp_open is None else gp_open
            if ms_open is None:
                _dock_academy_into_score_slot(win, ap)
            else:
                tb = _get_transport_bar(win)
                if tb is not None and tb.isVisible(): tb.hide()
        except Exception:
            pass

def attach_modes_theme(win):
    if getattr(win, "_v4_modes_theme_ok", False):
        return
    win._v4_modes_theme_ok = True
    t = QTimer(win)
    t.setInterval(150)
    t.timeout.connect(lambda: style_all_learning_modes(win))
    t.start()


def _apply_classic_metronome_icon(btn):
    if btn is None:
        return
    try:
        cur_t = btn.text() or ""
        if "⏱" in cur_t:
            btn.setText(cur_t.replace("⏱", "").strip())
        if getattr(btn, "_v4_classic_metro_icon", False):
            return
        btn._v4_classic_metro_icon = True

        pm = QPixmap(18, 18)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # 1. Pyramid wooden body
        body = QPainterPath()
        body.moveTo(6.5, 1.8)
        body.lineTo(11.5, 1.8)
        body.lineTo(15.2, 16.2)
        body.lineTo(2.8, 16.2)
        body.closeSubpath()
        p.setPen(QPen(QColor("#29170E"), 1.1))
        p.setBrush(QColor("#5C3A21"))
        p.drawPath(body)

        # 2. Inner black face plate & center scale strip
        face = QPainterPath()
        face.moveTo(7.2, 3.2)
        face.lineTo(10.8, 3.2)
        face.lineTo(12.6, 11.2)
        face.lineTo(5.4, 11.2)
        face.closeSubpath()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#0F172A"))
        p.drawPath(face)

        # Scale ticks
        p.setPen(QPen(QColor("#CBD5E1"), 0.9))
        p.drawLine(9, 4, 9, 10)

        # 3. Tilted pendulum rod + brass weight (like the photo)
        p.setPen(QPen(QColor("#94A3B8"), 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(9, 11, 3, 4)
        p.setBrush(QColor("#D97706"))
        p.setPen(QPen(QColor("#FEF08A"), 0.8))
        p.drawRoundedRect(3, 5, 4, 3, 1.0, 1.0)

        p.end()
        btn.setIcon(QIcon(pm))
        btn.setIconSize(QSize(16, 16))
    except Exception:
        pass


_V4_SCHOOL_QSS = """
QFrame#MusicSchoolV4 {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0B2252, stop:1 #061333);
    border: 1px solid rgba(56, 189, 248, 70);
    border-radius: 10px;
    color: #F8FAFC;
}
QFrame#MusicSchoolV4 QLabel, QFrame#MusicSchoolV4 QFrame QLabel {
    color: #FFFFFF;
    background: transparent;
}
QFrame#MusicSchoolV4 QComboBox {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254);
    color: #FFFFFF;
    border: 1.5px solid rgba(147, 197, 253, 140);
    border-radius: 9px;
    padding: 4px 24px 4px 10px;
    font-weight: 700;
    font-size: 12px;
    min-height: 24px;
}
QFrame#MusicSchoolV4 QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254);
    color: #FFFFFF;
    border: 1.5px solid rgba(147, 197, 253, 140);
    border-radius: 9px;
    padding: 5px 12px;
    font-weight: 700;
    font-size: 12px;
}
QFrame#MusicSchoolV4 QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #38BDF8, stop:0.45 #0284C7, stop:0.55 #0369A1, stop:1 #0C4A6E);
    border: 1.5px solid #FFFFFF;
}
QFrame#MusicSchoolV4 QTabWidget::pane {
    border: 1px solid rgba(56, 189, 248, 60);
    border-radius: 8px;
    background: rgba(11, 34, 82, 220);
}
QFrame#MusicSchoolV4 QTabBar::tab {
    background: #0F2963;
    color: #CBD5E1;
    border: 1px solid rgba(56, 189, 248, 50);
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 5px 14px;
    margin-right: 3px;
    font-weight: 700;
}
QFrame#MusicSchoolV4 QTabBar::tab:selected {
    background: #0284C7;
    color: #FFFFFF;
    border-color: #7DD3FC;
}
QFrame#MusicSchoolV4 QTableWidget {
    background: #081A42;
    color: #F8FAFC;
    gridline-color: rgba(56, 189, 248, 40);
    border: 1px solid rgba(56, 189, 248, 60);
    border-radius: 8px;
}
QFrame#MusicSchoolV4 QHeaderView::section {
    background: #0E2B6B;
    color: #E0F2FE;
    padding: 5px;
    border: 1px solid rgba(56, 189, 248, 45);
    font-weight: 700;
}
"""

def _dock_school_into_score_slot(win):
    sv = getattr(win, "staff_view", None)
    if sv is None:
        return None
    sv_parent = sv.parentWidget()
    if sv_parent is None:
        return None

    ms = None
    for f in win.findChildren(QFrame):
        if type(f).__name__ == "MusicSchoolDialog" and f.isVisible():
            ms = f
            break

    if ms is None:
        return None

    # Hide AcademyPanel & LiveArrangerBar if user switched to School
    ap = win.findChild(QFrame, "AcademyPanel") or getattr(win, "_academy_panel", None)
    if ap is not None and ap.isVisible():
        try: ap.hide()
        except Exception: pass

    if not getattr(ms, "_v4_school_styled", False):
        ms._v4_school_styled = True
        ms.setObjectName("MusicSchoolV4")
        ms.setWindowFlags(Qt.WindowType.Widget)
        ms.setStyleSheet(_V4_SCHOOL_QSS)
        for fr in ms.findChildren(QFrame):
            st_f = (fr.styleSheet() or "").lower()
            if any(c in st_f for c in ("#f8fafc", "#f1f5f9", "#ffffff", "#f2f2f7", "white")):
                fr.setStyleSheet(
                    "QFrame { background: rgba(15, 41, 99, 210); border: 1px solid rgba(56, 189, 248, 85); border-radius: 9px; }"
                    "QLabel { color: #FFFFFF; background: transparent; font-weight: 700; }"
                )
        for lbl in ms.findChildren(QLabel):
            st_l = lbl.styleSheet() or ""
            if any(c in st_l.lower() for c in ("#1e293b", "#334155", "#475569", "#0f172a", "#64748b", "black")):
                lbl.setStyleSheet("color: #FFFFFF; background: transparent;")
        for b in ms.findChildren(QPushButton):
            bt = (b.text() or "").strip()
            if bt in ("X", "✕", "✖", "×", "Закрыть", "Close", "关闭"):
                b.setText("✕")
                b.setFixedSize(30, 30)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setStyleSheet(
                    "QPushButton { background: qradialgradient(cx:0.45, cy:0.35, radius:0.65, fx:0.4, fy:0.25, "
                    "stop:0 #F87171, stop:0.45 #DC2626, stop:0.88 #991B1B, stop:1 #450A0A); "
                    "color: #FFFFFF; border: 2px solid #CBD5E1; border-radius: 15px; "
                    "font-weight: 900; font-size: 13px; padding: 0px; }"
                    "QPushButton:hover { border-color: #FFFFFF; }"
                )

    if ms.parentWidget() is not sv_parent:
        ms.setParent(sv_parent)
        ms.show()

    target_rect = sv.geometry()
    if target_rect.width() > 50 and target_rect.height() > 50:
        if ms.geometry() != target_rect:
            ms.setGeometry(target_rect)
    ms.raise_()
    return ms


_V4_GAMES_QSS = """
QFrame#PianoGamesPanel {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0B2252, stop:1 #061333);
    border: 1px solid rgba(56, 189, 248, 70);
    border-radius: 10px;
    color: #F8FAFC;
}
QFrame#PianoGamesPanel QLabel {
    color: #FFFFFF;
    background: transparent;
}
QFrame#PianoGamesPanel QComboBox {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254);
    color: #FFFFFF;
    border: 1.5px solid rgba(147, 197, 253, 140);
    border-radius: 9px;
    padding: 4px 24px 4px 10px;
    font-weight: 700;
    font-size: 12px;
    min-height: 24px;
}
QFrame#PianoGamesPanel QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254);
    color: #FFFFFF;
    border: 1.5px solid rgba(147, 197, 253, 140);
    border-radius: 9px;
    padding: 4px 12px;
    font-weight: 700;
    font-size: 12px;
}
QFrame#PianoGamesPanel QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #38BDF8, stop:0.45 #0284C7, stop:0.55 #0369A1, stop:1 #0C4A6E);
    border: 1.5px solid #FFFFFF;
}
QFrame#PianoGamesPanel QTabWidget::pane {
    border: 1px solid rgba(56, 189, 248, 60);
    border-radius: 8px;
    background: rgba(11, 34, 82, 220);
}
QFrame#PianoGamesPanel QTabBar::tab {
    background: #0F2963;
    color: #CBD5E1;
    border: 1px solid rgba(56, 189, 248, 50);
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 5px 10px;
    margin-right: 2px;
    font-weight: 700;
    font-size: 11px;
}
QFrame#PianoGamesPanel QTabBar::tab:selected {
    background: #0284C7;
    color: #FFFFFF;
    border-color: #7DD3FC;
}
"""

def _dock_games_into_score_slot(win):
    sv = getattr(win, "staff_view", None)
    if sv is None:
        return None
    sv_parent = sv.parentWidget()
    if sv_parent is None:
        return None

    gp = win.findChild(QFrame, "PianoGamesPanel")
    if gp is None:
        for f in win.findChildren(QFrame):
            if type(f).__name__ == "PianoGamesPanel":
                gp = f
                break
    if gp is None or not gp.isVisible():
        return None

    # Hide AcademyPanel, MusicSchoolDialog & LiveArrangerBar if open
    for other in win.findChildren(QFrame):
        if other is not gp and type(other).__name__ in ("AcademyPanel", "MusicSchoolDialog") and other.isVisible():
            try: other.hide()
            except Exception: pass

    if not getattr(gp, "_v4_games_styled", False):
        gp._v4_games_styled = True
        gp.setWindowFlags(Qt.WindowType.Widget)
        gp.setMinimumHeight(140)
        gp.setStyleSheet(_V4_GAMES_QSS)
        if gp.layout() is not None:
            gp.layout().setContentsMargins(8, 4, 8, 4)
            gp.layout().setSpacing(4)
        for ch_w in gp.findChildren(QWidget):
            if ch_w.layout() is not None and ch_w is not gp:
                ch_w.layout().setContentsMargins(6, 3, 6, 3)
                ch_w.layout().setSpacing(4)
            cn_g = type(ch_w).__name__
            if any(k in cn_g for k in ("Canvas", "Field", "Stage", "View", "Board", "NoteFall", "Game")):
                ch_w.setMinimumHeight(165)
                ch_w.setMaximumHeight(16777215)
                if ch_w.parentWidget() is not None and ch_w.parentWidget().layout() is not None:
                    p_lay = ch_w.parentWidget().layout()
                    idx_c = p_lay.indexOf(ch_w)
                    if idx_c >= 0 and hasattr(p_lay, "setStretch"):
                        p_lay.setStretch(idx_c, 10)
        for lbl in gp.findChildren(QLabel):
            st_l = (lbl.styleSheet() or "").lower()
            if any(c in st_l for c in ("#1e293b", "#334155", "#475569", "#0f172a", "#64748b", "black")):
                lbl.setStyleSheet("color: #FFFFFF; background: transparent;")
        for b in gp.findChildren(QPushButton):
            bt = (b.text() or "").strip()
            if bt in ("X", "✕", "✖", "×", "Закрыть", "Close", "关闭"):
                b.setText("✕")
                b.setFixedSize(30, 30)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setStyleSheet(
                    "QPushButton { background: qradialgradient(cx:0.45, cy:0.35, radius:0.65, fx:0.4, fy:0.25, "
                    "stop:0 #F87171, stop:0.45 #DC2626, stop:0.88 #991B1B, stop:1 #450A0A); "
                    "color: #FFFFFF; border: 2px solid #CBD5E1; border-radius: 15px; "
                    "font-weight: 900; font-size: 13px; padding: 0px; }"
                    "QPushButton:hover { border-color: #FFFFFF; }"
                )

    if gp.parentWidget() is not sv_parent:
        if gp.parentWidget() is not None and gp.parentWidget().layout() is not None:
            gp.parentWidget().layout().removeWidget(gp)
        gp.setParent(sv_parent)
        gp.show()

    target_rect = sv.geometry()
    if target_rect.width() > 50 and target_rect.height() > 50:
        if gp.geometry() != target_rect:
            gp.setGeometry(target_rect)
    gp.raise_()
    return gp


def _ensure_arranger_and_smart_tab_v4(win):
    if not getattr(win, "_v4_melody_arranger_attached", False):
        win._v4_melody_arranger_attached = True
        try:
            import v3_melody_arranger
            if hasattr(v3_melody_arranger, "attach_melody_arranger"):
                v3_melody_arranger.attach_melody_arranger(win)
        except Exception:
            pass
        try:
            import v3_piano_games
            if hasattr(v3_piano_games, "attach_piano_games"):
                v3_piano_games.attach_piano_games(win)
        except Exception:
            pass

    # Bind "Подбор баса и ритма" menu action to open PianoGamesPanel on tab 6
    from PyQt6.QtGui import QAction
    for act in win.findChildren(QAction):
        at = (act.text() or "").lower()
        if any(k in at for k in ("подбор баса", "bass & rhythm", "低音与节奏")):
            if not getattr(act, "_v4_smart_bound", False):
                act._v4_smart_bound = True
                def _open_smart_tab(_=False):
                    try:
                        import v3_piano_games
                        if hasattr(v3_piano_games, "open_piano_games"):
                            v3_piano_games.open_piano_games(win, start_tab=6)
                        else:
                            v3_piano_games.attach_piano_games(win)
                    except Exception:
                        pass
                    gp = win.findChild(QFrame, "PianoGamesPanel")
                    if gp is not None:
                        gp.show()
                        gp.raise_()
                        tw = getattr(gp, "tabs", None)
                        if tw is not None and tw.count() >= 7:
                            tw.setCurrentIndex(6)
                act.triggered.connect(_open_smart_tab)

_orig_salm_arr = style_all_learning_modes
def style_all_learning_modes(win):
    _ensure_arranger_and_smart_tab_v4(win)
    _orig_salm_arr(win)



_V4_ARRANGER_QSS = """
QFrame#LiveArrangerBar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0B2252, stop:1 #061333);
    border: 1px solid rgba(56, 189, 248, 85);
    border-radius: 9px;
    color: #FFFFFF;
}
QFrame#LiveArrangerBar QLabel {
    color: #FFFFFF;
    background: transparent;
    font-weight: 700;
    font-size: 12px;
}
QFrame#LiveArrangerBar QComboBox {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254);
    color: #FFFFFF;
    border: 1.5px solid rgba(147, 197, 253, 140);
    border-radius: 8px;
    padding: 3px 22px 3px 10px;
    font-weight: 700;
    font-size: 12px;
    min-height: 24px;
}
QFrame#LiveArrangerBar QComboBox:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #38BDF8, stop:0.45 #0284C7, stop:0.55 #0369A1, stop:1 #0C4A6E);
    border: 1.5px solid #FFFFFF;
}
QFrame#LiveArrangerBar QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #2B6CB0, stop:0.45 #1A4999, stop:0.55 #103478, stop:1 #0A2254);
    color: #FFFFFF;
    border: 1.5px solid rgba(147, 197, 253, 150);
    border-radius: 8px;
    padding: 4px 12px;
    font-weight: 700;
    font-size: 12px;
    min-height: 24px;
}
QFrame#LiveArrangerBar QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #38BDF8, stop:0.45 #0284C7, stop:0.55 #0369A1, stop:1 #0C4A6E);
    border: 1.5px solid #FFFFFF;
}
"""

def _dock_melody_arranger_to_player_slot_v4(win):
    arr_bar = win.findChild(QFrame, "LiveArrangerBar") or getattr(win, "_v3_arranger_bar", None)
    if arr_bar is not None and arr_bar.isVisible():
        any_mode = any(
            f.isVisible() and type(f).__name__ in ("AcademyPanel", "MusicSchoolDialog", "PianoGamesPanel")
            for f in win.findChildren(QFrame)
        )
        if any_mode:
            arr_bar.hide()
            return
    arr_bar = win.findChild(QFrame, "LiveArrangerBar") or getattr(win, "_v3_arranger_bar", None)
    if arr_bar is None or not arr_bar.isVisible():
        return

    if not getattr(arr_bar, "_v4_arr_styled", False):
        arr_bar._v4_arr_styled = True
        arr_bar.setObjectName("LiveArrangerBar")
        arr_bar.setStyleSheet(_V4_ARRANGER_QSS)
        arr_bar.setMaximumHeight(42)
        if arr_bar.layout() is not None:
            arr_bar.layout().setContentsMargins(8, 4, 8, 4)
            arr_bar.layout().setSpacing(6)
        for lbl in arr_bar.findChildren(QLabel):
            lbl.setStyleSheet("color: #FFFFFF; background: transparent; font-weight: 700; font-size: 12px;")
        for b in arr_bar.findChildren(QPushButton):
            bt = (b.text() or "").strip()
            if bt in ("X", "✕", "✖", "×"):
                b.setText("✕")
                b.setFixedSize(28, 28)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setStyleSheet(
                    "QPushButton { background: qradialgradient(cx:0.45, cy:0.35, radius:0.65, fx:0.4, fy:0.25, "
                    "stop:0 #F87171, stop:0.45 #DC2626, stop:0.88 #991B1B, stop:1 #450A0A); "
                    "color: #FFFFFF; border: 2px solid #CBD5E1; border-radius: 14px; "
                    "font-weight: 900; font-size: 12px; padding: 0px; }"
                    "QPushButton:hover { border-color: #FFFFFF; }"
                )
            elif any(k in bt for k in ("Сброс", "Reset", "重置")):
                b.hide()
                b.setMaximumWidth(110)

    # Keep Play toolbar visible and place LiveArrangerBar directly below Play toolbar
    tb = _get_transport_bar(win)
    if tb is not None and tb.isVisible():
        th = tb.height()
        if th > 10:
            for ch in tb.findChildren(QWidget):
                if ch.parentWidget() is tb and ch.isVisible() and ch.height() < th:
                    cy = max(1, (th - ch.height()) // 2)
                    if ch.y() != cy:
                        ch.move(ch.x(), cy)
    if tb is not None and not tb.isVisible():
        tb.show()

    sv = getattr(win, "staff_view", None)
    if sv is not None and sv.parentWidget() is not None and sv.parentWidget().layout() is not None:
        lay = sv.parentWidget().layout()
        sv_idx = lay.indexOf(sv)
        cur_idx = lay.indexOf(arr_bar)
        if sv_idx >= 0 and cur_idx != sv_idx - 1 and hasattr(lay, "insertWidget"):
            if arr_bar.parentWidget() is not sv.parentWidget():
                arr_bar.setParent(sv.parentWidget())
            lay.insertWidget(sv_idx, arr_bar)
            arr_bar.show()
_orig_salm_darr = style_all_learning_modes
def style_all_learning_modes(win):
    _orig_salm_darr(win)
    try:
        _dock_melody_arranger_to_player_slot_v4(win)
    except Exception:
        pass





def _bind_arranger_triggers_v4(win):
    from PyQt6.QtWidgets import QAbstractButton, QFrame
    from PyQt6.QtGui import QAction
    import v3_melody_arranger
    if getattr(win, "_v3_arranger_bar", None) is None:
        v3_melody_arranger.attach_melody_arranger(win)

    def _open_arranger(_=False):
        v3_melody_arranger.attach_melody_arranger(win)
        bar = getattr(win, "_v3_arranger_bar", None)
        if bar is not None:
            bar.start_session()
            bar.show()
            bar.raise_()

    for obj in list(win.findChildren(QAbstractButton)) + list(win.findChildren(QAction)):
        txt = (obj.text() or "").lower()
        if any(k in txt for k in ("подбор баса", "бас и ритм", "bass & rhythm", "低音与节奏")):
            if not getattr(obj, "_v4_arr_btn_bound", False):
                obj._v4_arr_btn_bound = True
                try: obj.clicked.disconnect()
                except Exception: pass
                try: obj.triggered.disconnect()
                except Exception: pass
                if hasattr(obj, "clicked"):
                    obj.clicked.connect(_open_arranger)
                if hasattr(obj, "triggered"):
                    obj.triggered.connect(_open_arranger)

_orig_salm_bind = style_all_learning_modes
def style_all_learning_modes(win):
    _orig_salm_bind(win)
    try:
        _bind_arranger_triggers_v4(win)
    except Exception:
        pass


def _apply_v4_window_icon(win):
    try:
        import os, sys
        from PyQt6.QtGui import QIcon
        from PyQt6.QtWidgets import QApplication
        for base in (getattr(sys, "_MEIPASS", ""), os.path.dirname(os.path.abspath(__file__)), os.path.dirname(sys.executable)):
            if not base: continue
            p = os.path.join(base, "nowpiano_v41.ico")
            if os.path.exists(p):
                ic = QIcon(p)
                if not ic.isNull():
                    win.setWindowIcon(ic)
                    if QApplication.instance() is not None:
                        QApplication.instance().setWindowIcon(ic)
                    break
        if "V4.1" in (win.windowTitle() or ""):
            win.setWindowTitle("NowPiano")
    except Exception:
        pass

_orig_amt_icon = attach_modes_theme
def attach_modes_theme(win):
    _apply_v4_window_icon(win)
    _orig_amt_icon(win)


def _strip_midi_menu_actions(m):
    try:
        drop_keys = (
            "начать запись", "пауза / продолжить", "пауза/продолжить", "завершить запись", "сохранить midi",
            "start recording", "pause / resume", "pause/resume", "stop recording", "save midi",
            "开始录制", "暂停/继续", "停止录制", "保存 midi"
        )
        for act in list(m.actions()):
            at = (act.text() or "").strip().lower()
            if any(k in at for k in drop_keys):
                m.removeAction(act)
        acts = m.actions()
        while acts and acts[-1].isSeparator():
            m.removeAction(acts[-1])
            acts = m.actions()
    except Exception:
        pass

def _clean_midi_dropdown_v4(win):
    try:
        from PyQt6.QtWidgets import QPushButton, QToolButton, QMenu
        for obj in list(win.findChildren((QPushButton, QToolButton))) + list(win.findChildren(QMenu)):
            m = obj if isinstance(obj, QMenu) else (obj.menu() if hasattr(obj, "menu") else None)
            if m is not None:
                _strip_midi_menu_actions(m)
                if not getattr(m, "_v4_midi_clean_hooked", False):
                    m._v4_midi_clean_hooked = True
                    m.aboutToShow.connect(lambda menu=m: _strip_midi_menu_actions(menu))
    except Exception:
        pass

_orig_salm_midi = style_all_learning_modes
def style_all_learning_modes(win):
    _orig_salm_midi(win)
    _clean_midi_dropdown_v4(win)


try:
    from PyQt6.QtWidgets import QMenu as _V4QM
    if not getattr(_V4QM, "_v4_qmenu_exec_patched", False):
        _V4QM._v4_qmenu_exec_patched = True
        _orig_qm_exec = _V4QM.exec
        _orig_qm_popup = _V4QM.popup
        def _v4_clean_any_menu(m):
            try:
                drop_keys = (
                    "начать запись", "пауза / продолжить", "пауза/продолжить", "завершить запись", "сохранить midi",
                    "start recording", "pause / resume", "pause/resume", "stop recording", "save midi",
                    "开始录制", "暂停/继续", "停止录制", "保存 midi"
                )
                for act in list(m.actions()):
                    at = (act.text() or "").strip().lower()
                    if any(k in at for k in drop_keys):
                        m.removeAction(act)
                acts = m.actions()
                while acts and acts[-1].isSeparator():
                    m.removeAction(acts[-1])
                    acts = m.actions()
            except Exception:
                pass
        def _v4_qm_exec(self, *a, **kw):
            _v4_clean_any_menu(self)
            return _orig_qm_exec(self, *a, **kw)
        def _v4_qm_popup(self, *a, **kw):
            _v4_clean_any_menu(self)
            return _orig_qm_popup(self, *a, **kw)
        _V4QM.exec = _v4_qm_exec
        _V4QM.popup = _v4_qm_popup
except Exception:
    pass


try:
    from PyQt6.QtWidgets import QMenu as _V4QM
    from PyQt6.QtGui import QAction as _V4QA
    def _v4_hide_rec_actions(m):
        try:
            drop_keys = (
                "начать запись", "пауза / продолжить", "пауза/продолжить", "завершить запись", "сохранить midi",
                "start recording", "pause / resume", "pause/resume", "stop recording", "save midi",
                "开始录制", "暂停/继续", "停止录制", "保存 midi"
            )
            for act in list(m.actions()):
                at = (act.text() or "").strip().lower()
                if any(k in at for k in drop_keys):
                    act.setVisible(False)
                    act.setEnabled(False)
                    m.removeAction(act)
            acts = [a for a in m.actions() if a.isVisible()]
            while acts and acts[-1].isSeparator():
                acts[-1].setVisible(False)
                m.removeAction(acts[-1])
                acts = [a for a in m.actions() if a.isVisible()]
        except Exception:
            pass
    if not getattr(_V4QM, "_v4_qm_patched2", False):
        _V4QM._v4_qm_patched2 = True
        _o_exec = _V4QM.exec
        _o_popup = _V4QM.popup
        def _p_exec(self, *a, **kw):
            _v4_hide_rec_actions(self)
            return _o_exec(self, *a, **kw)
        def _p_popup(self, *a, **kw):
            _v4_hide_rec_actions(self)
            return _o_popup(self, *a, **kw)
        _V4QM.exec = _p_exec
        _V4QM.popup = _p_popup
except Exception:
    pass


def _v4_open_btn_i18n_fix(win):
    try:
        import os, sys
        from PyQt6.QtGui import QIcon
        from PyQt6.QtWidgets import QPushButton, QToolButton, QApplication

        if not getattr(win, "_v4_taskbar_ico_set", False):
            for base in (getattr(sys, "_MEIPASS", ""), os.path.dirname(os.path.abspath(__file__)), os.path.dirname(sys.executable), os.path.join(os.path.dirname(sys.executable), "_internal")):
                if not base:
                    continue
                p = os.path.join(base, "nowpiano_v41.ico")
                if os.path.exists(p):
                    ic = QIcon(p)
                    if not ic.isNull():
                        win.setWindowIcon(ic)
                        if QApplication.instance() is not None:
                            QApplication.instance().setWindowIcon(ic)
                        win._v4_taskbar_ico_set = True
                        break

        open_fn = None
        for attr in ("open_file", "_open_file", "on_open", "_on_open", "load_file", "open_dialog"):
            fn = getattr(win, attr, None)
            if callable(fn):
                open_fn = fn
                break

        for b in win.findChildren((QPushButton, QToolButton)):
            txt = (b.text() or "").strip()
            if txt in ("Open", "打开", "Открыть") and not getattr(b, "_v4_open_i18n_ok", False):
                b._v4_open_i18n_ok = True
                if open_fn is not None:
                    try:
                        b.clicked.disconnect()
                    except Exception:
                        pass
                    b.clicked.connect(lambda _=False, f=open_fn: f())
    except Exception:
        pass

_orig_salm_open_i18n = style_all_learning_modes
def style_all_learning_modes(win):
    _orig_salm_open_i18n(win)
    _v4_open_btn_i18n_fix(win)
