"""FormFit AI Design System — Dark Charcoal & Electric Lime Sports-Tech Theme."""

from PyQt5.QtGui import QColor, QPalette


ACCENT_PRESETS = {
    "lime": {
        "primary": "#A3E635",
        "hover": "#BEF264",
        "pressed": "#84CC16",
        "soft": "rgba(163, 230, 53, 0.14)",
        "on_accent": "#0B0F08",
    },
    "emerald": {
        "primary": "#34D399",
        "hover": "#6EE7B7",
        "pressed": "#10B981",
        "soft": "rgba(52, 211, 153, 0.14)",
        "on_accent": "#07140F",
    },
    "cyan": {
        "primary": "#38BDF8",
        "hover": "#7DD3FC",
        "pressed": "#0284C7",
        "soft": "rgba(56, 189, 248, 0.14)",
        "on_accent": "#071219",
    },
}


class AppStyles:
    """Centralized visual design tokens and reusable QSS helpers for FormFit AI."""

    CURRENT_ACCENT = "lime"

    # Surface tokens (Dark Charcoal Sports-Tech)
    BG_CANVAS = "#0E1115"
    BG_SIDEBAR = "#12161C"
    BG_SURFACE = "#161B22"
    BG_ELEVATED = "#1C222B"
    BG_RECESSED = "#10141A"
    BORDER_SUBTLE = "#262D38"
    BORDER_HOVER = "#394454"

    # Typography tokens
    TEXT_PRIMARY = "#F5F7FA"
    TEXT_SECONDARY = "#9AA4B2"
    TEXT_MUTED = "#6B7685"

    # Semantic tokens
    COLOR_WARNING = "#F59E0B"
    COLOR_DANGER = "#EF4444"
    COLOR_INFO = "#38BDF8"
    COLOR_SUCCESS = "#A3E635"

    EXERCISE_COLORS = {
        "squat": "#A3E635",
        "pushup": "#38BDF8",
        "situp": "#34D399",
        "bicep_curl": "#F59E0B",
        "tricep_extension": "#F59E0B",
        "lateral_raise": "#A78BFA",
        "overhead_press": "#2DD4BF",
        "leg_raise": "#FB7185",
        "knee_raise": "#60A5FA",
        "knee_press": "#C084FC",
        "crunch": "#4ADE80",
        "pullup": "#FBBF24",
        "Squat": "#A3E635",
        "Push-up": "#38BDF8",
        "Sit-up": "#34D399",
        "Bicep Curl": "#F59E0B",
        "Lateral Raise": "#A78BFA",
        "Overhead Press": "#2DD4BF",
        "Leg Raise": "#FB7185",
        "Knee Raise": "#60A5FA",
        "Knee Press": "#C084FC",
        "Left Knee Press": "#C084FC",
        "Right Knee Press": "#A855F7",
        "Crunch": "#4ADE80",
        "Pull-up": "#FBBF24",
    }

    @classmethod
    def set_accent(cls, accent_name):
        if accent_name in ACCENT_PRESETS:
            cls.CURRENT_ACCENT = accent_name

    @classmethod
    def accent(cls):
        return ACCENT_PRESETS.get(cls.CURRENT_ACCENT, ACCENT_PRESETS["lime"])

    @classmethod
    def accent_color(cls):
        return cls.accent()["primary"]

    @classmethod
    def get_window_palette(cls):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(cls.BG_CANVAS))
        palette.setColor(QPalette.WindowText, QColor(cls.TEXT_PRIMARY))
        palette.setColor(QPalette.Base, QColor(cls.BG_RECESSED))
        palette.setColor(QPalette.AlternateBase, QColor(cls.BG_SURFACE))
        palette.setColor(QPalette.Text, QColor(cls.TEXT_PRIMARY))
        palette.setColor(QPalette.Button, QColor(cls.BG_ELEVATED))
        palette.setColor(QPalette.ButtonText, QColor(cls.TEXT_PRIMARY))
        palette.setColor(QPalette.Highlight, QColor(cls.accent_color()))
        palette.setColor(QPalette.HighlightedText, QColor(cls.accent()["on_accent"]))
        return palette

    @classmethod
    def get_global_stylesheet(cls):
        ac = cls.accent()
        primary = ac["primary"]
        hover = ac["hover"]
        pressed = ac["pressed"]
        on_ac = ac["on_accent"]

        return f"""
            QWidget#RootSurface {{
                background-color: {cls.BG_CANVAS};
            }}
            QWidget {{
                font-family: 'Segoe UI', 'Microsoft YaHei UI', Arial, sans-serif;
                font-size: 10pt;
                color: {cls.TEXT_PRIMARY};
                background-color: transparent;
            }}
            QMainWindow, QDialog {{
                background-color: {cls.BG_CANVAS};
            }}
            QLabel {{
                color: {cls.TEXT_PRIMARY};
                background-color: transparent;
            }}
            QLabel#PageTitle {{
                color: {cls.TEXT_PRIMARY};
                font-size: 18pt;
                font-weight: 800;
            }}
            QLabel#PageSubtitle, QLabel#MutedLabel {{
                color: {cls.TEXT_SECONDARY};
                font-size: 9.5pt;
                font-weight: 500;
            }}
            QLabel#SectionTitle {{
                color: {cls.TEXT_PRIMARY};
                font-size: 12pt;
                font-weight: 700;
            }}
            QLabel#EyebrowLabel {{
                color: {primary};
                font-size: 8.5pt;
                font-weight: 800;
                letter-spacing: 1px;
            }}
            QMenuBar {{
                background-color: {cls.BG_CANVAS};
                color: {cls.TEXT_SECONDARY};
                padding: 3px 10px;
                border-bottom: 1px solid {cls.BORDER_SUBTLE};
            }}
            QMenuBar::item {{
                background: transparent;
                padding: 5px 10px;
                border-radius: 6px;
            }}
            QMenuBar::item:selected {{
                background-color: {cls.BG_SURFACE};
                color: {cls.TEXT_PRIMARY};
            }}
            QMenu {{
                background-color: {cls.BG_SURFACE};
                color: {cls.TEXT_PRIMARY};
                border: 1px solid {cls.BORDER_HOVER};
                padding: 6px;
                border-radius: 8px;
            }}
            QMenu::item {{
                padding: 7px 24px 7px 12px;
                border-radius: 5px;
            }}
            QMenu::item:selected {{
                background-color: {cls.BG_ELEVATED};
                color: {primary};
            }}
            QStatusBar {{
                background-color: {cls.BG_SIDEBAR};
                color: {cls.TEXT_SECONDARY};
                border-top: 1px solid {cls.BORDER_SUBTLE};
                padding: 3px 12px;
                font-size: 9pt;
            }}
            QFrame#Sidebar {{
                background-color: {cls.BG_SIDEBAR};
                border-right: 1px solid {cls.BORDER_SUBTLE};
            }}
            QFrame#TopBar {{
                background-color: {cls.BG_SIDEBAR};
                border-bottom: 1px solid {cls.BORDER_SUBTLE};
            }}
            QFrame#Card, QFrame#PanelCard {{
                background-color: {cls.BG_SURFACE};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 12px;
            }}
            QFrame#CardInteractive {{
                background-color: {cls.BG_SURFACE};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 12px;
            }}
            QFrame#CardInteractive:hover {{
                border: 1px solid {primary};
                background-color: {cls.BG_ELEVATED};
            }}
            QFrame#RecessedTile, QFrame#CounterMetric, QFrame#StatusTile, QFrame#RailCountTile {{
                background-color: {cls.BG_RECESSED};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 10px;
            }}
            QFrame#VideoShell {{
                background-color: #090B0E;
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 12px;
            }}
            QFrame#StatusRail, QFrame#ControlDock {{
                background-color: {cls.BG_SURFACE};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 12px;
            }}
            QPushButton#NavButton {{
                text-align: left;
                padding: 11px 14px;
                border-radius: 9px;
                border: 1px solid transparent;
                color: {cls.TEXT_SECONDARY};
                background-color: transparent;
                font-size: 10pt;
                font-weight: 600;
            }}
            QPushButton#NavButton:hover {{
                background-color: {cls.BG_SURFACE};
                color: {cls.TEXT_PRIMARY};
            }}
            QPushButton#NavButton:checked {{
                background-color: {ac["soft"]};
                border: 1px solid {primary};
                color: {primary};
                font-weight: 700;
            }}
            QPushButton#PrimaryButton {{
                background-color: {primary};
                color: {on_ac};
                border: none;
                border-radius: 8px;
                padding: 9px 16px;
                font-weight: 800;
                font-size: 10pt;
            }}
            QPushButton#PrimaryButton:hover {{
                background-color: {hover};
            }}
            QPushButton#PrimaryButton:pressed {{
                background-color: {pressed};
            }}
            QPushButton#PrimaryButton:disabled {{
                background-color: {cls.BG_ELEVATED};
                color: {cls.TEXT_MUTED};
            }}
            QPushButton#SecondaryButton {{
                background-color: {cls.BG_ELEVATED};
                color: {cls.TEXT_PRIMARY};
                border: 1px solid {cls.BORDER_HOVER};
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: 700;
                font-size: 9.5pt;
            }}
            QPushButton#SecondaryButton:hover {{
                border-color: {primary};
                color: {primary};
            }}
            QPushButton#SmallSecondaryButton {{
                background-color: {cls.BG_ELEVATED};
                color: {cls.TEXT_PRIMARY};
                border: 1px solid {cls.BORDER_HOVER};
                border-radius: 7px;
                padding: 5px 11px;
                font-weight: 700;
                font-size: 8.5pt;
            }}
            QPushButton#SmallSecondaryButton:hover {{
                border-color: {primary};
                color: {primary};
            }}
            QPushButton#SmallPrimaryButton {{
                background-color: {primary};
                color: {on_ac};
                border: none;
                border-radius: 7px;
                padding: 5px 12px;
                font-weight: 800;
                font-size: 8.5pt;
            }}
            QPushButton#SmallPrimaryButton:hover {{
                background-color: {hover};
            }}
            QPushButton#DangerButton {{
                background-color: rgba(239, 68, 68, 0.16);
                color: #FCA5A5;
                border: 1px solid #EF4444;
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: 700;
            }}
            QPushButton#DangerButton:hover {{
                background-color: #EF4444;
                color: #FFFFFF;
            }}
            QPushButton#WarningButton {{
                background-color: rgba(245, 158, 11, 0.16);
                color: #FCD34D;
                border: 1px solid #F59E0B;
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: 700;
            }}
            QPushButton#WarningButton:hover {{
                background-color: #F59E0B;
                color: #140E04;
            }}
            QPushButton#ChipButton {{
                background-color: {cls.BG_RECESSED};
                color: {cls.TEXT_SECONDARY};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 16px;
                padding: 6px 14px;
                font-size: 9pt;
                font-weight: 600;
            }}
            QPushButton#ChipButton:hover {{
                border-color: {cls.BORDER_HOVER};
                color: {cls.TEXT_PRIMARY};
            }}
            QPushButton#ChipButton:checked {{
                background-color: {ac["soft"]};
                border-color: {primary};
                color: {primary};
                font-weight: 700;
            }}
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
                background-color: {cls.BG_RECESSED};
                color: {cls.TEXT_PRIMARY};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 8px;
                padding: 7px 10px;
                min-height: 22px;
            }}
            QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {{
                border-color: {cls.BORDER_HOVER};
            }}
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
                border-color: {primary};
            }}
            QComboBox::drop-down {{
                border: 0px;
                width: 26px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {cls.BG_SURFACE};
                color: {cls.TEXT_PRIMARY};
                border: 1px solid {cls.BORDER_HOVER};
                selection-background-color: {cls.BG_ELEVATED};
                selection-color: {primary};
                outline: 0px;
            }}
            QCheckBox {{
                color: {cls.TEXT_PRIMARY};
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border-radius: 5px;
                border: 1px solid {cls.BORDER_HOVER};
                background-color: {cls.BG_RECESSED};
            }}
            QCheckBox::indicator:checked {{
                background-color: {primary};
                border-color: {primary};
            }}
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
            QScrollArea > QWidget > QWidget {{
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                background-color: transparent;
                width: 9px;
                margin: 2px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {cls.BORDER_HOVER};
                border-radius: 4px;
                min-height: 36px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {primary};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar:horizontal {{
                background-color: transparent;
                height: 9px;
                margin: 2px;
            }}
            QScrollBar::handle:horizontal {{
                background-color: {cls.BORDER_HOVER};
                border-radius: 4px;
                min-width: 36px;
            }}
            QTabWidget::pane {{
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 10px;
                background-color: {cls.BG_SURFACE};
                padding: 12px;
            }}
            QTabBar::tab {{
                background-color: {cls.BG_RECESSED};
                color: {cls.TEXT_SECONDARY};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                padding: 9px 22px;
                margin-right: 4px;
                font-weight: 700;
                font-size: 9.5pt;
            }}
            QTabBar::tab:selected {{
                background-color: {cls.BG_SURFACE};
                color: {primary};
                border-bottom: 2px solid {primary};
            }}
            QTabBar::tab:hover:!selected {{
                color: {cls.TEXT_PRIMARY};
                background-color: {cls.BG_ELEVATED};
            }}
            QTableWidget {{
                background-color: {cls.BG_RECESSED};
                alternate-background-color: {cls.BG_SURFACE};
                color: {cls.TEXT_PRIMARY};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 10px;
                gridline-color: {cls.BORDER_SUBTLE};
                selection-background-color: {cls.BG_ELEVATED};
                selection-color: {primary};
            }}
            QTableWidget::item {{
                padding: 8px 10px;
                border: none;
            }}
            QHeaderView::section {{
                background-color: {cls.BG_ELEVATED};
                color: {cls.TEXT_SECONDARY};
                padding: 9px 10px;
                border: none;
                border-bottom: 1px solid {cls.BORDER_SUBTLE};
                font-weight: 700;
                font-size: 9pt;
            }}
            QProgressBar {{
                background-color: {cls.BG_RECESSED};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 6px;
                text-align: center;
                color: {cls.TEXT_PRIMARY};
                font-size: 8.5pt;
                font-weight: 700;
                min-height: 16px;
            }}
            QProgressBar::chunk {{
                background-color: {primary};
                border-radius: 5px;
            }}
            QLabel#RailTitle {{
                color: {primary};
                font-size: 8.5pt;
                font-weight: 800;
                letter-spacing: 1px;
            }}
            QLabel#RailLabel, QLabel#DockLabel {{
                color: {cls.TEXT_SECONDARY};
                font-size: 8.5pt;
                font-weight: 700;
            }}
            QLabel#RailCount {{
                color: {primary};
                background-color: #090C10;
                border: 1px solid {primary};
                border-radius: 10px;
                font-size: 42pt;
                font-weight: 900;
            }}
            QLabel#RailValue {{
                color: {cls.TEXT_PRIMARY};
                font-size: 11.5pt;
                font-weight: 800;
            }}
            QLabel#BadgePill {{
                background-color: {cls.BG_ELEVATED};
                color: {cls.TEXT_SECONDARY};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 12px;
                padding: 4px 10px;
                font-size: 8.5pt;
                font-weight: 700;
            }}
            QLabel#AccentPill {{
                background-color: {ac["soft"]};
                color: {primary};
                border: 1px solid {primary};
                border-radius: 12px;
                padding: 4px 10px;
                font-size: 8.5pt;
                font-weight: 800;
            }}
        """

    @classmethod
    def get_card_style(cls):
        return f"""
            QFrame#PanelCard {{
                background-color: {cls.BG_SURFACE};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 12px;
            }}
            QFrame#CounterMetric {{
                background-color: {cls.BG_RECESSED};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 10px;
            }}
        """

    @classmethod
    def get_exercise_combo_style(cls):
        return ""

    @classmethod
    def get_camera_combo_style(cls):
        return ""

    @classmethod
    def get_counter_value_style(cls, color=None):
        c = color or cls.accent_color()
        return f"""
            color: {c};
            background-color: {cls.BG_RECESSED};
            border-radius: 10px;
            padding: 6px;
            border: 1px solid {c};
            font-size: 38pt;
            font-weight: 900;
        """

    @classmethod
    def get_success_counter_style(cls):
        ac = cls.accent()
        return f"""
            color: {ac["on_accent"]};
            background-color: {ac["primary"]};
            border-radius: 10px;
            padding: 6px;
            border: 1px solid {ac["primary"]};
            font-size: 38pt;
            font-weight: 900;
        """

    @classmethod
    def get_angle_value_style(cls, color=None, highlight=False):
        c = cls.COLOR_WARNING if highlight else (color or cls.accent_color())
        return f"""
            color: {c};
            background-color: {cls.BG_RECESSED};
            border-radius: 10px;
            padding: 6px;
            border: 1px solid {c};
            font-size: 24pt;
            font-weight: 800;
        """

    @classmethod
    def get_phase_indicator_style(cls, active=False, color=None):
        ac = cls.accent()
        c = color or ac["primary"]
        bg = c if active else cls.BG_RECESSED
        fg = ac["on_accent"] if active else cls.TEXT_MUTED
        border = c if active else cls.BORDER_SUBTLE
        return f"""
            font-size: 9.5pt;
            color: {fg};
            background-color: {bg};
            border: 1px solid {border};
            border-radius: 8px;
            font-weight: 800;
        """

    @classmethod
    def get_group_box_style(cls):
        return f"""
            QGroupBox {{
                font-weight: 700;
                color: {cls.TEXT_PRIMARY};
                background-color: {cls.BG_SURFACE};
                border: 1px solid {cls.BORDER_SUBTLE};
                border-radius: 12px;
                margin-top: 14px;
                padding: 14px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 8px;
                color: {cls.TEXT_SECONDARY};
                background-color: {cls.BG_CANVAS};
            }}
        """

    @classmethod
    def get_phase_group_style(cls):
        return cls.get_group_box_style()

    @classmethod
    def _button_style(cls, bg, fg, hover, pressed, border="transparent"):
        border_rule = "none" if border == "transparent" else f"1px solid {border}"
        return f"""
            QPushButton {{
                background-color: {bg};
                color: {fg};
                border: {border_rule};
                border-radius: 8px;
                padding: 7px 12px;
                font-weight: 800;
                font-size: 9.5pt;
            }}
            QPushButton:hover {{
                background-color: {hover};
            }}
            QPushButton:pressed {{
                background-color: {pressed};
            }}
            QPushButton:disabled {{
                background-color: {cls.BG_ELEVATED};
                color: {cls.TEXT_MUTED};
                border: 1px solid {cls.BORDER_SUBTLE};
            }}
        """

    @classmethod
    def get_increase_button_style(cls):
        ac = cls.accent()
        return cls._button_style(ac["primary"], ac["on_accent"], ac["hover"], ac["pressed"])

    @classmethod
    def get_decrease_button_style(cls):
        return cls._button_style("#222A35", cls.TEXT_PRIMARY, "#2D3746", "#181E27", border=cls.BORDER_HOVER)

    @classmethod
    def get_reset_button_style(cls):
        return cls._button_style(cls.BG_ELEVATED, cls.TEXT_SECONDARY, "#27303D", cls.BG_RECESSED, border=cls.BORDER_SUBTLE)

    @classmethod
    def get_confirm_button_style(cls):
        return cls._button_style("#38BDF8", "#06131C", "#7DD3FC", "#0284C7")

    @classmethod
    def get_success_button_style(cls):
        ac = cls.accent()
        return cls._button_style(ac["primary"], ac["on_accent"], ac["hover"], ac["pressed"])

    @classmethod
    def get_panel_title_style(cls):
        return f"color: {cls.TEXT_PRIMARY}; font-size: 18pt; font-weight: 800;"

    @classmethod
    def get_field_label_style(cls):
        return f"color: {cls.TEXT_SECONDARY}; font-size: 9pt; font-weight: 700;"

    @classmethod
    def get_section_label_style(cls):
        return f"color: {cls.TEXT_PRIMARY}; font-size: 11pt; font-weight: 800;"

    @classmethod
    def get_stage_value_style(cls):
        return f"""
            color: {cls.TEXT_PRIMARY};
            background-color: {cls.BG_RECESSED};
            border: 1px solid {cls.BORDER_SUBTLE};
            border-radius: 8px;
            font-size: 13pt;
            font-weight: 800;
        """

    @classmethod
    def get_toggle_button_style(cls, checked=False):
        if checked:
            return cls.get_increase_button_style()
        return cls.get_reset_button_style()
