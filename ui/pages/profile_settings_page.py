"""Profile & Settings page — personalization, fitness goals, units, theme, camera & coaching."""

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
    QScrollArea,
    QLineEdit,
    QComboBox,
    QSpinBox,
    QDoubleSpinBox,
    QCheckBox,
)
from PyQt5.QtCore import Qt, pyqtSignal

from core.exercise_catalog import ExerciseCatalog
from core.translations import Translations as T
from ui.custom_widgets import SwitchControl
from ui.styles import AppStyles


class ProfileSettingsPage(QWidget):
    """User profile, goals, measurement units, theme, camera, and coaching preferences."""

    profile_saved = pyqtSignal(dict)
    goals_saved = pyqtSignal(dict, int)
    language_changed = pyqtSignal(str)
    theme_changed = pyqtSignal(str)
    camera_settings_changed = pyqtSignal(dict)
    voice_test_requested = pyqtSignal()

    def __init__(self, profile_manager, workout_tracker, gpu_available=False, parent=None):
        super().__init__(parent)
        self.profile_manager = profile_manager
        self.workout_tracker = workout_tracker
        self.gpu_available = gpu_available
        self._pref_checks = {}
        self._goal_spins = {}
        self._build_ui()
        self.load_from_state()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(18)

        # Header
        hdr = QHBoxLayout()
        hdr_text = QVBoxLayout()
        hdr_text.setSpacing(2)
        self.eyebrow_lbl = QLabel("PERSONALIZATION & PREFERENCES")
        self.eyebrow_lbl.setObjectName("EyebrowLabel")
        self.title_lbl = QLabel("Profile & Settings")
        self.title_lbl.setObjectName("PageTitle")
        hdr_text.addWidget(self.eyebrow_lbl)
        hdr_text.addWidget(self.title_lbl)

        self.save_btn = QPushButton("Save Preferences")
        self.save_btn.setObjectName("PrimaryButton")
        self.save_btn.setMinimumHeight(38)
        self.save_btn.clicked.connect(self._on_save_all)

        self.saved_hint = QLabel("")
        self.saved_hint.setStyleSheet(f"color: {AppStyles.accent_color()}; font-weight: 700;")

        hdr.addLayout(hdr_text)
        hdr.addStretch(1)
        hdr.addWidget(self.saved_hint)
        hdr.addWidget(self.save_btn)
        layout.addLayout(hdr)

        # Two-column grid
        cols = QHBoxLayout()
        cols.setSpacing(16)
        left_col = QVBoxLayout()
        left_col.setSpacing(16)
        right_col = QVBoxLayout()
        right_col.setSpacing(16)

        # 1. User Profile Card
        prof_card = QFrame()
        prof_card.setObjectName("Card")
        p_lay = QVBoxLayout(prof_card)
        p_lay.setContentsMargins(18, 16, 18, 16)
        p_lay.setSpacing(10)
        self.prof_title = QLabel("User Profile")
        self.prof_title.setObjectName("SectionTitle")
        p_lay.addWidget(self.prof_title)

        p_grid = QGridLayout()
        p_grid.setSpacing(10)
        self.name_lbl = QLabel("Display Name")
        self.name_input = QLineEdit()

        self.goal_lbl = QLabel("Primary Fitness Goal")
        self.goal_combo = QComboBox()
        self.goal_combo.addItems([
            "General Fitness",
            "Build Strength",
            "Improve Endurance",
            "Mobility & Form",
        ])

        self.units_lbl = QLabel("Measurement Units")
        self.units_combo = QComboBox()
        self.units_combo.addItem("Metric (kg, deg)", "metric")
        self.units_combo.addItem("Imperial (lbs, deg)", "imperial")
        self.units_combo.currentIndexChanged.connect(self._on_unit_switched)

        self.weight_lbl = QLabel("Body Weight (for calorie est.)")
        self.weight_spin = QDoubleSpinBox()
        self.weight_spin.setRange(30.0, 500.0)
        self.weight_spin.setDecimals(1)
        self.weight_spin.setValue(70.0)

        self.freq_lbl = QLabel("Weekly Training Frequency (days)")
        self.freq_spin = QSpinBox()
        self.freq_spin.setRange(1, 7)
        self.freq_spin.setValue(5)

        p_grid.addWidget(self.name_lbl, 0, 0)
        p_grid.addWidget(self.name_input, 0, 1)
        p_grid.addWidget(self.goal_lbl, 1, 0)
        p_grid.addWidget(self.goal_combo, 1, 1)
        p_grid.addWidget(self.units_lbl, 2, 0)
        p_grid.addWidget(self.units_combo, 2, 1)
        p_grid.addWidget(self.weight_lbl, 3, 0)
        p_grid.addWidget(self.weight_spin, 3, 1)
        p_grid.addWidget(self.freq_lbl, 4, 0)
        p_grid.addWidget(self.freq_spin, 4, 1)
        p_lay.addLayout(p_grid)

        self.pref_lbl = QLabel("Preferred Exercises (shown first on Dashboard)")
        self.pref_lbl.setStyleSheet(f"color: {AppStyles.TEXT_SECONDARY}; font-size: 9pt; font-weight: 700; margin-top: 6px;")
        p_lay.addWidget(self.pref_lbl)
        self.pref_grid = QGridLayout()
        self.pref_grid.setSpacing(8)
        p_lay.addLayout(self.pref_grid)
        left_col.addWidget(prof_card)

        # 2. Appearance & App Preferences Card
        app_card = QFrame()
        app_card.setObjectName("Card")
        a_lay = QVBoxLayout(app_card)
        a_lay.setContentsMargins(18, 16, 18, 16)
        a_lay.setSpacing(10)
        self.app_title = QLabel("Theme & Application Preferences")
        self.app_title.setObjectName("SectionTitle")
        a_lay.addWidget(self.app_title)

        a_grid = QGridLayout()
        a_grid.setSpacing(10)
        self.theme_lbl = QLabel("Theme Accent")
        self.theme_combo = QComboBox()
        self.theme_combo.addItem("Charcoal & Electric Lime (Default)", "lime")
        self.theme_combo.addItem("Charcoal & Emerald Green", "emerald")
        self.theme_combo.addItem("Charcoal & Ice Cyan", "cyan")

        self.lang_lbl = QLabel("Interface Language")
        self.lang_combo = QComboBox()
        self.lang_combo.addItem("English", "en")
        self.lang_combo.addItem("中文 (Chinese)", "zh")

        a_grid.addWidget(self.theme_lbl, 0, 0)
        a_grid.addWidget(self.theme_combo, 0, 1)
        a_grid.addWidget(self.lang_lbl, 1, 0)
        a_grid.addWidget(self.lang_combo, 1, 1)
        a_lay.addLayout(a_grid)

        self.sound_switch = SwitchControl("Repetition & Milestone Sound Effects")
        self.voice_switch = SwitchControl("AI Voice Guidance Cues")
        voice_row = QHBoxLayout()
        voice_row.addWidget(self.voice_switch, 1)
        self.test_voice_btn = QPushButton("Test Voice")
        self.test_voice_btn.setObjectName("SecondaryButton")
        self.test_voice_btn.clicked.connect(self.voice_test_requested.emit)
        voice_row.addWidget(self.test_voice_btn)

        a_lay.addWidget(self.sound_switch)
        a_lay.addLayout(voice_row)
        left_col.addWidget(app_card)

        # 3. Camera & AI Pose Engine Settings Card
        cam_card = QFrame()
        cam_card.setObjectName("Card")
        c_lay = QVBoxLayout(cam_card)
        c_lay.setContentsMargins(18, 16, 18, 16)
        c_lay.setSpacing(10)
        self.cam_title = QLabel("Camera & Pose Engine Settings")
        self.cam_title.setObjectName("SectionTitle")
        c_lay.addWidget(self.cam_title)

        c_grid = QGridLayout()
        c_grid.setSpacing(10)
        self.cam_id_lbl = QLabel("Default Camera Device")
        self.cam_combo = QComboBox()
        self.cam_combo.addItem("Camera 0 (Primary)", 0)
        self.cam_combo.addItem("Camera 1 (Secondary)", 1)
        self.cam_combo.addItem("Camera 2 (External)", 2)

        self.model_lbl = QLabel("RTMPose Model Mode")
        self.model_combo = QComboBox()
        self.model_combo.addItem("Lightweight (Fastest CPU)", "lightweight")
        self.model_combo.addItem("Balanced (Recommended)", "balanced")
        self.model_combo.addItem("Performance (Highest Detail)", "performance")

        c_grid.addWidget(self.cam_id_lbl, 0, 0)
        c_grid.addWidget(self.cam_combo, 0, 1)
        c_grid.addWidget(self.model_lbl, 1, 0)
        c_grid.addWidget(self.model_combo, 1, 1)
        c_lay.addLayout(c_grid)

        self.mirror_switch = SwitchControl("Mirror Camera Preview")
        self.skeleton_switch = SwitchControl("Show Pose Skeleton Overlay")
        self.rotate_switch = SwitchControl("Portrait 90° Camera Rotation")
        self.gpu_switch = SwitchControl("CUDA GPU Acceleration (if available)")
        self.gpu_switch.setEnabled(self.gpu_available)

        c_lay.addWidget(self.mirror_switch)
        c_lay.addWidget(self.skeleton_switch)
        c_lay.addWidget(self.rotate_switch)
        c_lay.addWidget(self.gpu_switch)
        right_col.addWidget(cam_card)

        # 4. Daily Repetition Targets Card
        goals_card = QFrame()
        goals_card.setObjectName("Card")
        g_lay = QVBoxLayout(goals_card)
        g_lay.setContentsMargins(18, 16, 18, 16)
        g_lay.setSpacing(10)
        self.goals_title = QLabel("Daily Repetition Targets")
        self.goals_title.setObjectName("SectionTitle")
        g_lay.addWidget(self.goals_title)

        self.goals_grid = QGridLayout()
        self.goals_grid.setSpacing(8)
        g_lay.addLayout(self.goals_grid)
        right_col.addWidget(goals_card)

        left_col.addStretch(1)
        right_col.addStretch(1)
        cols.addLayout(left_col, 1)
        cols.addLayout(right_col, 1)
        layout.addLayout(cols)

        scroll.setWidget(container)
        root.addWidget(scroll)

    def set_gpu_available(self, available):
        self.gpu_available = bool(available)
        self.gpu_switch.setEnabled(self.gpu_available)
        if not self.gpu_available:
            self.gpu_switch.setChecked(False)

    def _rebuild_exercise_controls(self):
        for lay in (self.pref_grid, self.goals_grid):
            while lay.count():
                item = lay.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
        self._pref_checks.clear()
        self._goal_spins.clear()

        lang = T.get_language()
        exercises = ExerciseCatalog.get_all_exercises(language=lang)
        preferred = set(self.profile_manager.get("preferred_exercises", []))
        daily_goals = self.workout_tracker.get_goals().get("daily", {})

        for idx, ex in enumerate(exercises):
            code = ex["code"]
            chk = QCheckBox(ex["name"])
            chk.setChecked(code in preferred)
            self._pref_checks[code] = chk
            self.pref_grid.addWidget(chk, idx // 2, idx % 2)

            lbl = QLabel(ex["name"])
            spin = QSpinBox()
            spin.setRange(0, 500)
            spin.setSingleStep(5)
            spin.setValue(int(daily_goals.get(code, 0) or 0))
            spin.setFixedWidth(96)
            self._goal_spins[code] = spin

            row_w = QWidget()
            r_lay = QHBoxLayout(row_w)
            r_lay.setContentsMargins(0, 0, 8, 0)
            r_lay.addWidget(lbl, 1)
            r_lay.addWidget(spin)
            self.goals_grid.addWidget(row_w, idx // 2, idx % 2)

    def load_from_state(self):
        self._rebuild_exercise_controls()
        p = self.profile_manager.profile
        self.name_input.setText(p.get("display_name", "Athlete"))

        goal_idx = self.goal_combo.findText(p.get("fitness_goal", "General Fitness"))
        if goal_idx >= 0:
            self.goal_combo.setCurrentIndex(goal_idx)

        units = p.get("units", "metric")
        u_idx = self.units_combo.findData(units)
        if u_idx >= 0:
            self.units_combo.blockSignals(True)
            self.units_combo.setCurrentIndex(u_idx)
            self.units_combo.blockSignals(False)

        w_val, w_unit = self.profile_manager.get_weight_display()
        self.weight_spin.setSuffix(f" {w_unit}")
        self.weight_spin.setValue(w_val)

        weekly_days = self.workout_tracker.get_goals().get("weekly", {}).get("total_workouts", 5)
        self.freq_spin.setValue(int(p.get("training_frequency_days", weekly_days) or 5))

        t_idx = self.theme_combo.findData(p.get("theme_accent", "lime"))
        if t_idx >= 0:
            self.theme_combo.setCurrentIndex(t_idx)

        l_idx = self.lang_combo.findData(T.get_language())
        if l_idx >= 0:
            self.lang_combo.setCurrentIndex(l_idx)

        c_idx = self.cam_combo.findData(int(p.get("camera_id", 0) or 0))
        if c_idx >= 0:
            self.cam_combo.setCurrentIndex(c_idx)

        m_idx = self.model_combo.findData(p.get("model_mode", "balanced"))
        if m_idx >= 0:
            self.model_combo.setCurrentIndex(m_idx)

        self.mirror_switch.setChecked(bool(p.get("mirror_mode", True)))
        self.skeleton_switch.setChecked(bool(p.get("show_skeleton", True)))
        self.rotate_switch.setChecked(bool(p.get("rotation_mode", False)))
        self.gpu_switch.setChecked(self.gpu_available and p.get("device", "cpu") == "cuda")
        self.sound_switch.setChecked(bool(p.get("sound_effects", True)))
        self.voice_switch.setChecked(bool(p.get("voice_guidance", True)))

    def refresh_language(self):
        zh = T.get_language() == "zh"
        self.eyebrow_lbl.setText("个性化配置与偏好设置" if zh else "PERSONALIZATION & PREFERENCES")
        self.title_lbl.setText("个人档案与设置" if zh else "Profile & Settings")
        self.save_btn.setText("保存设置" if zh else "Save Preferences")
        self.prof_title.setText("个人档案与目标" if zh else "User Profile")
        self.name_lbl.setText("用户昵称" if zh else "Display Name")
        self.goal_lbl.setText("核心健身目标" if zh else "Primary Fitness Goal")
        self.units_lbl.setText("计量单位" if zh else "Measurement Units")
        self.weight_lbl.setText("体重（用于热量估算）" if zh else "Body Weight (for calorie est.)")
        self.freq_lbl.setText("每周计划训练天数" if zh else "Weekly Training Frequency (days)")
        self.pref_lbl.setText("常用训练动作（优先在概览显示）" if zh else "Preferred Exercises (shown first on Dashboard)")
        self.app_title.setText("主题与交互偏好" if zh else "Theme & Application Preferences")
        self.theme_lbl.setText("主题强调色" if zh else "Theme Accent")
        self.lang_lbl.setText("界面语言" if zh else "Interface Language")
        self.sound_switch.setText("动作计数与成就音效" if zh else "Repetition & Milestone Sound Effects")
        self.voice_switch.setText("AI 实时语音指导" if zh else "AI Voice Guidance Cues")
        self.test_voice_btn.setText("测试语音" if zh else "Test Voice")
        self.cam_title.setText("摄像头与姿态识别设置" if zh else "Camera & Pose Engine Settings")
        self.cam_id_lbl.setText("默认摄像头设备" if zh else "Default Camera Device")
        self.model_lbl.setText("RTMPose 模型档位" if zh else "RTMPose Model Mode")
        self.mirror_switch.setText("默认镜像画面" if zh else "Mirror Camera Preview")
        self.skeleton_switch.setText("显示人体骨架线" if zh else "Show Pose Skeleton Overlay")
        self.rotate_switch.setText("竖屏旋转 90° 模式" if zh else "Portrait 90° Camera Rotation")
        self.gpu_switch.setText("CUDA GPU 加速（如可用）" if zh else "CUDA GPU Acceleration (if available)")
        self.goals_title.setText("每日动作目标次数" if zh else "Daily Repetition Targets")
        self.load_from_state()

    def _on_unit_switched(self):
        new_unit = self.units_combo.currentData()
        cur_val = self.weight_spin.value()
        if new_unit == "imperial" and "kg" in self.weight_spin.suffix():
            self.weight_spin.setSuffix(" lbs")
            self.weight_spin.setValue(round(cur_val * 2.20462, 1))
        elif new_unit == "metric" and "lbs" in self.weight_spin.suffix():
            self.weight_spin.setSuffix(" kg")
            self.weight_spin.setValue(round(cur_val / 2.20462, 1))

    def _on_save_all(self):
        units = self.units_combo.currentData()
        self.profile_manager.set_weight_from_display(
            self.weight_spin.value(),
            "lbs" if units == "imperial" else "kg",
        )

        preferred = [code for code, chk in self._pref_checks.items() if chk.isChecked()]
        new_theme = self.theme_combo.currentData()
        new_lang = self.lang_combo.currentData()
        cam_id = self.cam_combo.currentData()
        model_mode = self.model_combo.currentData()
        device = "cuda" if (self.gpu_available and self.gpu_switch.isChecked()) else "cpu"

        updates = {
            "display_name": self.name_input.text().strip() or "Athlete",
            "fitness_goal": self.goal_combo.currentText(),
            "training_frequency_days": self.freq_spin.value(),
            "preferred_exercises": preferred,
            "units": units,
            "theme_accent": new_theme,
            "language": new_lang,
            "camera_id": cam_id,
            "model_mode": model_mode,
            "device": device,
            "mirror_mode": self.mirror_switch.isChecked(),
            "show_skeleton": self.skeleton_switch.isChecked(),
            "rotation_mode": self.rotate_switch.isChecked(),
            "sound_effects": self.sound_switch.isChecked(),
            "voice_guidance": self.voice_switch.isChecked(),
        }
        self.profile_manager.update(updates)

        # Update daily and weekly goals in workout_tracker
        daily_goals = {}
        for code, spin in self._goal_spins.items():
            val = spin.value()
            daily_goals[code] = val
            self.workout_tracker.workout_goals.setdefault("daily", {})[code] = val
        self.workout_tracker.workout_goals.setdefault("weekly", {})["total_workouts"] = self.freq_spin.value()
        self.workout_tracker.save_goals()

        self.saved_hint.setText("已保存" if T.get_language() == "zh" else "Saved")
        self.profile_saved.emit(updates)
        self.goals_saved.emit(daily_goals, self.freq_spin.value())
        self.camera_settings_changed.emit(updates)
        if new_theme != AppStyles.CURRENT_ACCENT:
            self.theme_changed.emit(new_theme)
        if new_lang != T.get_language():
            self.language_changed.emit(new_lang)

