"""Reusable custom UI controls and FormFit AI brand mark."""

from PyQt5.QtWidgets import QPushButton, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
from PyQt5.QtCore import Qt, pyqtSignal, QRectF
from PyQt5.QtGui import QPainter, QColor, QBrush, QPen, QPainterPath

from .styles import AppStyles


class BrandLogoMark(QWidget):
    """Crisp vector emblem for FormFit AI."""

    def __init__(self, size=38, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = float(self.width())
        h = float(self.height())
        accent = QColor(AppStyles.accent_color())

        # Rounded dark badge
        painter.setPen(QPen(accent, 1.5))
        painter.setBrush(QBrush(QColor("#141A21")))
        painter.drawRoundedRect(QRectF(1.5, 1.5, w - 3.0, h - 3.0), 9.0, 9.0)

        # Geometric athletic F / kinetic chevron mark
        path = QPainterPath()
        path.moveTo(w * 0.28, h * 0.74)
        path.lineTo(w * 0.28, h * 0.26)
        path.lineTo(w * 0.72, h * 0.26)
        path.moveTo(w * 0.28, h * 0.50)
        path.lineTo(w * 0.60, h * 0.50)
        painter.setPen(QPen(accent, max(2.4, w * 0.095), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawPath(path)

        # Motion dot accent
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor("#F5F7FA")))
        dot_r = max(2.2, w * 0.08)
        painter.drawEllipse(QRectF(w * 0.66 - dot_r, h * 0.67 - dot_r, dot_r * 2, dot_r * 2))
        painter.end()


class ToggleSwitch(QPushButton):
    """Custom sliding toggle switch aligned with FormFit AI dark charcoal + lime theme."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(True)
        self.setFixedSize(46, 24)
        self.setCursor(Qt.PointingHandCursor)

        self.off_color = QColor("#242C37")
        self.disabled_color = QColor("#181D24")
        self.thumb_color = QColor("#F5F7FA")
        self.toggled.connect(lambda _: self.update())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        on_color = QColor(AppStyles.accent_color())
        if not self.isEnabled():
            bg_color = self.disabled_color
        else:
            bg_color = on_color if self.isChecked() else self.off_color

        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(bg_color))
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)

        thumb_d = self.height() - 6
        thumb_x = self.width() - thumb_d - 3 if self.isChecked() else 3
        thumb_fill = QColor("#6B7685") if not self.isEnabled() else (
            QColor("#0B0F08") if self.isChecked() else self.thumb_color
        )
        painter.setBrush(QBrush(thumb_fill))
        painter.drawEllipse(thumb_x, 3, thumb_d, thumb_d)
        painter.end()


class SwitchControl(QWidget):
    """Sliding switch control paired with label."""

    switched = pyqtSignal(bool)

    def __init__(self, label_text, parent=None):
        super().__init__(parent)
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(10)

        self.label = QLabel(label_text)
        self.label.setStyleSheet(f"color: {AppStyles.TEXT_PRIMARY}; font-size: 9.5pt; font-weight: 600;")

        self.toggle = ToggleSwitch()
        self.toggle.toggled.connect(self.switched.emit)

        self.layout.addWidget(self.label, 1)
        self.layout.addWidget(self.toggle, 0, Qt.AlignRight)

    def isChecked(self):
        return self.toggle.isChecked()

    def setChecked(self, checked):
        self.toggle.setChecked(checked)

    def setText(self, text):
        self.label.setText(text)


class KpiCard(QFrame):
    """Compact sports-tech KPI metric card."""

    def __init__(self, title, value="0", subtitle="", accent_value=False, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        self._accent_value = accent_value

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(6)

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(
            f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9pt; font-weight: 700;"
        )

        self.value_label = QLabel(value)
        self._apply_value_style()

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 8.5pt;")
        self.subtitle_label.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.subtitle_label)

    def _apply_value_style(self):
        color = AppStyles.accent_color() if self._accent_value else AppStyles.TEXT_PRIMARY
        self.value_label.setStyleSheet(f"color: {color}; font-size: 22pt; font-weight: 900;")

    def set_data(self, title=None, value=None, subtitle=None):
        if title is not None:
            self.title_label.setText(title)
        if value is not None:
            self.value_label.setText(str(value))
        if subtitle is not None:
            self.subtitle_label.setText(subtitle)
        self._apply_value_style()
