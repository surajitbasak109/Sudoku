
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QVBoxLayout,
)


DEFAULT_HINT = "Press Hint for logical guidance."

DEFAULT_INSTRUCTIONS = (
    "1. Scan from top-left to bottom-right.\n\n"
    "2. Select an empty cell.\n\n"
    "3. Eliminate numbers already present "
    "in its row, column and box.\n\n"
    "4. Place the only remaining candidate "
    "and restart scanning.\n\n"
    "5. Otherwise, continue scanning."
)


class HintSidebar(QFrame):

    def __init__(
        self,
        instructions: str = DEFAULT_INSTRUCTIONS,
    ):
        super().__init__()

        self.setObjectName("sidebar")
        self.setMinimumWidth(230)

        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel("Solving Guide")
        title.setObjectName("sectionTitle")

        self.instructions_label = QLabel(instructions)
        self.instructions_label.setWordWrap(True)

        hint_title = QLabel("Current Hint")
        hint_title.setObjectName("sectionTitle")

        self.hint_label = QLabel(DEFAULT_HINT)
        self.hint_label.setObjectName("hintLabel")
        self.hint_label.setWordWrap(True)

        layout.addWidget(title)
        layout.addWidget(self.instructions_label)
        layout.addWidget(hint_title)
        layout.addWidget(self.hint_label)
        layout.addStretch()

    def set_instructions(self, text: str) -> None:
        self.instructions_label.setText(text)

    def set_hint(self, text: str) -> None:
        self.hint_label.setText(text)

    def clear_hint(self) -> None:
        self.hint_label.setText(DEFAULT_HINT)

