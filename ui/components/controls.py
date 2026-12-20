
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout

from .button import AppButton


class GameControls(QWidget):

    notes_requested = Signal()
    erase_requested = Signal()
    hint_requested = Signal()

    def __init__(self):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.notes_button = AppButton(
            "Notes OFF",
            checkable=True,
        )

        erase_button = AppButton("Erase")
        hint_button = AppButton("Hint")

        self.notes_button.clicked.connect(
            lambda checked: self.notes_requested.emit()
        )

        erase_button.clicked.connect(
            lambda checked: self.erase_requested.emit()
        )

        hint_button.clicked.connect(
            lambda checked: self.hint_requested.emit()
        )

        layout.addWidget(self.notes_button)
        layout.addWidget(erase_button)
        layout.addWidget(hint_button)

    def set_notes_mode(self, enabled: bool) -> None:

        self.notes_button.setChecked(enabled)

        self.notes_button.setText(
            "Notes ON" if enabled else "Notes OFF"
        )


class GameFooter(QWidget):

    new_game_requested = Signal()
    reset_requested = Signal()

    def __init__(self):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        new_button = AppButton(
            "New Game",
            variant="primary",
        )

        reset_button = AppButton("Reset Puzzle")

        new_button.clicked.connect(
            lambda checked: self.new_game_requested.emit()
        )

        reset_button.clicked.connect(
            lambda checked: self.reset_requested.emit()
        )

        layout.addWidget(new_button)
        layout.addWidget(reset_button)

