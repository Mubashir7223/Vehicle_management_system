"""
FILE: main.py
LOCATION: PythonProject2/main.py
PURPOSE: Starts the application
RUN: python main.py
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui     import QFont
from ui.main_window  import MainWindow


def load_stylesheet():
    """
    Reads the style.qss file and returns it as a string.
    This applies the modern dark theme to the whole app.
    """
    qss_path = os.path.join(os.path.dirname(__file__), "ui", "style.qss")
    try:
        with open(qss_path, "r") as f:
            return f.read()
    except FileNotFoundError:
        print("⚠ style.qss not found — running without theme.")
        return ""


def main():
    # ── Create the Qt application ──
    app = QApplication(sys.argv)

    # ── Apply global font ──
    app.setFont(QFont("Segoe UI", 10))

    # ── Apply modern dark theme ──
    app.setStyleSheet(load_stylesheet())

    # ── Launch main window ──
    window = MainWindow()
    window.show()

    # ── Keep app running until closed ──
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()