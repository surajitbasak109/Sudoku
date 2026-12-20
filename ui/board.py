
from PySide6.QtCore import Qt, QRectF, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget, QGridLayout

from board import GRID_SIZE, BOX_ROWS, BOX_COLS
from game import Game


class SudokuCell(QWidget):

    clicked = Signal(int, int)

    def __init__(self, row: int, col: int):
        super().__init__()

        self.row = row
        self.col = col

        self.value = 0
        self.notes: set[int] = set()

        self.fixed = False
        self.selected = False
        self.highlighted = False
        self.hinted = False

        self.setFixedSize(72, 72)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.row, self.col)

    def background_color(self) -> QColor:

        if self.selected:
            return QColor("#85BCE5")

        if self.hinted:
            return QColor("#C8EACF")

        if self.highlighted:
            return QColor("#BFDDF2")

        box = self.row // BOX_ROWS + self.col // BOX_COLS

        return QColor(
            "#D5E8F7" if box % 2 == 0 else "#EDF5FC"
        )

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.fillRect(
            self.rect(), self.background_color()
        )

        if self.value:
            self.draw_value(painter)
        else:
            self.draw_notes(painter)

        self.draw_borders(painter)

    def draw_value(self, painter: QPainter):

        font = QFont("Segoe UI", 24)
        font.setBold(self.fixed)

        painter.setFont(font)

        painter.setPen(
            QColor("#243B53" if self.fixed else "#1565C0")
        )

        painter.drawText(
            self.rect(),
            Qt.AlignmentFlag.AlignCenter,
            str(self.value),
        )

    def draw_notes(self, painter: QPainter):

        painter.setFont(QFont("Segoe UI", 11))
        painter.setPen(QColor("#52758A"))

        width = self.width() / BOX_COLS
        height = self.height() / BOX_ROWS

        for value in sorted(self.notes):

            row, col = divmod(value - 1, BOX_COLS)

            rect = QRectF(
                col * width,
                row * height,
                width,
                height,
            )

            painter.drawText(
                rect,
                Qt.AlignmentFlag.AlignCenter,
                str(value),
            )

    def draw_borders(self, painter: QPainter):

        w = self.width() - 1
        h = self.height() - 1

        painter.setPen(QPen(QColor("#A5BFD2"), 1))
        painter.drawRect(0, 0, w, h)

        painter.setPen(QPen(QColor("#456A85"), 3))

        if self.row % BOX_ROWS == 0:
            painter.drawLine(0, 0, w, 0)

        if self.col % BOX_COLS == 0:
            painter.drawLine(0, 0, 0, h)

        if (self.row + 1) % BOX_ROWS == 0:
            painter.drawLine(0, h, w, h)

        if (self.col + 1) % BOX_COLS == 0:
            painter.drawLine(w, 0, w, h)


class SudokuBoard(QWidget):

    cell_selected = Signal(int, int)

    def __init__(self):
        super().__init__()

        self.selected: tuple[int, int] | None = None
        self.hinted: tuple[int, int] | None = None

        self.cells: dict[
            tuple[int, int], SudokuCell
        ] = {}

        self.build()

    def build(self):

        layout = QGridLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):

                cell = SudokuCell(row, col)

                cell.clicked.connect(self.select)

                self.cells[(row, col)] = cell
                layout.addWidget(cell, row, col)

    def select(self, row: int, col: int):

        self.selected = (row, col)
        self.cell_selected.emit(row, col)

    def navigate(self, delta_row: int, delta_col: int):

        if self.selected is None:
            self.select(0, 0)
            return

        row, col = self.selected

        row = max(0, min(GRID_SIZE - 1, row + delta_row))
        col = max(0, min(GRID_SIZE - 1, col + delta_col))

        self.select(row, col)

    def is_related(self, row: int, col: int) -> bool:

        if self.selected is None:
            return False

        r, c = self.selected

        same_box = (
            row // BOX_ROWS == r // BOX_ROWS
            and col // BOX_COLS == c // BOX_COLS
        )

        return row == r or col == c or same_box

    def refresh(self, game: Game):

        for (row, col), cell in self.cells.items():

            cell.value = game.board.get_cell(row, col)
            cell.notes = game.get_notes(row, col)
            cell.fixed = game.is_fixed(row, col)

            cell.selected = self.selected == (row, col)
            cell.hinted = self.hinted == (row, col)
            cell.highlighted = self.is_related(row, col)

            cell.update()

    def clear_selection(self):

        self.selected = None
        self.hinted = None

