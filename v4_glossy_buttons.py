from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF, QEvent, QObject
from PyQt6.QtGui import QPainter, QColor, QPen, QLinearGradient, QRadialGradient, QPainterPath
from PyQt6.QtWidgets import QPushButton, QToolButton, QToolBar

class _GlossyChrome3DFilter(QObject):
    def _kind(self, obj):
        s = f"{obj.objectName()} {obj.text()} {obj.toolTip()}".lower()
        if any(w in s for w in ("clear", "очист", "清空")): return "broom"
        if any(w in s for w in ("rec", "запис", "●", "⏺")): return "rec"
        if any(w in s for w in ("loop", "повтор", "цикл", "🔁")): return "loop"
        if any(w in s for w in ("stop", "стоп", "■", "⏹")): return "stop"
        if any(w in s for w in ("prev", "начал", "start", "⏮", "|◀")): return "prev"
        if any(w in s for w in ("pause", "пауз", "⏸", "||")): return "pause"
        if any(w in s for w in ("play", "пуск", "игра", "воспроизв", "▶")): return "play"
        return None

    def _draw_icon(self, p: QPainter, k: str, cx: float, cy: float, r: float):
        for dy, col in ((1.3, QColor(0, 12, 36, 145)), (0.0, QColor("#FFFFFF"))):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(col)
            if k == "play":
                pt = QPainterPath()
                pt.moveTo(cx - r * 0.30, cy - r * 0.44 + dy)
                pt.lineTo(cx + r * 0.48, cy + dy)
                pt.lineTo(cx - r * 0.30, cy + r * 0.44 + dy)
                pt.closeSubpath()
                p.drawPath(pt)
            elif k == "pause":
                bw, bh = r * 0.24, r * 0.76
                p.drawRoundedRect(QRectF(cx - r * 0.35, cy - bh * 0.5 + dy, bw, bh), 2.0, 2.0)
                p.drawRoundedRect(QRectF(cx + r * 0.11, cy - bh * 0.5 + dy, bw, bh), 2.0, 2.0)
            elif k == "stop":
                sz = r * 0.72
                p.drawRoundedRect(QRectF(cx - sz * 0.5, cy - sz * 0.5 + dy, sz, sz), 2.2, 2.2)
            elif k == "prev":
                p.drawRoundedRect(QRectF(cx - r * 0.42, cy - r * 0.38 + dy, r * 0.16, r * 0.76), 1.5, 1.5)
                pt = QPainterPath()
                pt.moveTo(cx + r * 0.42, cy - r * 0.40 + dy)
                pt.lineTo(cx - r * 0.20, cy + dy)
                pt.lineTo(cx + r * 0.42, cy + r * 0.40 + dy)
                pt.closeSubpath()
                p.drawPath(pt)
            elif k == "rec":
                p.drawEllipse(QPointF(cx, cy + dy), r * 0.42, r * 0.42)
            elif k == "loop":
                p.setPen(QPen(col, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawArc(QRectF(cx - r * 0.42, cy - r * 0.34 + dy, r * 0.84, r * 0.68), 35 * 16, 280 * 16)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(col)
                ar = QPainterPath()
                ar.moveTo(cx + r * 0.45, cy - r * 0.08 + dy)
                ar.lineTo(cx + r * 0.20, cy - r * 0.30 + dy)
                ar.lineTo(cx + r * 0.52, cy - r * 0.34 + dy)
                ar.closeSubpath()
                p.drawPath(ar)
            elif k == "broom":
                p.setPen(QPen(col, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(QPointF(cx + r * 0.38, cy - r * 0.40 + dy), QPointF(cx - r * 0.04, cy + r * 0.02 + dy))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(col)
                br = QPainterPath()
                br.moveTo(cx - r * 0.15, cy - r * 0.06 + dy)
                br.lineTo(cx + r * 0.08, cy + r * 0.17 + dy)
                br.lineTo(cx - r * 0.18, cy + r * 0.45 + dy)
                br.lineTo(cx - r * 0.43, cy + r * 0.20 + dy)
                br.closeSubpath()
                p.drawPath(br)

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Paint and isinstance(obj, (QPushButton, QToolButton)):
            p = QPainter(obj)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            W, H = float(obj.width()), float(obj.height())
            cx, cy = W * 0.5, H * 0.5
            R = min(W, H) * 0.5 - 1.0
            down = obj.isDown() or obj.isChecked()
            hov = obj.underMouse()
            k = self._kind(obj)

            # Drop shadow
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(2, 6, 20, 170))
            p.drawEllipse(QPointF(cx, cy + 1.5), R, R)

            # Chrome silver metallic ring (as in reference image)
            rim = QLinearGradient(cx - R, cy - R, cx + R, cy + R)
            rim.setColorAt(0.0, QColor("#FFFFFF"))
            rim.setColorAt(0.25, QColor("#94A3B8"))
            rim.setColorAt(0.50, QColor("#F1F5F9"))
            rim.setColorAt(0.78, QColor("#475569"))
            rim.setColorAt(1.0, QColor("#CBD5E1"))
            p.setPen(QPen(QColor("#0F172A"), 0.9))
            p.setBrush(rim)
            p.drawEllipse(QPointF(cx, cy), R, R)

            r_in = R - 3.2
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#091124"))
            p.drawEllipse(QPointF(cx, cy), r_in + 0.6, r_in + 0.6)

            # Glossy 3D sphere dome (Red for Record, Electric Blue for others)
            dy = 1.0 if down else 0.0
            dome = QRadialGradient(cx, cy + r_in * 0.35 + dy, r_in * 1.15)
            win_ref = obj.window() if hasattr(obj, "window") else None
            mr_ref = getattr(win_ref, "midi_recorder", None) if win_ref is not None else None
            is_rec_active = (k == "rec" and mr_ref is not None and getattr(mr_ref, "state", "stopped") == "recording")
            if is_rec_active:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(239, 68, 68, 135))
                p.drawEllipse(QPointF(cx, cy), R + 2.5, R + 2.5)
                dome.setColorAt(0.0, QColor("#FCA5A5"))
                dome.setColorAt(0.45, QColor("#EF4444"))
                dome.setColorAt(1.0, QColor("#991B1B"))
            elif k == "rec":
                dome.setColorAt(0.0, QColor("#F87171") if not down else QColor("#FCA5A5"))
                dome.setColorAt(0.55, QColor("#B91C1C"))
                dome.setColorAt(1.0, QColor("#450A0A"))
            elif down:
                dome.setColorAt(0.0, QColor("#7DD3FC"))
                dome.setColorAt(0.55, QColor("#475569"))
                dome.setColorAt(1.0, QColor("#0C4A6E"))
            elif hov:
                dome.setColorAt(0.0, QColor("#60A5FA"))
                dome.setColorAt(0.55, QColor("#2563EB"))
                dome.setColorAt(1.0, QColor("#1E3A8A"))
            else:
                dome.setColorAt(0.0, QColor("#94A3B8"))
                dome.setColorAt(0.52, QColor("#475569"))
                dome.setColorAt(1.0, QColor("#082F49"))
            p.setBrush(dome)
            p.drawEllipse(QPointF(cx, cy + dy), r_in, r_in)

            # Glossy glass crescent reflection + specular dots
            clip = QPainterPath()
            clip.addEllipse(QPointF(cx, cy + dy), r_in - 0.5, r_in - 0.5)
            p.save()
            p.setClipPath(clip)
            gl = QLinearGradient(cx, cy - r_in + dy, cx, cy + r_in * 0.15 + dy)
            gl.setColorAt(0.0, QColor(255, 255, 255, 210))
            gl.setColorAt(0.65, QColor(255, 255, 255, 60))
            gl.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.setBrush(gl)
            p.drawEllipse(QPointF(cx, cy - r_in * 0.42 + dy), r_in * 0.88, r_in * 0.62)
            p.setBrush(QColor(255, 255, 255, 180))
            p.drawEllipse(QPointF(cx - r_in * 0.34, cy - r_in * 0.52 + dy), 2.1, 1.3)
            p.drawEllipse(QPointF(cx - r_in * 0.14, cy - r_in * 0.60 + dy), 1.3, 0.9)
            p.restore()

            if k is not None:
                self._draw_icon(p, k, cx, cy + dy, r_in)
            elif not obj.icon().isNull():
                p.drawPixmap(int(cx - 8.5), int(cy - 8.5 + dy), obj.icon().pixmap(17, 17))
            elif obj.text().strip():
                p.setPen(QColor("#FFFFFF"))
                p.drawText(QRectF(0, dy, W, H), Qt.AlignmentFlag.AlignCenter, obj.text().strip())

            p.end()
            return True
        return False

def apply_glossy_chrome_buttons(win):
    if not hasattr(win, "_glossy_chrome_flt"):
        win._glossy_chrome_flt = _GlossyChrome3DFilter(win)
    flt = win._glossy_chrome_flt
    for tb in win.findChildren(QToolBar):
        for b in tb.findChildren((QPushButton, QToolButton)):
            s = f"{b.objectName()} {b.text()} {b.toolTip()}".lower()
            if any(w in s for w in ("clear", "очист", "清空")):
                b.setStyleSheet("")
                b.setText("")
                b.setToolTip("Очистить")
            b.setMinimumSize(38, 38)
            b.setMaximumSize(38, 38)
            b.setFixedSize(38, 38)
            if not getattr(b, "_glossy_ok", False):
                b._glossy_ok = True
                b.installEventFilter(flt)
            b.update()
class _SidebarGlossy3DFilter(QObject):
    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Paint and isinstance(obj, (QPushButton, QToolButton)):
            p = QPainter(obj)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            W, H = float(obj.width()), float(obj.height())
            down = obj.isDown() or obj.isChecked()
            hov = obj.underMouse()
            is_circle = (W <= 44.0)
            rad = (min(W, H) * 0.5 - 1.0) if is_circle else (H * 0.5 - 1.0)

            # 1. Outer soft drop shadow
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(2, 6, 20, 165))
            p.drawRoundedRect(QRectF(1.0, 2.2, W - 2.0, H - 1.5), rad, rad)

            # 2. Chrome silver metallic bezel
            rim = QLinearGradient(0.0, 0.0, W, H)
            rim.setColorAt(0.0, QColor("#FFFFFF"))
            rim.setColorAt(0.28, QColor("#94A3B8"))
            rim.setColorAt(0.55, QColor("#F1F5F9"))
            rim.setColorAt(0.82, QColor("#475569"))
            rim.setColorAt(1.0, QColor("#CBD5E1"))
            p.setPen(QPen(QColor("#0F172A"), 0.8))
            p.setBrush(rim)
            p.drawRoundedRect(QRectF(1.0, 1.0, W - 2.0, H - 2.0), rad, rad)

            # Inner dark groove
            in_r = QRectF(3.5, 3.5, W - 7.0, H - 7.0)
            in_rad = max(4.0, rad - 2.5)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#091124"))
            p.drawRoundedRect(in_r.adjusted(-0.5, -0.5, 0.5, 0.5), in_rad + 0.5, in_rad + 0.5)

            # 3. Glossy electric-blue 3D dome
            dy = 1.0 if down else 0.0
            dome_r = in_r.translated(0.0, dy)
            dome = QRadialGradient(dome_r.center().x(), dome_r.center().y() + dome_r.height() * 0.3, max(dome_r.width(), dome_r.height()) * 0.7)
            if down:
                dome.setColorAt(0.0, QColor("#7DD3FC"))
                dome.setColorAt(0.55, QColor("#475569"))
                dome.setColorAt(1.0, QColor("#0C4A6E"))
            elif hov:
                dome.setColorAt(0.0, QColor("#60A5FA"))
                dome.setColorAt(0.55, QColor("#2563EB"))
                dome.setColorAt(1.0, QColor("#1E3A8A"))
            else:
                dome.setColorAt(0.0, QColor("#94A3B8"))
                dome.setColorAt(0.52, QColor("#475569"))
                dome.setColorAt(1.0, QColor("#082F49"))
            p.setBrush(dome)
            p.drawRoundedRect(dome_r, in_rad, in_rad)

            # 4. Top glass crescent reflection + specular dots
            clip = QPainterPath()
            clip.addRoundedRect(dome_r.adjusted(0.4, 0.4, -0.4, -0.4), in_rad, in_rad)
            p.save()
            p.setClipPath(clip)
            gl = QLinearGradient(0.0, dome_r.top(), 0.0, dome_r.center().y() + 2.0)
            gl.setColorAt(0.0, QColor(255, 255, 255, 200))
            gl.setColorAt(0.65, QColor(255, 255, 255, 55))
            gl.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.setBrush(gl)
            p.drawEllipse(QRectF(dome_r.left() + 2.0, dome_r.top() - dome_r.height() * 0.25, dome_r.width() - 4.0, dome_r.height() * 0.78))
            if is_circle:
                p.setBrush(QColor(255, 255, 255, 180))
                p.drawEllipse(QPointF(dome_r.center().x() - 4.5, dome_r.top() + 3.5), 1.8, 1.1)
                p.drawEllipse(QPointF(dome_r.center().x() - 1.5, dome_r.top() + 2.3), 1.1, 0.8)
            p.restore()

            # 5. Icon & text
            ico = obj.icon()
            txt = (obj.text() or "").strip()
            p.setPen(QColor("#FFFFFF"))
            p.setFont(obj.font())
            if is_circle:
                if not ico.isNull():
                    p.drawPixmap(int(dome_r.center().x() - 11.0), int(dome_r.center().y() - 11.0), ico.pixmap(22, 22))
                elif txt:
                    p.drawText(dome_r, Qt.AlignmentFlag.AlignCenter, txt)
            else:
                if not ico.isNull():
                    p.drawPixmap(int(dome_r.left() + 7.0), int(dome_r.center().y() - 11.0), ico.pixmap(22, 22))
                    tr = QRectF(dome_r.left() + 33.0, dome_r.top(), dome_r.width() - 37.0, dome_r.height())
                    p.drawText(tr, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, txt)
                else:
                    p.drawText(dome_r, Qt.AlignmentFlag.AlignCenter, txt)

            p.end()
            return True
        return False

_orig_apply_gc = apply_glossy_chrome_buttons
def apply_glossy_chrome_buttons(win):
    _orig_apply_gc(win)
    sb = getattr(win, "_v4_sidebar", None)
    if sb is None:
        return
    if not hasattr(win, "_sb_glossy_flt"):
        win._sb_glossy_flt = _SidebarGlossy3DFilter(win)
    sflt = win._sb_glossy_flt
    for b in sb.findChildren((QPushButton, QToolButton)):
        b.setMinimumHeight(38)
        b.setMaximumHeight(38)
        if not getattr(b, "_sb_glossy_ok", False):
            b._sb_glossy_ok = True
            b.installEventFilter(sflt)
        b.update()

class _HeaderTileGlossy3DFilter(QObject):
    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Paint and isinstance(obj, (QPushButton, QToolButton)):
            p = QPainter(obj)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            W, H = float(obj.width()), float(obj.height())
            down = obj.isDown() or obj.isChecked()
            hov = obj.underMouse()
            rad = 13.0

            # 1. Outer drop shadow
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(2, 6, 20, 175))
            p.drawRoundedRect(QRectF(1.0, 2.5, W - 2.0, H - 2.0), rad, rad)

            # 2. Chrome silver metallic bezel (keeping exact rectangular tile shape)
            rim = QLinearGradient(0.0, 0.0, W, H)
            rim.setColorAt(0.0, QColor("#FFFFFF"))
            rim.setColorAt(0.28, QColor("#94A3B8"))
            rim.setColorAt(0.55, QColor("#F1F5F9"))
            rim.setColorAt(0.82, QColor("#475569"))
            rim.setColorAt(1.0, QColor("#CBD5E1"))
            p.setPen(QPen(QColor("#0F172A"), 0.85))
            p.setBrush(rim)
            p.drawRoundedRect(QRectF(1.0, 1.0, W - 2.0, H - 2.5), rad, rad)

            # Inner dark groove
            in_r = QRectF(3.5, 3.5, W - 7.0, H - 7.5)
            in_rad = 10.5
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#091124"))
            p.drawRoundedRect(in_r.adjusted(-0.5, -0.5, 0.5, 0.5), in_rad + 0.5, in_rad + 0.5)

            # 3. Glossy 3D dome
            dy = 1.0 if down else 0.0
            dome_r = in_r.translated(0.0, dy)
            dome = QRadialGradient(dome_r.center().x(), dome_r.center().y() + dome_r.height() * 0.35, max(dome_r.width(), dome_r.height()) * 0.72)
            if down:
                dome.setColorAt(0.0, QColor("#7DD3FC"))
                dome.setColorAt(0.55, QColor("#1D4ED8"))
                dome.setColorAt(1.0, QColor("#0C4A6E"))
            elif hov:
                dome.setColorAt(0.0, QColor("#60A5FA"))
                dome.setColorAt(0.55, QColor("#2563EB"))
                dome.setColorAt(1.0, QColor("#1E3A8A"))
            else:
                dome.setColorAt(0.0, QColor("#94A3B8"))
                dome.setColorAt(0.52, QColor("#0369A1"))
                dome.setColorAt(1.0, QColor("#082F49"))
            p.setBrush(dome)
            p.drawRoundedRect(dome_r, in_rad, in_rad)

            # 4. Top glass crescent reflection
            clip = QPainterPath()
            clip.addRoundedRect(dome_r.adjusted(0.4, 0.4, -0.4, -0.4), in_rad, in_rad)
            p.save()
            p.setClipPath(clip)
            gl = QLinearGradient(0.0, dome_r.top(), 0.0, dome_r.center().y() + 4.0)
            gl.setColorAt(0.0, QColor(255, 255, 255, 200))
            gl.setColorAt(0.65, QColor(255, 255, 255, 55))
            gl.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.setBrush(gl)
            p.drawEllipse(QRectF(dome_r.left() + 3.0, dome_r.top() - dome_r.height() * 0.25, dome_r.width() - 6.0, dome_r.height() * 0.75))
            p.setBrush(QColor(255, 255, 255, 175))
            p.drawEllipse(QPointF(dome_r.left() + 11.0, dome_r.top() + 5.0), 2.1, 1.3)
            p.drawEllipse(QPointF(dome_r.left() + 15.5, dome_r.top() + 3.8), 1.3, 0.9)
            p.restore()

            # 5. Top icon & bottom label
            ico = obj.icon()
            txt = (obj.text() or "").strip()
            p.setPen(QColor("#FFFFFF"))
            p.setFont(obj.font())
            if not ico.isNull():
                p.drawPixmap(int(dome_r.center().x() - 11.0), int(dome_r.top() + 5.0), ico.pixmap(22, 22))
            if txt:
                tr = QRectF(dome_r.left() + 2.0, dome_r.top() + 27.0, dome_r.width() - 4.0, dome_r.height() - 28.0)
                p.drawText(tr, Qt.AlignmentFlag.AlignCenter, txt)

            p.end()
            return True
        return False

_orig_apply_gc2 = apply_glossy_chrome_buttons
def apply_glossy_chrome_buttons(win):
    _orig_apply_gc2(win)
    hdr = getattr(win, "_v4_header", None)
    if hdr is None:
        return
    if not hasattr(win, "_hdr_glossy_flt"):
        win._hdr_glossy_flt = _HeaderTileGlossy3DFilter(win)
    hflt = win._hdr_glossy_flt
    for b in hdr.findChildren((QPushButton, QToolButton)):
        if not getattr(b, "_hdr_glossy_ok", False):
            b._hdr_glossy_ok = True
            b.installEventFilter(hflt)
        b.update()
