
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QPushButton


class AppButton(QPushButton):

    def __init__(
        self,
        text: str,
        variant: str = "default",
        checkable: bool = False,
    ):
        super().__init__(text)

        self.setCheckable(checkable)

        self.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        variants = {
            "primary": "primaryButton",
            "number": "numberButton",
            "default": "defaultButton",
        }

        self.setObjectName(
            variants.get(variant, "defaultButton")
        )

        if variant == "number":
            self.setMinimumHeight(48)

