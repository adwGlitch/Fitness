"""Menu manager — menu bar shortcuts, language switching, and About FormFit AI dialog."""

from PyQt5.QtWidgets import QAction, QDialog, QDialogButtonBox, QTextBrowser, QVBoxLayout
from core.translations import Translations as T
from ui.styles import AppStyles


class MenuManager:
    """Manages desktop menu bar actions and language switching."""

    def __init__(self, main_window):
        self.main_window = main_window

    def setup_menu_bar(self):
        menubar = self.main_window.menuBar()
        menubar.clear()

        # Tools menu
        tools_menu = menubar.addMenu(T.get("tools_menu"))

        self.main_window.toggle_skeleton_action = QAction(T.get("skeleton_display"), self.main_window, checkable=True)
        self.main_window.toggle_skeleton_action.setChecked(self.main_window.pose_processor.show_skeleton)
        self.main_window.toggle_skeleton_action.triggered.connect(lambda checked: self.main_window.toggle_skeleton(checked))
        tools_menu.addAction(self.main_window.toggle_skeleton_action)

        self.main_window.toggle_mirror_action = QAction(T.get("mirror_mode"), self.main_window, checkable=True)
        self.main_window.toggle_mirror_action.setChecked(getattr(self.main_window, "mirror_mode", True))
        self.main_window.toggle_mirror_action.triggered.connect(lambda checked: self.main_window.toggle_mirror(checked))
        tools_menu.addAction(self.main_window.toggle_mirror_action)

        self.main_window.toggle_rotation_action = QAction(T.get("rotation_mode"), self.main_window, checkable=True)
        self.main_window.toggle_rotation_action.setChecked(getattr(self.main_window, "rotation_mode", False))
        self.main_window.toggle_rotation_action.triggered.connect(lambda checked: self.main_window.toggle_rotation(checked))
        tools_menu.addAction(self.main_window.toggle_rotation_action)

        tools_menu.addSeparator()

        open_action = QAction(T.get("video_file"), self.main_window)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.main_window.open_video_file)
        tools_menu.addAction(open_action)

        camera_mode_action = QAction(T.get("camera_mode"), self.main_window)
        camera_mode_action.triggered.connect(self.main_window.switch_to_camera_mode)
        tools_menu.addAction(camera_mode_action)

        # Navigation menu
        mode_menu = menubar.addMenu(T.get("mode_menu"))
        for key, tr_key in (
            ("dashboard", "nav_dashboard"),
            ("training", "nav_live_training"),
            ("library", "nav_exercise_library"),
            ("history", "nav_workout_history"),
            ("settings", "nav_settings"),
        ):
            act = QAction(T.get(tr_key), self.main_window)
            act.triggered.connect(lambda _, k=key: self.main_window.navigate_to(k))
            mode_menu.addAction(act)

        # Language menu
        language_menu = menubar.addMenu(T.get("language_menu"))
        self.main_window.english_action = QAction(T.get("english"), self.main_window, checkable=True)
        self.main_window.english_action.setChecked(T.current_language == "en")
        self.main_window.english_action.triggered.connect(lambda: self.main_window.change_language("en"))
        language_menu.addAction(self.main_window.english_action)

        self.main_window.chinese_action = QAction(T.get("chinese"), self.main_window, checkable=True)
        self.main_window.chinese_action.setChecked(T.current_language == "zh")
        self.main_window.chinese_action.triggered.connect(lambda: self.main_window.change_language("zh"))
        language_menu.addAction(self.main_window.chinese_action)

        # Help menu
        help_menu = menubar.addMenu(T.get("help_menu"))
        about_action = QAction(T.get("about"), self.main_window)
        about_action.triggered.connect(self.main_window.show_about)
        help_menu.addAction(about_action)

    def show_about(self):
        dialog = QDialog(self.main_window)
        dialog.setWindowTitle(T.get("about_title"))
        dialog.resize(540, 480)
        dialog.setStyleSheet(AppStyles.get_global_stylesheet())

        layout = QVBoxLayout(dialog)
        browser = QTextBrowser(dialog)
        browser.setOpenExternalLinks(True)
        browser.setStyleSheet(
            f"background-color: {AppStyles.BG_SURFACE}; color: {AppStyles.TEXT_PRIMARY}; "
            f"border: 1px solid {AppStyles.BORDER_SUBTLE}; border-radius: 8px; padding: 12px;"
        )
        browser.setHtml(T.get("about_html"))
        layout.addWidget(browser)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok, dialog)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)
        dialog.exec_()

    def change_language(self, language):
        if T.set_language(language):
            self.main_window.current_language = language
            if hasattr(self.main_window, "profile_manager"):
                self.main_window.profile_manager.update({"language": language})

            self.main_window.setWindowTitle(T.get("app_title"))
            self.setup_menu_bar()
            if hasattr(self.main_window, "update_language"):
                self.main_window.update_language()
            if hasattr(self.main_window, "live_training_page"):
                self.main_window.live_training_page.update_language()
            if hasattr(self.main_window, "dashboard_page"):
                self.main_window.dashboard_page.refresh_data()
            if hasattr(self.main_window, "exercise_library_page"):
                self.main_window.exercise_library_page.refresh_exercises()
            if hasattr(self.main_window, "workout_history_page"):
                self.main_window.workout_history_page.update_language()
            if hasattr(self.main_window, "profile_settings_page"):
                self.main_window.profile_settings_page.refresh_language()

            self.main_window.statusBar.showMessage(T.get("language_changed"))
