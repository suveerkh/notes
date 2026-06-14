import sys
import os
import traceback
import datetime

from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import QStandardPaths

from ui.app import PhantomNotesApp


def main():
    app = QApplication(sys.argv)
    app.setOrganizationName("Phantom")
    app.setApplicationName("Phantom Notes")
    window = PhantomNotesApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        error_msg = traceback.format_exc()
        try:
            log_dir = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
            os.makedirs(log_dir, exist_ok=True)
            with open(os.path.join(log_dir, "crash_log.txt"), "w") as f:
                f.write(f"Crash at {datetime.datetime.now()}:\n{error_msg}")
        except Exception:
            pass

        try:
            from PyQt6.QtWidgets import QApplication
            if not QApplication.instance():
                _app = QApplication(sys.argv)
            QMessageBox.critical(None, "Application Error",
                                 f"An error occurred:\n{e}\n\nCheck crash_log.txt in AppData.")
        except Exception:
            print(error_msg)