"""FormFit AI Desktop Application Entry Point."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    try:
        from core.rtmpose_processor import ensure_windows_msvc_runtime
        ensure_windows_msvc_runtime()

        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtGui import QIcon
        from app.main_window import WorkoutTrackerApp

        app = QApplication(sys.argv)
        app.setApplicationName("FormFit AI")
        app.setApplicationVersion("2.0.0")

        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(base_dir, "assets", "Logo.ico")
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))

        window = WorkoutTrackerApp()
        window.show()

        sys.exit(app.exec_())

    except ImportError as e:
        print(f"Import error: {e}")
        print("Please ensure all dependencies are installed correctly")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Startup failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
