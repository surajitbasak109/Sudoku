from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout

from .button import AppButton


class NumberPad(QWidget):
    number_selected = Signal(int)

    def __init__(self, size: int = 6):
        super().__init__()

        self.size = size

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        for number in range(1, self.size + 1):
            button = AppButton(
                str(number),
                variant="number",
            )

            button.clicked.connect(
                lambda checked=False, n=number: self.number_selected.emit(n)
            )

            layout.addWidget(button)
