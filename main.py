import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox

from ui import SudokuWindow


def main() -> int:

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName("Sudoku")
    app.setApplicationName("Sudoku")

    stylesheet = (
        Path(__file__).parent / "ui" / "styles.qss"
    )

    if stylesheet.exists():
        app.setStyleSheet(
            stylesheet.read_text(encoding="utf-8")
        )

    try:
        window = SudokuWindow()

    except RuntimeError as error:

        QMessageBox.critical(
            None, "Startup Error", str(error)
        )

        return 1

    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
