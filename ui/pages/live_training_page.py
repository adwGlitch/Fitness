"""Live Training page — real-time camera/pose HUD, session controls, and AI coaching."""

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QFrame,
    QSizePolicy,
    QSplitter,
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer

from core.exercise_catalog import ExerciseCatalog
from core.translations import Translations as T
from ui.custom_widgets import SwitchControl
from ui.styles import AppStyles
from ui.video_display import VideoDisplay


class ClickOnlyComboBox(QComboBox):
    """Combo box selection changes via click/keyboard only (prevents accidental wheel scroll)."""

    def wheelEvent(self, event):
        event.ignore()


class LiveTrainingPage(QWidget):
    """Live training view with camera display, telemetry, AI coach card, and session controls."""

    # Compatibility signals matching ControlPanel contract
    exercise_changed = pyqtSignal(str)
    counter_reset = pyqtSignal()
    camera_changed = pyqtSignal(int)
    rotation_toggled = pyqtSignal(bool)
    skeleton_toggled = pyqtSignal(bool)
    counter_increase = pyqtSignal(int)
    counter_decrease = pyqtSignal(int)
    record_confirmed = pyqtSignal(str)
    model_changed = pyqtSignal(str)
    mirror_toggled = pyqtSignal(bool)
    device_changed = pyqtSignal(str)

    # New session & coaching signals
    session_start_requested = pyqtSignal()
    session_pause_toggled = pyqtSignal()
    session_stop_requested = pyqtSignal()
    open_video_requested = pyqtSignal()
    camera_retry_requested = pyqtSignal()
    voice_toggled = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.exercise_colors = AppStyles.EXERCISE_COLORS
        self.exercise_display_map = {}
        self.exercise_code_map = {}
        self.current_exercise = "squat"
        self._session_state = "ready"  # "ready" | "active" | "paused"
        self._last_phase_stage = None

        self._reload_exercise_maps()
        self._build_ui()

    def _reload_exercise_maps(self):
        lang = T.get_language()
        items = ExerciseCatalog.get_all_exercises(language=lang)
        self.exercise_display_map = {ex["code"]: ex["name"] for ex in items}
        self.exercise_code_map = {v: k for k, v in self.exercise_display_map.items()}
        if self.current_exercise not in self.exercise_display_map and self.exercise_display_map:
            self.current_exercise = next(iter(self.exercise_display_map))

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(12)

        # Main workspace splitter: Video Feed (left) + Telemetry & Coach Rail (right)
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(8)

        # 1. Video Shell
        video_shell = QFrame()
        video_shell.setObjectName("VideoShell")
        video_shell.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        v_lay = QVBoxLayout(video_shell)
        v_lay.setContentsMargins(12, 10, 12, 12)
        v_lay.setSpacing(8)

        v_hdr = QHBoxLayout()
        self.session_pill = QLabel("READY")
        self.session_pill.setObjectName("AccentPill")
        self.video_title_lbl = QLabel(T.get("camera_feed"))
        self.video_title_lbl.setObjectName("SectionTitle")
        self.active_ex_badge = QLabel("")
        self.active_ex_badge.setObjectName("BadgePill")
        self.fps_badge = QLabel("CAM -- • AI --")
        self.fps_badge.setObjectName("BadgePill")
        self.open_video_btn = QPushButton(T.get("video_file"))
        self.open_video_btn.setObjectName("SmallSecondaryButton")
        self.open_video_btn.clicked.connect(self.open_video_requested.emit)

        v_hdr.addWidget(self.session_pill)
        v_hdr.addWidget(self.video_title_lbl)
        v_hdr.addWidget(self.active_ex_badge)
        v_hdr.addStretch(1)
        v_hdr.addWidget(self.fps_badge)
        v_hdr.addWidget(self.open_video_btn)
        v_lay.addLayout(v_hdr)

        self.video_display = VideoDisplay()
        self.video_display.retry_camera_requested.connect(self.camera_retry_requested.emit)
        self.video_display.open_video_requested.connect(self.open_video_requested.emit)
        v_lay.addWidget(self.video_display, 1)

        # 2. Right Telemetry & AI Coach Rail
        rail = QFrame()
        rail.setObjectName("StatusRail")
        rail.setMinimumWidth(295)
        rail.setMaximumWidth(370)
        r_lay = QVBoxLayout(rail)
        r_lay.setContentsMargins(14, 14, 14, 14)
        r_lay.setSpacing(10)

        self.rail_title = QLabel(T.get("live_session"))
        self.rail_title.setObjectName("RailTitle")
        r_lay.addWidget(self.rail_title)

        # Counter + Timer row
        top_metrics = QHBoxLayout()
        top_metrics.setSpacing(8)

        count_tile = QFrame()
        count_tile.setObjectName("RailCountTile")
        ct_lay = QVBoxLayout(count_tile)
        ct_lay.setContentsMargins(10, 10, 10, 10)
        ct_lay.setSpacing(4)
        self.count_label = QLabel(T.get("count_completed"))
        self.count_label.setObjectName("RailLabel")
        self.counter_value = QLabel("0")
        self.counter_value.setObjectName("RailCount")
        self.counter_value.setAlignment(Qt.AlignCenter)
        self.counter_value.setMinimumHeight(74)
        self.incomplete_lbl = QLabel("")
        self.incomplete_lbl.setStyleSheet(f"color: {AppStyles.COLOR_WARNING}; font-size: 8pt; font-weight: 700;")
        self.incomplete_lbl.setAlignment(Qt.AlignCenter)
        self.incomplete_lbl.hide()
        ct_lay.addWidget(self.count_label)
        ct_lay.addWidget(self.counter_value)
        ct_lay.addWidget(self.incomplete_lbl)

        timer_tile = QFrame()
        timer_tile.setObjectName("StatusTile")
        tt_lay = QVBoxLayout(timer_tile)
        tt_lay.setContentsMargins(10, 10, 10, 10)
        tt_lay.setSpacing(4)
        self.timer_caption = QLabel("TIMER")
        self.timer_caption.setObjectName("RailLabel")
        self.timer_value = QLabel("00:00")
        self.timer_value.setAlignment(Qt.AlignCenter)
        self.timer_value.setStyleSheet(f"color: {AppStyles.TEXT_PRIMARY}; font-size: 24pt; font-weight: 900;")
        self.angle_value = QLabel("--°")
        self.angle_value.setAlignment(Qt.AlignCenter)
        self.angle_value.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 11pt; font-weight: 700;")
        tt_lay.addWidget(self.timer_caption)
        tt_lay.addWidget(self.timer_value, 1)
        tt_lay.addWidget(self.angle_value)

        top_metrics.addWidget(count_tile, 3)
        top_metrics.addWidget(timer_tile, 2)
        r_lay.addLayout(top_metrics)

        # Movement Status tile
        phase_tile = QFrame()
        phase_tile.setObjectName("StatusTile")
        pt_lay = QVBoxLayout(phase_tile)
        pt_lay.setContentsMargins(12, 10, 12, 10)
        pt_lay.setSpacing(6)
        self.phase_label = QLabel(T.get("current_phase"))
        self.phase_label.setObjectName("RailLabel")
        self.phase_value = QLabel(T.get("prepare"))
        self.phase_value.setObjectName("RailValue")
        pt_lay.addWidget(self.phase_label)
        pt_lay.addWidget(self.phase_value)
        r_lay.addWidget(phase_tile)

        # Real-Time AI Movement Guidance Card (Observation vs Coaching Cue)
        coach_tile = QFrame()
        coach_tile.setObjectName("StatusTile")
        ch_lay = QVBoxLayout(coach_tile)
        ch_lay.setContentsMargins(12, 10, 12, 10)
        ch_lay.setSpacing(6)

        coach_hdr = QHBoxLayout()
        self.coach_title = QLabel("AI FORM COACH")
        self.coach_title.setObjectName("RailTitle")
        self.coach_badge = QLabel("Ready")
        self.coach_badge.setObjectName("BadgePill")
        coach_hdr.addWidget(self.coach_title)
        coach_hdr.addStretch(1)
        coach_hdr.addWidget(self.coach_badge)
        ch_lay.addLayout(coach_hdr)

        self.obs_heading = QLabel("Measured Observation")
        self.obs_heading.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 8pt; font-weight: 700;")
        self.obs_text = QLabel("Position yourself in camera view to begin tracking.")
        self.obs_text.setWordWrap(True)
        self.obs_text.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9pt;")

        self.cue_heading = QLabel("Coaching Guidance")
        self.cue_heading.setStyleSheet(f"color: {AppStyles.TEXT_MUTED}; font-size: 8pt; font-weight: 700; margin-top: 4px;")
        self.cue_text = QLabel("Press Start Training when ready.")
        self.cue_text.setWordWrap(True)
        self.cue_text.setStyleSheet(f"color: {AppStyles.accent_color()}; font-size: 10pt; font-weight: 700;")

        ch_lay.addWidget(self.obs_heading)
        ch_lay.addWidget(self.obs_text)
        ch_lay.addWidget(self.cue_heading)
        ch_lay.addWidget(self.cue_text)
        r_lay.addWidget(coach_tile, 1)

        # Primary Session Controls: Start / Pause / Stop & Finish
        sess_box = QFrame()
        sess_box.setObjectName("StatusTile")
        sb_lay = QVBoxLayout(sess_box)
        sb_lay.setContentsMargins(12, 10, 12, 10)
        sb_lay.setSpacing(8)

        self.start_btn = QPushButton(T.get("start_training"))
        self.start_btn.setObjectName("PrimaryButton")
        self.start_btn.setMinimumHeight(38)
        self.start_btn.clicked.connect(self.session_start_requested.emit)

        mid_btns = QHBoxLayout()
        mid_btns.setSpacing(8)
        self.pause_btn = QPushButton(T.get("pause_training"))
        self.pause_btn.setObjectName("WarningButton")
        self.pause_btn.setEnabled(False)
        self.pause_btn.clicked.connect(self.session_pause_toggled.emit)

        self.stop_btn = QPushButton(T.get("stop_training").replace("&", "&&"))
        self.stop_btn.setObjectName("DangerButton")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.session_stop_requested.emit)

        mid_btns.addWidget(self.pause_btn)
        mid_btns.addWidget(self.stop_btn)
        sb_lay.addWidget(self.start_btn)
        sb_lay.addLayout(mid_btns)

        # Quick manual rep adjust & quick save row (preserving legacy Good-GYM buttons)
        adj_row = QHBoxLayout()
        adj_row.setSpacing(6)
        self.decrease_button = QPushButton("-")
        self.decrease_button.setStyleSheet(AppStyles.get_decrease_button_style())
        self.decrease_button.setFixedWidth(36)
        self.decrease_button.clicked.connect(self._on_decrease_counter)

        self.increase_button = QPushButton("+")
        self.increase_button.setStyleSheet(AppStyles.get_increase_button_style())
        self.increase_button.setFixedWidth(36)
        self.increase_button.clicked.connect(self._on_increase_counter)

        self.reset_button = QPushButton(T.get("reset"))
        self.reset_button.setStyleSheet(AppStyles.get_reset_button_style())
        self.reset_button.clicked.connect(self.counter_reset.emit)

        self.confirm_button = QPushButton(T.get("confirm"))
        self.confirm_button.setStyleSheet(AppStyles.get_confirm_button_style())
        self.confirm_button.clicked.connect(self._on_confirm_record)

        adj_row.addWidget(self.decrease_button)
        adj_row.addWidget(self.increase_button)
        adj_row.addWidget(self.reset_button, 1)
        adj_row.addWidget(self.confirm_button, 1)
        sb_lay.addLayout(adj_row)

        r_lay.addWidget(sess_box)

        splitter.addWidget(video_shell)
        splitter.addWidget(rail)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 0)
        splitter.setSizes([860, 330])
        root.addWidget(splitter, 1)

        # 3. Bottom Control Dock (Exercise, Model, Camera, Toggles)
        dock = QFrame()
        dock.setObjectName("ControlDock")
        d_lay = QHBoxLayout(dock)
        d_lay.setContentsMargins(14, 10, 14, 10)
        d_lay.setSpacing(14)

        self.exercise_combo = ClickOnlyComboBox()
        self._populate_exercise_combo()
        self.exercise_combo.currentTextChanged.connect(self._on_exercise_changed)
        ex_f, self.exercise_label = self._dock_field(T.get("exercise_type"), self.exercise_combo, 180)
        d_lay.addWidget(ex_f, 2)

        self.model_combo = ClickOnlyComboBox()
        self.model_display_map = {
            "lightweight": T.get("lightweight"),
            "balanced": T.get("balanced"),
            "performance": T.get("performance"),
        }
        for code, lbl in self.model_display_map.items():
            self.model_combo.addItem(lbl, code)
        self.model_combo.setCurrentIndex(1)
        self.model_combo.currentIndexChanged.connect(self._on_model_changed)
        mod_f, self.model_label = self._dock_field(T.get("model_type"), self.model_combo, 200)
        d_lay.addWidget(mod_f, 2)

        self.camera_combo = ClickOnlyComboBox()
        self.camera_combo.addItems(["0", "1", "2"])
        self.camera_combo.currentIndexChanged.connect(lambda idx: self.camera_changed.emit(idx))
        cam_f, self.camera_label = self._dock_field(T.get("camera"), self.camera_combo, 75, 100)
        d_lay.addWidget(cam_f, 0)

        toggles_grid = QGridLayout()
        toggles_grid.setHorizontalSpacing(14)
        toggles_grid.setVerticalSpacing(6)
        self.skeleton_switch = SwitchControl(T.get("skeleton_display"))
        self.skeleton_switch.setChecked(True)
        self.skeleton_switch.switched.connect(self.skeleton_toggled.emit)

        self.mirror_switch = SwitchControl(T.get("mirror_mode"))
        self.mirror_switch.setChecked(True)
        self.mirror_switch.switched.connect(self.mirror_toggled.emit)

        self.rotation_switch = SwitchControl(T.get("rotation_mode"))
        self.rotation_switch.setChecked(False)
        self.rotation_switch.switched.connect(self.rotation_toggled.emit)

        self.voice_switch = SwitchControl("Voice Coach")
        self.voice_switch.setChecked(True)
        self.voice_switch.switched.connect(self.voice_toggled.emit)

        self.gpu_switch = SwitchControl(T.get("gpu_acceleration"))
        self.gpu_switch.setChecked(False)
        self.gpu_switch.setEnabled(False)
        self.gpu_switch.switched.connect(lambda checked: self.device_changed.emit("cuda" if checked else "cpu"))

        toggles_grid.addWidget(self.skeleton_switch, 0, 0)
        toggles_grid.addWidget(self.mirror_switch, 1, 0)
        toggles_grid.addWidget(self.rotation_switch, 0, 1)
        toggles_grid.addWidget(self.voice_switch, 1, 1)
        toggles_grid.addWidget(self.gpu_switch, 0, 2)
        d_lay.addLayout(toggles_grid, 3)

        root.addWidget(dock, 0)
        self._sync_active_exercise_badge()

    def _dock_field(self, label_text, widget, min_w=120, max_w=None):
        frame = QFrame()
        frame.setMinimumWidth(min_w)
        if max_w:
            frame.setMaximumWidth(max_w)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        lbl = QLabel(label_text)
        lbl.setObjectName("DockLabel")
        widget.setMinimumHeight(34)
        lay.addWidget(lbl)
        lay.addWidget(widget)
        return frame, lbl

    def _populate_exercise_combo(self):
        self.exercise_combo.blockSignals(True)
        self.exercise_combo.clear()
        for code, display in self.exercise_display_map.items():
            self.exercise_combo.addItem(display, code)
        idx = self.exercise_combo.findData(self.current_exercise)
        if idx >= 0:
            self.exercise_combo.setCurrentIndex(idx)
        self.exercise_combo.blockSignals(False)

    def _sync_active_exercise_badge(self):
        name = self.exercise_display_map.get(self.current_exercise, self.current_exercise)
        self.active_ex_badge.setText(name)

    def select_exercise(self, exercise_code):
        if exercise_code in self.exercise_display_map:
            self.current_exercise = exercise_code
            idx = self.exercise_combo.findData(exercise_code)
            if idx >= 0:
                self.exercise_combo.setCurrentIndex(idx)
            self._sync_active_exercise_badge()

    def set_session_state(self, state):
        """state: 'ready' | 'active' | 'paused'."""
        self._session_state = state
        zh = T.get_language() == "zh"
        if state == "active":
            self.session_pill.setText("LIVE" if not zh else "训练中")
            self.start_btn.setEnabled(False)
            self.pause_btn.setEnabled(True)
            self.pause_btn.setText(T.get("pause_training"))
            self.stop_btn.setEnabled(True)
            self.exercise_combo.setEnabled(False)
        elif state == "paused":
            self.session_pill.setText("PAUSED" if not zh else "已暂停")
            self.start_btn.setEnabled(False)
            self.pause_btn.setEnabled(True)
            self.pause_btn.setText(T.get("resume_training"))
            self.stop_btn.setEnabled(True)
            self.exercise_combo.setEnabled(False)
        else:
            self.session_pill.setText("READY" if not zh else "就绪")
            self.start_btn.setEnabled(True)
            self.pause_btn.setEnabled(False)
            self.pause_btn.setText(T.get("pause_training"))
            self.stop_btn.setEnabled(False)
            self.exercise_combo.setEnabled(True)

    def update_timer(self, seconds):
        mins, secs = divmod(max(0, int(seconds)), 60)
        self.timer_value.setText(f"{mins:02d}:{secs:02d}")

    def update_counter(self, value, incomplete=0):
        self.counter_value.setText(str(value))
        if incomplete and int(incomplete) > 0:
            zh = T.get_language() == "zh"
            self.incomplete_lbl.setText(
                f"未达标幅度: {incomplete}" if zh else f"Incomplete attempts: {incomplete}"
            )
            self.incomplete_lbl.show()
        else:
            self.incomplete_lbl.hide()

    def update_angle(self, angle_value, exercise_type=None):
        if angle_value is None:
            self.angle_value.setText("--°")
        else:
            self.angle_value.setText(f"{int(round(float(angle_value)))}°")

    def update_phase(self, stage):
        if stage == "up":
            text = T.get("up")
        elif stage == "down":
            text = T.get("down")
        else:
            text = T.get("prepare")
        self.phase_value.setText(text)

    def update_coaching(self, feedback):
        if not feedback:
            return
        self.coach_badge.setText(feedback.get("status_label", "Ready"))
        self.obs_text.setText(feedback.get("observation", ""))
        self.cue_text.setText(feedback.get("suggestion", ""))
        q = feedback.get("quality", "neutral")
        if q == "good":
            color = AppStyles.accent_color()
        elif q == "caution":
            color = AppStyles.COLOR_WARNING
        else:
            color = AppStyles.TEXT_PRIMARY
        self.cue_text.setStyleSheet(f"color: {color}; font-size: 10pt; font-weight: 700;")

    def update_fps(self, fps):
        self._cam_fps = float(fps or 0)
        self._render_fps_badge()

    def update_inference(self, elapsed_ms):
        try:
            ms = max(float(elapsed_ms), 0.001)
            self._ai_fps = 1000.0 / ms
        except (TypeError, ValueError):
            self._ai_fps = None
        self._render_fps_badge()

    def _render_fps_badge(self):
        cam = f"{getattr(self, '_cam_fps', 0.0):.1f}"
        ai = f"{self._ai_fps:.1f}" if getattr(self, "_ai_fps", None) is not None else "--"
        self.fps_badge.setText(f"CAM {cam} • AI {ai}")

    def set_gpu_available(self, available):
        self.gpu_switch.setEnabled(bool(available))
        if not available:
            self.gpu_switch.setChecked(False)

    def reset_counter_style(self):
        self.counter_value.setStyleSheet("")

    def reload_exercises(self):
        self._reload_exercise_maps()
        self._populate_exercise_combo()
        self._sync_active_exercise_badge()

    def update_language(self):
        zh = T.get_language() == "zh"
        self._reload_exercise_maps()
        self._populate_exercise_combo()
        self._sync_active_exercise_badge()

        self.video_title_lbl.setText(T.get("camera_feed"))
        self.open_video_btn.setText(T.get("video_file"))
        self.rail_title.setText(T.get("live_session"))
        self.count_label.setText(T.get("count_completed"))
        self.timer_caption.setText("计时" if zh else "TIMER")
        self.phase_label.setText(T.get("current_phase"))
        self.coach_title.setText("AI 姿态教练" if zh else "AI FORM COACH")
        self.obs_heading.setText("视觉测量观察" if zh else "Measured Observation")
        self.cue_heading.setText("动作指导建议" if zh else "Coaching Guidance")
        self.start_btn.setText(T.get("start_training"))
        self.stop_btn.setText(T.get("stop_training").replace("&", "&&"))
        self.reset_button.setText(T.get("reset"))
        self.confirm_button.setText(T.get("confirm"))
        self.exercise_label.setText(T.get("exercise_type"))
        self.model_label.setText(T.get("model_type"))
        self.camera_label.setText(T.get("camera"))
        self.skeleton_switch.setText(T.get("skeleton_display"))
        self.mirror_switch.setText(T.get("mirror_mode"))
        self.rotation_switch.setText(T.get("rotation_mode"))
        self.voice_switch.setText("语音提示" if zh else "Voice Coach")
        self.gpu_switch.setText(T.get("gpu_acceleration"))

        self.model_display_map = {
            "lightweight": T.get("lightweight"),
            "balanced": T.get("balanced"),
            "performance": T.get("performance"),
        }
        cur_mod = self.model_combo.currentData()
        self.model_combo.blockSignals(True)
        self.model_combo.clear()
        for code, lbl in self.model_display_map.items():
            self.model_combo.addItem(lbl, code)
        idx = self.model_combo.findData(cur_mod)
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)
        self.model_combo.blockSignals(False)

        self.set_session_state(self._session_state)

    def _on_exercise_changed(self, text):
        if not text or text not in self.exercise_code_map:
            return
        code = self.exercise_code_map[text]
        self.current_exercise = code
        self._sync_active_exercise_badge()
        self.exercise_changed.emit(code)

    def _on_model_changed(self, idx):
        mode = self.model_combo.currentData()
        if mode:
            self.model_changed.emit(mode)

    def _on_increase_counter(self):
        try:
            new_c = int(self.counter_value.text()) + 1
        except ValueError:
            new_c = 1
        self.counter_value.setText(str(new_c))
        self.counter_increase.emit(new_c)

    def _on_decrease_counter(self):
        try:
            new_c = max(0, int(self.counter_value.text()) - 1)
        except ValueError:
            new_c = 0
        self.counter_value.setText(str(new_c))
        self.counter_decrease.emit(new_c)

    def _on_confirm_record(self):
        try:
            cnt = int(self.counter_value.text())
        except ValueError:
            cnt = 0
        if cnt > 0:
            self.record_confirmed.emit(self.current_exercise)
            self.confirm_button.setStyleSheet(AppStyles.get_success_button_style())
            QTimer.singleShot(1200, lambda: self.confirm_button.setStyleSheet(AppStyles.get_confirm_button_style()))

