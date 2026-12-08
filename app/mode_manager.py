"""Mode & Navigation manager for FormFit AI's 5-section workspace."""

from PyQt5.QtCore import QTimer
from core.translations import Translations as T


class ModeManager:
    """Handles navigation across Dashboard, Live Training, Exercise Library, Workout History, and Settings."""

    def __init__(self, main_window):
        self.main_window = main_window

    def navigate(self, page_key):
        """Switch cleanly to the requested application section and manage camera resources."""
        page_map = {
            "dashboard": self.main_window.dashboard_page,
            "training": self.main_window.live_training_page,
            "library": self.main_window.exercise_library_page,
            "history": self.main_window.workout_history_page,
            "settings": self.main_window.profile_settings_page,
        }
        target = page_map.get(page_key)
        if target is None:
            return

        prev_page = getattr(self.main_window, "current_page", "dashboard")
        self.main_window.current_page = page_key

        # Stop live camera when leaving Live Training so hardware & CPU stay idle
        if prev_page == "training" and page_key != "training":
            if getattr(self.main_window, "session_state", "ready") == "active":
                self.main_window.pause_session()
            if hasattr(self.main_window, "video_thread") and self.main_window.video_thread.isRunning():
                self.main_window.video_thread.stop()

        self.main_window.content_stack.setCurrentWidget(target)

        # Sync left sidebar active state
        for key, btn in getattr(self.main_window, "nav_buttons", {}).items():
            btn.setChecked(key == page_key)

        # Sync top header title
        if hasattr(self.main_window, "update_header_for_page"):
            self.main_window.update_header_for_page(page_key)

        # Page-specific refresh / activation
        is_training = page_key == "training"
        if hasattr(self.main_window, "toggle_skeleton_action"):
            self.main_window.toggle_skeleton_action.setEnabled(is_training)
        if hasattr(self.main_window, "toggle_rotation_action"):
            self.main_window.toggle_rotation_action.setEnabled(is_training)
        if hasattr(self.main_window, "toggle_mirror_action"):
            self.main_window.toggle_mirror_action.setEnabled(is_training)

        if page_key == "dashboard":
            self.main_window.dashboard_page.refresh_data()
            self.main_window.statusBar.showMessage(T.get("nav_dashboard"))
        elif page_key == "training":
            if hasattr(self.main_window, "video_display") and not self.main_window.video_thread.isRunning():
                if self.main_window.is_camera_source:
                    cam_id = getattr(self.main_window, "current_camera_id", 0)
                    self.main_window.video_display.show_loading_state(
                        f"Connecting to Camera {cam_id}...",
                        "Starting real-time RTMPose tracking engine.",
                    )
                    self.main_window.setup_video_thread()
                QTimer.singleShot(180, self.main_window.start_video)
            self.main_window.statusBar.showMessage(T.get("switched_to_workout"))
        elif page_key == "library":
            self.main_window.exercise_library_page.refresh_exercises()
            self.main_window.statusBar.showMessage(T.get("nav_exercise_library"))
        elif page_key == "history":
            self.main_window.update_today_stats()
            self.main_window.update_stats_overview()
            self.main_window.workout_history_page.refresh_all()
            self.main_window.statusBar.showMessage(T.get("switched_to_stats"))
        elif page_key == "settings":
            self.main_window.profile_settings_page.load_from_state()
            self.main_window.statusBar.showMessage(T.get("nav_settings"))

    def switch_to_workout_mode(self):
        self.navigate("training")

    def switch_to_stats_mode(self):
        self.navigate("history")
