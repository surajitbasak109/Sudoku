
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QProgressBar,
    QHBoxLayout,
)


class StatisticsPanel(QWidget):

    def __init__(self):
        super().__init__()

        self.difficulty_label = QLabel()
        self.mistakes_label = QLabel()
        self.progress_bar = QProgressBar()

        self.progress_bar.setFormat("Progress: %p%")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.difficulty_label)
        layout.addWidget(self.mistakes_label)
        layout.addWidget(self.progress_bar, 1)

    def update_statistics(
        self,
        difficulty: str,
        mistakes: int,
        filled: int,
        total: int,
    ) -> None:

        self.difficulty_label.setText(
            f"Difficulty: {difficulty.title()}"
        )

        self.mistakes_label.setText(
            f"Mistakes: {mistakes}"
        )

        self.progress_bar.setRange(0, total)
        self.progress_bar.setValue(filled)

