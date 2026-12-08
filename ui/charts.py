"""Clean vector charts and anatomical pose illustrations painted natively via QPainter."""

from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QRectF, QPointF
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPainterPath

from .styles import AppStyles


class WeeklyActivityChart(QWidget):
    """Minimal sports-tech vertical bar chart for 7-day / N-day activity."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._series = []
        self._empty_text = "No workouts recorded in this period yet."
        self.setMinimumHeight(200)

    def set_data(self, series, empty_text=None):
        """series: list of dicts with keys `label`, `total_reps`, `date`."""
        self._series = list(series or [])
        if empty_text is not None:
            self._empty_text = empty_text
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()

        if not self._series:
            painter.setPen(QPen(QColor(AppStyles.TEXT_MUTED)))
            painter.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, self._empty_text)
            painter.end()
            return

        pad_left = 36
        pad_right = 14
        pad_top = 24
        pad_bottom = 32
        plot_w = max(40, w - pad_left - pad_right)
        plot_h = max(40, h - pad_top - pad_bottom)

        max_val = max((d.get("total_reps", 0) for d in self._series), default=0)
        axis_max = max(20, int(((max_val + 19) // 20) * 20)) if max_val > 0 else 20

        # Subtle horizontal grid lines
        grid_pen = QPen(QColor("#222832"), 1, Qt.DashLine)
        label_font = QFont("Segoe UI", 8)
        painter.setFont(label_font)
        for frac in (0.0, 0.5, 1.0):
            y = pad_top + plot_h * (1.0 - frac)
            painter.setPen(grid_pen)
            painter.drawLine(QPointF(pad_left, y), QPointF(w - pad_right, y))
            val = int(round(axis_max * frac))
            painter.setPen(QPen(QColor(AppStyles.TEXT_MUTED)))
            painter.drawText(QRectF(0, y - 8, pad_left - 6, 16), Qt.AlignRight | Qt.AlignVCenter, str(val))

        n = len(self._series)
        slot_w = plot_w / max(n, 1)
        bar_w = min(38.0, max(10.0, slot_w * 0.52))
        accent = QColor(AppStyles.accent_color())
        muted_bar = QColor("#252D38")

        for idx, item in enumerate(self._series):
            reps = int(item.get("total_reps", 0) or 0)
            cx = pad_left + slot_w * (idx + 0.5)
            x = cx - bar_w * 0.5
            is_last = idx == n - 1

            # Background track
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor("#131820")))
            painter.drawRoundedRect(QRectF(x, pad_top, bar_w, plot_h), 5, 5)

            if reps > 0:
                bar_h = max(6.0, (reps / axis_max) * plot_h)
                y = pad_top + plot_h - bar_h
                bar_color = accent if is_last else QColor(accent.red(), accent.green(), accent.blue(), 190)
                painter.setBrush(QBrush(bar_color))
                painter.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 5, 5)

                # Value label above bar
                if n <= 15 or reps == max_val:
                    painter.setPen(QPen(QColor(AppStyles.TEXT_PRIMARY if is_last else AppStyles.TEXT_SECONDARY)))
                    painter.drawText(QRectF(cx - 24, max(2.0, y - 18), 48, 16), Qt.AlignCenter, str(reps))
            else:
                painter.setBrush(QBrush(muted_bar))
                painter.drawRoundedRect(QRectF(x, pad_top + plot_h - 3, bar_w, 3), 1.5, 1.5)

            # Day label
            show_label = (n <= 10) or (idx % max(1, n // 7) == 0) or is_last
            if show_label:
                lbl = item.get("label", "")
                painter.setPen(QPen(QColor(AppStyles.TEXT_PRIMARY if is_last else AppStyles.TEXT_MUTED)))
                painter.drawText(QRectF(cx - 26, pad_top + plot_h + 6, 52, 20), Qt.AlignCenter, lbl)

        painter.end()


class ProgressRingWidget(QWidget):
    """Minimal circular progress ring for goal completion."""

    def __init__(self, size=92, parent=None):
        super().__init__(parent)
        self._percent = 0
        self._center_text = "0%"
        self.setFixedSize(size, size)

    def set_progress(self, percent, center_text=None):
        self._percent = max(0, min(100, int(percent)))
        self._center_text = center_text if center_text is not None else f"{self._percent}%"
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        margin = 8.0
        rect = QRectF(margin, margin, self.width() - margin * 2, self.height() - margin * 2)

        painter.setPen(QPen(QColor("#222933"), 8.0, Qt.SolidLine, Qt.RoundCap))
        painter.drawArc(rect, 0, 360 * 16)

        if self._percent > 0:
            painter.setPen(QPen(QColor(AppStyles.accent_color()), 8.0, Qt.SolidLine, Qt.RoundCap))
            span = int(-360 * 16 * (self._percent / 100.0))
            painter.drawArc(rect, 90 * 16, span)

        painter.setPen(QPen(QColor(AppStyles.TEXT_PRIMARY)))
        font = QFont("Segoe UI", 12, QFont.Bold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, self._center_text)
        painter.end()


class ExercisePoseIllustration(QWidget):
    """Renders crisp side-by-side Start -> Peak anatomical skeleton diagrams for Exercise Library."""

    CONNECTIONS = [
        (5, 6), (5, 11), (6, 12), (11, 12),
        (5, 7), (7, 9), (6, 8), (8, 10),
        (11, 13), (13, 15), (12, 14), (14, 16),
    ]

    def __init__(self, compact=False, parent=None):
        super().__init__(parent)
        self._poses = {}
        self._angle_point = []
        self._compact = compact
        self.setMinimumHeight(110 if compact else 185)

    def set_exercise_visual(self, poses, angle_point=None):
        self._poses = poses or {}
        self._angle_point = list(angle_point or [])
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = float(self.width())
        h = float(self.height())

        start_pts = self._poses.get("start")
        peak_pts = self._poses.get("peak")
        if not start_pts or not peak_pts:
            painter.end()
            return

        half_w = (w - 18.0) * 0.5
        boxes = [
            (QRectF(4.0, 4.0, half_w, h - 8.0), start_pts, "START", False),
            (QRectF(half_w + 14.0, 4.0, half_w, h - 8.0), peak_pts, "TARGET", True),
        ]

        accent = QColor(AppStyles.accent_color())
        for rect, pts, tag, is_peak in boxes:
            painter.setPen(QPen(QColor("#262D38"), 1))
            painter.setBrush(QBrush(QColor("#10141A")))
            painter.drawRoundedRect(rect, 8, 8)

            inner = rect.adjusted(10, 18 if not self._compact else 14, -10, -8)
            self._draw_figure(painter, inner, pts, accent if is_peak else QColor("#8D99A8"), is_peak)

            if not self._compact:
                painter.setPen(QPen(accent if is_peak else QColor(AppStyles.TEXT_MUTED)))
                painter.setFont(QFont("Segoe UI", 7, QFont.Bold))
                painter.drawText(QRectF(rect.x() + 8, rect.y() + 4, rect.width() - 16, 14), Qt.AlignLeft, tag)

        # Center directional arrow
        painter.setPen(QPen(accent, 1.8))
        mid_x = w * 0.5
        mid_y = h * 0.5
        painter.drawLine(QPointF(mid_x - 4, mid_y), QPointF(mid_x + 4, mid_y))
        painter.drawLine(QPointF(mid_x + 1, mid_y - 3), QPointF(mid_x + 4, mid_y))
        painter.drawLine(QPointF(mid_x + 1, mid_y + 3), QPointF(mid_x + 4, mid_y))
        painter.end()

    def _draw_figure(self, painter, rect, pts, bone_color, highlight_angle):
        def to_pt(idx):
            px, py = pts[idx]
            return QPointF(rect.x() + px * rect.width(), rect.y() + py * rect.height())

        # Head circle
        nose = to_pt(0)
        head_r = max(4.0, min(rect.width(), rect.height()) * 0.068)
        painter.setPen(QPen(bone_color, 1.8))
        painter.setBrush(QBrush(QColor("#161B22")))
        painter.drawEllipse(nose, head_r, head_r)

        # Skeleton limbs
        painter.setPen(QPen(bone_color, 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        for i, j in self.CONNECTIONS:
            painter.drawLine(to_pt(i), to_pt(j))

        # Highlight measured joint angle segments on target posture
        if highlight_angle and len(self._angle_point) == 3:
            a, b, c = self._angle_point
            if max(a, b, c) < len(pts):
                painter.setPen(QPen(QColor("#F59E0B"), 2.8, Qt.SolidLine, Qt.RoundCap))
                painter.drawLine(to_pt(a), to_pt(b))
                painter.drawLine(to_pt(b), to_pt(c))
                painter.setBrush(QBrush(QColor("#F59E0B")))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(to_pt(b), 4.0, 4.0)
                return

        painter.setBrush(QBrush(bone_color))
        painter.setPen(Qt.NoPen)
        for idx in (5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16):
            painter.drawEllipse(to_pt(idx), 2.5, 2.5)

