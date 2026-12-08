"""FormFit AI Main Window — orchestrates core CV engine, coaching, persistence, and 5-page UI."""

import os
import sys
from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QStatusBar,
    QLabel,
    QFrame,
    QPushButton,
    QStackedWidget,
    QDialog,
)
from PyQt5.QtCore import Qt, QTimer

from core.video_thread import VideoThread
from core.rtmpose_processor import RTMPoseProcessor
from core.sound_manager import SoundManager
from core.workout_tracker import WorkoutTracker
from core.profile_manager import ProfileManager
from core.coaching_engine import CoachingEngine
from core.voice_coach import VoiceCoach
from core.exercise_catalog import ExerciseCatalog
from core.translations import Translations as T
from exercise_counters import ExerciseCounter

from ui.styles import AppStyles
from ui.custom_widgets import BrandLogoMark
from ui.pages.dashboard_page import DashboardPage
from ui.pages.live_training_page import LiveTrainingPage
from ui.pages.exercise_library_page import ExerciseLibraryPage
from ui.pages.workout_history_page import WorkoutHistoryPage
from ui.pages.profile_settings_page import ProfileSettingsPage
from ui.dialogs.session_summary_dialog import SessionSummaryDialog

from .mode_manager import ModeManager
from .menu_manager import MenuManager
from .stats_manager import StatsManager
from .video_processor import VideoProcessor
from .counter_manager import CounterManager


class WorkoutTrackerApp(QMainWindow):
    """FormFit AI Desktop Application Main Window."""

    def __init__(self):
        super().__init__()
        self.profile_manager = ProfileManager()
        T.set_language(self.profile_manager.get("language", "en"))
        AppStyles.set_accent(self.profile_manager.get("theme_accent", "lime"))

        self.setWindowTitle(T.get("app_title"))
        self.setMinimumSize(1080, 700)
        self.resize(1340, 860)

        self._init_core_components()
        self._init_video_preferences()
        self._init_managers()
        self._init_state_variables()

        self.setup_ui()
        self.setup_video_thread()
        self.setup_animation_timer()
        self._init_panels()

        self.apply_profile_preferences()
        self.navigate_to("dashboard")
        self.statusBar.showMessage(
            f"{T.get('welcome')} — RTMPose ({self.model_mode}) on {self.device.upper()}"
        )

    @staticmethod
    def _register_nvidia_dll_dirs():
        try:
            import nvidia
            nvidia_root = os.path.dirname(nvidia.__file__)
            paths_to_add = []
            for pkg in os.listdir(nvidia_root):
                bin_dir = os.path.join(nvidia_root, pkg, "bin")
                if os.path.isdir(bin_dir):
                    paths_to_add.append(bin_dir)
            if paths_to_add:
                os.environ["PATH"] = ";".join(paths_to_add) + ";" + os.environ.get("PATH", "")
        except ImportError:
            pass
        except Exception as e:
            print(f"Warning: Failed to register NVIDIA DLL dirs: {e}")

    def _detect_device(self):
        self._register_nvidia_dll_dirs()
        try:
            import onnxruntime as ort
            if "CUDAExecutionProvider" not in ort.get_available_providers():
                return "cpu"
            base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            det_model = os.path.join(base_dir, "models", "yolox_nano_8xb8-300e_humanart-40f6f0d0.onnx")
            if not os.path.exists(det_model):
                return "cpu"
            sess_options = ort.SessionOptions()
            sess_options.log_severity_level = 4
            devnull_fd = os.open(os.devnull, os.O_WRONLY)
            old_stderr_fd = os.dup(2)
            os.dup2(devnull_fd, 2)
            try:
                sess = ort.InferenceSession(det_model, sess_options, providers=["CUDAExecutionProvider"])
                active = sess.get_providers()
                del sess
            finally:
                os.dup2(old_stderr_fd, 2)
                os.close(old_stderr_fd)
                os.close(devnull_fd)
            if "CUDAExecutionProvider" in active:
                self.gpu_available = True
                return "cpu"
        except Exception:
            pass
        self.gpu_available = False
        return "cpu"

    def _init_core_components(self):
        self.gpu_available = False
        self.device = self._detect_device()
        preferred_dev = self.profile_manager.get("device", "cpu")
        if preferred_dev == "cuda" and self.gpu_available:
            self.device = "cuda"

        self.model_mode = self.profile_manager.get("model_mode", "balanced")
        if self.model_mode not in ("lightweight", "balanced", "performance"):
            self.model_mode = "balanced"

        self.exercise_counter = ExerciseCounter()
        self.pose_processor = RTMPoseProcessor(
            exercise_counter=self.exercise_counter,
            mode=self.model_mode,
            backend="onnxruntime",
            device=self.device,
        )
        self.exercise_type = "squat"
        self.sound_manager = SoundManager()
        self.coaching_engine = CoachingEngine()
        self.voice_coach = VoiceCoach(enabled=bool(self.profile_manager.get("voice_guidance", True)))
        self.workout_tracker = WorkoutTracker()

    def _init_video_preferences(self):
        self.current_camera_id = int(self.profile_manager.get("camera_id", 0) or 0)
        self.rotation_mode = bool(self.profile_manager.get("rotation_mode", False))
        self.mirror_mode = bool(self.profile_manager.get("mirror_mode", True))
        self.pose_processor.set_skeleton_visibility(bool(self.profile_manager.get("show_skeleton", True)))
        self.current_video_file = None
        self.is_camera_source = True

    def _init_managers(self):
        self.mode_manager = ModeManager(self)
        self.menu_manager = MenuManager(self)
        self.stats_manager = StatsManager(self)
        self.video_processor = VideoProcessor(self)
        self.counter_manager = CounterManager(self)

    def _init_state_variables(self):
        self.current_count = 0
        self.manual_count = 0
        self.is_resetting = False
        self.suspend_video_processing = False
        self.current_page = "dashboard"
        self.session_state = "ready"  # "ready" | "active" | "paused"
        self.session_seconds = 0
        self.current_fps = 0
        self.current_inference_frame = None

        self.session_timer = QTimer(self)
        self.session_timer.setInterval(1000)
        self.session_timer.timeout.connect(self._on_session_tick)

    def setup_ui(self):
        self.apply_theme(AppStyles.CURRENT_ACCENT)

        central_widget = QWidget()
        central_widget.setObjectName("RootSurface")
        self.setCentralWidget(central_widget)

        outer = QHBoxLayout(central_widget)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Left Navigation Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(248)
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(14, 18, 14, 16)
        sb_lay.setSpacing(8)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        self.logo_mark = BrandLogoMark(38)
        brand_txt = QVBoxLayout()
        brand_txt.setSpacing(1)
        self.brand_label = QLabel(T.get("brand_name"))
        self.brand_label.setStyleSheet("font-size: 14pt; font-weight: 900; letter-spacing: 0.3px;")
        self.brand_tagline = QLabel(T.get("brand_tagline"))
        self.brand_tagline.setWordWrap(True)
        self.brand_tagline.setStyleSheet(f"color: {AppStyles.accent_color()}; font-size: 8pt; font-weight: 700;")
        brand_txt.addWidget(self.brand_label)
        brand_txt.addWidget(self.brand_tagline)
        brand_row.addWidget(self.logo_mark)
        brand_row.addLayout(brand_txt, 1)
        sb_lay.addLayout(brand_row)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background-color: {AppStyles.BORDER_SUBTLE}; max-height: 1px; margin: 8px 0;")
        sb_lay.addWidget(sep)

        self.nav_buttons = {}
        nav_items = [
            ("dashboard", "nav_dashboard"),
            ("training", "nav_live_training"),
            ("library", "nav_exercise_library"),
            ("history", "nav_workout_history"),
            ("settings", "nav_settings"),
        ]
        for key, tr_key in nav_items:
            btn = QPushButton(T.get(tr_key).replace("&", "&&"))
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _, k=key: self.navigate_to(k))
            self.nav_buttons[key] = btn
            sb_lay.addWidget(btn)

        sb_lay.addStretch(1)

        self.runtime_badge = QLabel("")
        self.runtime_badge.setObjectName("BadgePill")
        self.runtime_badge.setAlignment(Qt.AlignCenter)
        self.runtime_badge.setWordWrap(True)
        self.update_runtime_badge()
        sb_lay.addWidget(self.runtime_badge)

        outer.addWidget(sidebar)

        # Right Workspace Shell (TopBar + Stacked Pages)
        right_shell = QWidget()
        r_lay = QVBoxLayout(right_shell)
        r_lay.setContentsMargins(0, 0, 0, 0)
        r_lay.setSpacing(0)

        self.top_bar = QFrame()
        self.top_bar.setObjectName("TopBar")
        self.top_bar.setFixedHeight(54)
        top_lay = QHBoxLayout(self.top_bar)
        top_lay.setContentsMargins(22, 8, 22, 8)
        top_lay.setSpacing(12)

        self.header_page_label = QLabel(T.get("nav_dashboard"))
        self.header_page_label.setStyleSheet("font-size: 12.5pt; font-weight: 800;")
        self.header_goal_pill = QLabel("")
        self.header_goal_pill.setObjectName("BadgePill")

        self.lang_toggle_btn = QPushButton("EN / 中文")
        self.lang_toggle_btn.setObjectName("SmallSecondaryButton")
        self.lang_toggle_btn.clicked.connect(self._toggle_language)

        self.about_btn = QPushButton(T.get("about").replace("&", "&&"))
        self.about_btn.setObjectName("SmallSecondaryButton")
        self.about_btn.clicked.connect(self.show_about)

        top_lay.addWidget(self.header_page_label)
        top_lay.addStretch(1)
        top_lay.addWidget(self.header_goal_pill)
        top_lay.addWidget(self.lang_toggle_btn)
        top_lay.addWidget(self.about_btn)
        r_lay.addWidget(self.top_bar)

        # Pages Stack
        self.content_stack = QStackedWidget()
        self.dashboard_page = DashboardPage(self.workout_tracker, self.profile_manager)
        self.live_training_page = LiveTrainingPage()
        self.exercise_library_page = ExerciseLibraryPage()
        self.workout_history_page = WorkoutHistoryPage(self.workout_tracker, self.profile_manager)
        self.profile_settings_page = ProfileSettingsPage(
            self.profile_manager, self.workout_tracker, gpu_available=self.gpu_available
        )

        # Compatibility aliases expected by existing managers/tests
        self.control_panel = self.live_training_page
        self.video_display = self.live_training_page.video_display
        self.status_rail = None
        self.workout_view = self.live_training_page

        self.content_stack.addWidget(self.dashboard_page)
        self.content_stack.addWidget(self.live_training_page)
        self.content_stack.addWidget(self.exercise_library_page)
        self.content_stack.addWidget(self.workout_history_page)
        self.content_stack.addWidget(self.profile_settings_page)

        r_lay.addWidget(self.content_stack, 1)
        outer.addWidget(right_shell, 1)

        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage(T.get("ready"))

        self.menu_manager.setup_menu_bar()
        self.connect_signals()

    def connect_signals(self):
        # Dashboard
        self.dashboard_page.start_training_requested.connect(self._launch_training)
        self.dashboard_page.navigate_requested.connect(self.navigate_to)

        # Exercise Library
        self.exercise_library_page.start_exercise_requested.connect(self._launch_training)
        self.exercise_library_page.exercises_updated.connect(self._on_exercises_catalog_updated)

        # Live Training
        lt = self.live_training_page
        lt.exercise_changed.connect(self.change_exercise)
        lt.counter_reset.connect(self.reset_counter)
        lt.camera_changed.connect(self.change_camera)
        lt.rotation_toggled.connect(self.toggle_rotation)
        lt.skeleton_toggled.connect(self.toggle_skeleton)
        lt.model_changed.connect(self.change_model)
        lt.mirror_toggled.connect(self.toggle_mirror)
        lt.device_changed.connect(self.change_device)
        lt.counter_increase.connect(self.increase_counter)
        lt.counter_decrease.connect(self.decrease_counter)
        lt.record_confirmed.connect(self.confirm_record)

        lt.session_start_requested.connect(self.start_session)
        lt.session_pause_toggled.connect(self.toggle_pause_session)
        lt.session_stop_requested.connect(self.stop_session_and_summarize)
        lt.open_video_requested.connect(self.open_video_file)
        lt.camera_retry_requested.connect(self.switch_to_camera_mode)
        lt.voice_toggled.connect(self.toggle_voice_guidance)

        # History & Settings
        self.workout_history_page.goal_updated.connect(self.update_goal)
        self.workout_history_page.weekly_goal_updated.connect(self.update_weekly_goal)
        self.workout_history_page.month_changed.connect(self.load_month_stats)

        ps = self.profile_settings_page
        ps.profile_saved.connect(lambda _: self.apply_profile_preferences())
        ps.goals_saved.connect(lambda *_: self.update_stats_overview())
        ps.language_changed.connect(self.change_language)
        ps.theme_changed.connect(self.apply_theme)
        ps.camera_settings_changed.connect(self._apply_camera_settings_from_profile)
        ps.voice_test_requested.connect(self._test_voice_guidance)

    def _init_panels(self):
        self.stats_manager.init_workout_stats()
        self.live_training_page.set_gpu_available(self.gpu_available)
        self.live_training_page.select_exercise(self.exercise_type)
        self.profile_settings_page.set_gpu_available(self.gpu_available)
        self.update_today_stats()
        self.update_stats_overview()

    def apply_theme(self, accent_name):
        AppStyles.set_accent(accent_name)
        self.setPalette(AppStyles.get_window_palette())
        self.setStyleSheet(AppStyles.get_global_stylesheet())
        if hasattr(self, "brand_tagline"):
            self.brand_tagline.setStyleSheet(f"color: {AppStyles.accent_color()}; font-size: 8pt; font-weight: 700;")
        if hasattr(self, "logo_mark"):
            self.logo_mark.update()

    def apply_profile_preferences(self):
        p = self.profile_manager.profile
        self.sound_manager.set_enabled(bool(p.get("sound_effects", True)))
        self.voice_coach.set_enabled(bool(p.get("voice_guidance", True)))
        self.live_training_page.voice_switch.setChecked(bool(p.get("voice_guidance", True)))
        self.header_goal_pill.setText(
            f"{p.get('display_name', 'Athlete')} • {p.get('fitness_goal', 'General Fitness')}"
        )
        self.dashboard_page.refresh_data()

    def _apply_camera_settings_from_profile(self, updates):
        if "mirror_mode" in updates:
            self.toggle_mirror(bool(updates["mirror_mode"]))
            self.live_training_page.mirror_switch.setChecked(bool(updates["mirror_mode"]))
        if "show_skeleton" in updates:
            self.toggle_skeleton(bool(updates["show_skeleton"]))
            self.live_training_page.skeleton_switch.setChecked(bool(updates["show_skeleton"]))
        if "rotation_mode" in updates:
            self.toggle_rotation(bool(updates["rotation_mode"]))
            self.live_training_page.rotation_switch.setChecked(bool(updates["rotation_mode"]))
        if "camera_id" in updates and int(updates["camera_id"]) != self.current_camera_id:
            self.change_camera(int(updates["camera_id"]))
            self.live_training_page.camera_combo.setCurrentIndex(int(updates["camera_id"]))
        if "model_mode" in updates and updates["model_mode"] != self.model_mode:
            self.change_model(updates["model_mode"])
        if "device" in updates and updates["device"] != self.device:
            self.change_device(updates["device"])

    def _on_exercises_catalog_updated(self):
        self.exercise_counter.reload_configs()
        self.pose_processor.reload_exercise_configs()
        self.live_training_page.reload_exercises()
        self.profile_settings_page.load_from_state()
        self.workout_history_page.refresh_all()

    def setup_video_thread(self):
        if hasattr(self, "video_thread") and self.video_thread.isRunning():
            self.video_thread.stop()
        camera_id = getattr(self, "current_camera_id", 0)
        rotate = getattr(self, "rotation_mode", False)
        self.video_thread = VideoThread(
            camera_id=camera_id,
            rotate=rotate,
            display_width=1280,
            display_height=720,
            inference_width=640,
            inference_height=360,
        )
        self.video_thread.main_window = self
        self.video_thread.set_mirror(getattr(self, "mirror_mode", True))
        if hasattr(self, "video_display"):
            self.video_display.set_orientation(portrait_mode=rotate)

        self.video_thread.change_pixmap_signal.connect(self.update_image)
        self.video_thread.camera_error_signal.connect(self._on_camera_error)
        self.video_thread.video_ended_signal.connect(self._on_video_ended)

    def _on_camera_error(self, message):
        if hasattr(self, "video_display"):
            self.video_display.show_error_state(message)
        self.statusBar.showMessage(message)

    def _on_video_ended(self):
        self.statusBar.showMessage("Video playback finished.")
        if self.session_state == "active":
            self.pause_session()

    def start_video(self):
        if not hasattr(self, "video_thread"):
            self.setup_video_thread()
        self.video_thread.set_rotation(getattr(self, "rotation_mode", False))
        self.video_thread.set_mirror(getattr(self, "mirror_mode", True))
        if not self.video_thread.isRunning():
            self.video_thread.start()

    def update_image(self, frame, inference_frame=None, fps=0):
        try:
            self.video_processor.update_image(frame, inference_frame, fps)
        finally:
            if hasattr(self.video_thread, "mark_frame_processed"):
                self.video_thread.mark_frame_processed()

    # Session Lifecycle (Start / Pause / Stop & Summary)
    def start_session(self):
        self.reset_counter()
        self.session_state = "active"
        self.session_seconds = 0
        self.live_training_page.set_session_state("active")
        self.live_training_page.update_timer(0)
        self.session_timer.start()
        ex_name = self.live_training_page.exercise_display_map.get(self.exercise_type, self.exercise_type)
        self.voice_coach.speak(f"Starting {ex_name}", force=True)
        self.statusBar.showMessage(f"Live session active: {ex_name}")

    def toggle_pause_session(self):
        if self.session_state == "active":
            self.pause_session()
        elif self.session_state == "paused":
            self.resume_session()

    def pause_session(self):
        self.session_state = "paused"
        self.session_timer.stop()
        self.live_training_page.set_session_state("paused")
        self.statusBar.showMessage("Training session paused.")

    def resume_session(self):
        self.session_state = "active"
        self.session_timer.start()
        self.live_training_page.set_session_state("active")
        self.statusBar.showMessage("Training session resumed.")

    def stop_session_and_summarize(self):
        self.session_timer.stop()
        prev_state = self.session_state
        self.session_state = "ready"
        self.live_training_page.set_session_state("ready")

        reps = int(self.current_count or 0)
        dur_s = int(self.session_seconds or 0)
        if reps == 0 and dur_s < 3:
            self.reset_counter()
            self.statusBar.showMessage("Session stopped (no reps recorded).")
            return

        telemetry = self.exercise_counter.get_telemetry()
        ex_name = self.live_training_page.exercise_display_map.get(self.exercise_type, self.exercise_type)
        weight_kg = float(self.profile_manager.get("body_weight_kg", 70.0) or 70.0)
        kcal = ExerciseCatalog.estimate_calories(
            self.exercise_type, reps=reps, duration_seconds=dur_s, weight_kg=weight_kg
        )
        insights = self.coaching_engine.summarize_session(
            ex_name, telemetry, dur_s, language=T.get_language()
        )
        prs = self.workout_tracker.get_personal_records().get(self.exercise_type, {})
        today_prior = int(self.workout_tracker.get_today_stats().get(self.exercise_type, 0) or 0)

        summary = {
            "exercise_type": self.exercise_type,
            "exercise_name": ex_name,
            "reps": reps,
            "incomplete_reps": telemetry.get("incomplete_reps", 0),
            "duration_seconds": dur_s,
            "avg_rep_seconds": telemetry.get("avg_rep_seconds"),
            "form_consistency_score": telemetry.get("form_consistency_score"),
            "estimated_calories": kcal,
            "strengths": insights["strengths"],
            "improvements": insights["improvements"],
            "is_new_session_pr": reps > 0 and reps > int(prs.get("best_session_reps", 0) or 0),
            "is_new_daily_pr": reps > 0 and (today_prior + reps) > int(prs.get("best_day_reps", 0) or 0),
        }

        if prev_state in ("active", "paused"):
            self.voice_coach.speak("Your set is complete.", force=True)

        dlg = SessionSummaryDialog(summary, self)
        if dlg.exec_() == QDialog.Accepted:
            self.workout_tracker.add_workout_session(summary)
            self.sound_manager.play_completion_sound()
            self.update_today_stats()
            self.update_stats_overview()
            self.statusBar.showMessage(f"Saved session: {reps} {ex_name} in {dur_s // 60:02d}:{dur_s % 60:02d}")
        else:
            self.statusBar.showMessage("Session discarded.")
        self.reset_counter()

    def _on_session_tick(self):
        if self.session_state == "active":
            self.session_seconds += 1
            self.live_training_page.update_timer(self.session_seconds)

    def _launch_training(self, exercise_code):
        if exercise_code:
            self.change_exercise(exercise_code)
        self.navigate_to("training")

    def navigate_to(self, page_key):
        self.mode_manager.navigate(page_key)

    def update_header_for_page(self, page_key):
        title_map = {
            "dashboard": T.get("nav_dashboard"),
            "training": T.get("nav_live_training"),
            "library": T.get("nav_exercise_library"),
            "history": T.get("nav_workout_history"),
            "settings": T.get("nav_settings"),
        }
        self.header_page_label.setText(title_map.get(page_key, T.get("brand_name")))

    def update_runtime_badge(self):
        if hasattr(self, "runtime_badge"):
            self.runtime_badge.setText(f"RTMPose • {self.model_mode.title()}\n{self.device.upper()} Engine")

    def update_language(self):
        self.brand_label.setText(T.get("brand_name"))
        self.brand_tagline.setText(T.get("brand_tagline"))
        self.about_btn.setText(T.get("about"))
        for key, tr_key in (
            ("dashboard", "nav_dashboard"),
            ("training", "nav_live_training"),
            ("library", "nav_exercise_library"),
            ("history", "nav_workout_history"),
            ("settings", "nav_settings"),
        ):
            if key in self.nav_buttons:
                self.nav_buttons[key].setText(T.get(tr_key).replace("&", "&&"))
        self.update_header_for_page(self.current_page)

    def _toggle_language(self):
        next_lang = "zh" if T.get_language() == "en" else "en"
        self.change_language(next_lang)

    def setup_animation_timer(self):
        self.count_animation_timer = QTimer(self)
        self.count_animation_timer.setSingleShot(True)
        self.count_animation_timer.timeout.connect(self.live_training_page.reset_counter_style)

    def toggle_voice_guidance(self, enabled):
        self.voice_coach.set_enabled(enabled)
        self.profile_manager.update({"voice_guidance": bool(enabled)})
        self.statusBar.showMessage("Voice guidance enabled" if enabled else "Voice guidance muted")

    def _test_voice_guidance(self):
        self.voice_coach.set_enabled(True)
        self.voice_coach.speak("FormFit AI voice coaching is active.", force=True)

    # Delegated methods preserved for full compatibility
    def change_exercise(self, exercise_type):
        self.counter_manager.change_exercise(exercise_type)

    def reset_counter(self):
        self.counter_manager.reset_counter()

    def reset_exercise_state(self):
        self.counter_manager.reset_exercise_state()

    def increase_counter(self, new_count):
        self.counter_manager.increase_counter(new_count)

    def decrease_counter(self, new_count):
        self.counter_manager.decrease_counter(new_count)

    def confirm_record(self, exercise_type):
        self.counter_manager.confirm_record(exercise_type)

    def change_camera(self, index):
        self.video_processor.change_camera(index)

    def toggle_rotation(self, rotate):
        self.video_processor.toggle_rotation(rotate)

    def toggle_skeleton(self, show):
        self.video_processor.toggle_skeleton(show)

    def toggle_mirror(self, mirror):
        self.video_processor.toggle_mirror(mirror)

    def open_video_file(self):
        self.video_processor.open_video_file()

    def switch_to_camera_mode(self):
        self.video_processor.switch_to_camera_mode()

    def change_device(self, device):
        self.video_processor.change_device(device)

    def change_model(self, model_mode):
        self.video_processor.change_model(model_mode)

    def switch_to_workout_mode(self):
        self.mode_manager.switch_to_workout_mode()

    def switch_to_stats_mode(self):
        self.mode_manager.switch_to_stats_mode()

    def show_about(self):
        self.menu_manager.show_about()

    def change_language(self, language):
        self.menu_manager.change_language(language)

    def update_today_stats(self):
        self.stats_manager.update_today_stats()

    def update_stats_overview(self):
        self.stats_manager.update_stats_overview()

    def load_month_stats(self, year, month):
        self.stats_manager.load_month_stats(year, month)

    def update_goal(self, exercise_type, count):
        self.stats_manager.update_goal(exercise_type, count)

    def update_weekly_goal(self, count):
        self.stats_manager.update_weekly_goal(count)

    def closeEvent(self, event):
        if hasattr(self, "session_timer"):
            self.session_timer.stop()
        if hasattr(self, "video_thread") and self.video_thread.isRunning():
            self.video_thread.stop()
        if hasattr(self, "voice_coach"):
            self.voice_coach.shutdown()
        event.accept()
