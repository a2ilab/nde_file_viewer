#!/usr/bin/env python3
"""
NDE File Viewer - Application entry point.

A VS Code-style HDF5/NDE file viewer.
"""
import sys

from PySide6.QtWidgets import QApplication

from src import MainWindow


def main() -> int:
    """Run the application."""
    app = QApplication(sys.argv)
    app.setApplicationName("NDE File Viewer")
    app.setApplicationVersion("1.0.0")

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
