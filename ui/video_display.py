"""Video display widget with crisp camera/video rendering and error/empty state handling."""

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy, QPushButton, QHBoxLayout
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QImage, QPixmap

from .styles import AppStyles


class VideoDisplay(QWidget):
    """Video display component supporting camera feeds, video files, and empty/error states."""

    retry_camera_requested = pyqtSignal()
    open_video_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("VideoDisplay")
        self.setStyleSheet("""
            QWidget#VideoDisplay {
                background-color: #090B0E;
                border: 1px solid #262D38;
                border-radius: 10px;
            }
        """)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        self.layout.setAlignment(Qt.AlignCenter)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("border: none; background-color: #090B0E; border-radius: 9px;")
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Placeholder / error / loading overlay container
        self.state_panel = QWidget(self)
        self.state_panel.setStyleSheet("background-color: #0B0E12; border-radius: 9px;")
        state_layout = QVBoxLayout(self.state_panel)
        state_layout.setAlignment(Qt.AlignCenter)
        state_layout.setSpacing(12)
        state_layout.setContentsMargins(28, 28, 28, 28)

        self.state_badge = QLabel("CAMERA READY")
        self.state_badge.setAlignment(Qt.AlignCenter)
        self.state_badge.setObjectName("AccentPill")
        self.state_badge.setMaximumWidth(180)

        self.state_title = QLabel("Initializing Camera Feed...")
        self.state_title.setAlignment(Qt.AlignCenter)
        self.state_title.setWordWrap(True)
        self.state_title.setStyleSheet(f"color: {AppStyles.TEXT_PRIMARY}; font-size: 13pt; font-weight: 800;")

        self.state_detail = QLabel("Position your camera so your full body or working joints are visible.")
        self.state_detail.setAlignment(Qt.AlignCenter)
        self.state_detail.setWordWrap(True)
        self.state_detail.setMaximumWidth(440)
        self.state_detail.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9.5pt;")

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.setAlignment(Qt.AlignCenter)

        self.retry_button = QPushButton("Retry Camera")
        self.retry_button.setObjectName("PrimaryButton")
        self.retry_button.clicked.connect(self.retry_camera_requested.emit)
        self.retry_button.hide()

        self.video_button = QPushButton("Open Video File")
        self.video_button.setObjectName("SecondaryButton")
        self.video_button.clicked.connect(self.open_video_requested.emit)
        self.video_button.hide()

        btn_row.addWidget(self.retry_button)
        btn_row.addWidget(self.video_button)

        state_layout.addWidget(self.state_badge, 0, Qt.AlignCenter)
        state_layout.addWidget(self.state_title)
        state_layout.addWidget(self.state_detail)
        state_layout.addLayout(btn_row)

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumSize(320, 260)

        self.layout.addWidget(self.image_label, 1)
        self.layout.addWidget(self.state_panel, 1)
        self.image_label.hide()

        self.is_portrait = False
        self.aspect_ratio = 16 / 9
        self._last_frame_aspect_ratio = None
        self.set_orientation(self.is_portrait)

    def show_loading_state(self, title="Connecting to Camera...", detail="Starting real-time pose tracking pipeline."):
        self.image_label.hide()
        self.state_panel.show()
        self.state_badge.setText("INITIALIZING")
        self.state_badge.setObjectName("AccentPill")
        self.state_title.setText(title)
        self.state_detail.setText(detail)
        self.retry_button.hide()
        self.video_button.show()

    def show_error_state(self, message, title="Camera Unavailable"):
        self.image_label.hide()
        self.state_panel.show()
        self.state_badge.setText("CAMERA ISSUE")
        self.state_title.setText(title)
        self.state_detail.setText(message)
        self.retry_button.show()
        self.video_button.show()

    def update_image(self, frame):
        """Update image display with RGB numpy frame."""
        try:
            if frame is None or not hasattr(frame, "shape"):
                return
            if self.state_panel.isVisible():
                self.state_panel.hide()
                self.image_label.show()

            h, w, ch = frame.shape
            bytes_per_line = ch * w
            convert_to_qt_format = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)

            frame_aspect_ratio = w / max(h, 1)
            if (
                self._last_frame_aspect_ratio is None
                or abs(frame_aspect_ratio - self._last_frame_aspect_ratio) > 0.01
            ):
                self._last_frame_aspect_ratio = frame_aspect_ratio
                self.update_aspect_ratio(frame_aspect_ratio)
                self.adjust_size()

            label_width = self.width()
            label_height = self.height()
            if label_width > 0 and label_height > 0:
                qt_img = convert_to_qt_format.scaled(
                    label_width,
                    label_height,
                    Qt.KeepAspectRatio,
                    Qt.FastTransformation,
                )
            else:
                qt_img = convert_to_qt_format

            pixmap = QPixmap.fromImage(qt_img)
            self.image_label.setPixmap(pixmap)
            self.image_label.setScaledContents(False)
        except Exception as e:
            print(f"Error updating image: {e}")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.adjust_size()

    def adjust_size(self):
        if self.state_panel.isVisible():
            self.layout.setContentsMargins(0, 0, 0, 0)
            return
        width = self.width()
        height = self.height()
        if width <= 0 or height <= 0 or self.aspect_ratio <= 0:
            return
        target_height = width / self.aspect_ratio
        target_width = height * self.aspect_ratio

        if target_height <= height:
            margin_h = 0
            margin_v = max(0, (height - int(target_height)) // 2)
        else:
            margin_h = max(0, (width - int(target_width)) // 2)
            margin_v = 0
        self.layout.setContentsMargins(margin_h, margin_v, margin_h, margin_v)

    def update_aspect_ratio(self, frame_aspect_ratio):
        self.aspect_ratio = frame_aspect_ratio
        self.is_portrait = frame_aspect_ratio < 1

    def set_orientation(self, portrait_mode=False):
        self.is_portrait = portrait_mode
        if portrait_mode:
            self.aspect_ratio = 9 / 16
            self.image_label.setMinimumSize(180, 260)
        else:
            self.aspect_ratio = 16 / 9
            self.image_label.setMinimumSize(320, 200)
        self.adjust_size()
