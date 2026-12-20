
from PySide6.QtCore import Qt, QRectF, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QWidget,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QPushButton,
    QLabel,
    QProgressBar,
    QMessageBox,
    QInputDialog,
    QFrame,
)

from board import GRID_SIZE, BOX_ROWS, BOX_COLS
from game import Game, MoveResult


# ==========================================
# Sudoku Cell
# ==========================================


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

        self.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.row, self.col)

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        rect = self.rect()

        # Alternating box backgrounds.
        box_index = (
            self.row // BOX_ROWS
            + self.col // BOX_COLS
        )

        background = (
            "#D5E8F7"
            if box_index % 2 == 0
            else "#EDF5FC"
        )

        if self.highlighted:
            background = "#BFDDF2"

        if self.hinted:
            background = "#C8EACF"

        if self.selected:
            background = "#85BCE5"

        painter.fillRect(
            rect, QColor(background)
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
            QColor(
                "#243B53" if self.fixed else "#1565C0"
            )
        )

        painter.drawText(
            self.rect(),
            Qt.AlignmentFlag.AlignCenter,
            str(self.value),
        )

    def draw_notes(self, painter: QPainter):

        painter.setFont(QFont("Segoe UI", 11))
        painter.setPen(QColor("#52758A"))

        note_width = self.width() / 3
        note_height = self.height() / 2

        for value in sorted(self.notes):

            note_row = (value - 1) // 3
            note_col = (value - 1) % 3

            rect = QRectF(
                note_col * note_width,
                note_row * note_height,
                note_width,
                note_height,
            )

            painter.drawText(
                rect,
                Qt.AlignmentFlag.AlignCenter,
                str(value),
            )

    def draw_borders(self, painter: QPainter):

        width = self.width() - 1
        height = self.height() - 1

        painter.setPen(
            QPen(QColor("#A5BFD2"), 1)
        )

        painter.drawRect(0, 0, width, height)

        painter.setPen(
            QPen(QColor("#456A85"), 3)
        )

        if self.row % BOX_ROWS == 0:
            painter.drawLine(0, 0, width, 0)

        if self.col % BOX_COLS == 0:
            painter.drawLine(0, 0, 0, height)

        if (self.row + 1) % BOX_ROWS == 0:
            painter.drawLine(
                0, height, width, height
            )

        if (self.col + 1) % BOX_COLS == 0:
            painter.drawLine(
                width, 0, width, height
            )


# ==========================================
# Main Sudoku Window
# ==========================================


class SudokuWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sudoku")
        self.setMinimumSize(850, 720)

        self.game = Game("easy")

        self.selected_cell: tuple[int, int] | None = None
        self.hint_cell: tuple[int, int] | None = None

        self.cells: dict[
            tuple[int, int], SudokuCell
        ] = {}

        self.build_ui()
        self.refresh_board()

    # ======================================
    # UI Construction
    # ======================================

    def build_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Sudoku")
        title.setObjectName("pageTitle")

        layout.addWidget(title)

        layout.addLayout(
            self.create_statistics()
        )

        content = QHBoxLayout()
        content.setSpacing(24)

        left_panel = QVBoxLayout()
        left_panel.setSpacing(12)

        left_panel.addWidget(
            self.create_board(),
            alignment=Qt.AlignmentFlag.AlignHCenter,
        )

        left_panel.addLayout(
            self.create_number_buttons()
        )

        left_panel.addLayout(
            self.create_action_buttons()
        )

        content.addLayout(left_panel)

        content.addWidget(
            self.create_sidebar(), 1
        )

        layout.addLayout(content)

        layout.addLayout(
            self.create_footer()
        )

        self.status_label = QLabel(
            "Select an empty cell to begin."
        )

        self.status_label.setObjectName("statusLabel")
        self.status_label.setWordWrap(True)

        layout.addWidget(self.status_label)

    def create_statistics(self) -> QHBoxLayout:

        layout = QHBoxLayout()

        self.difficulty_label = QLabel()
        self.mistakes_label = QLabel()

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(
            0, GRID_SIZE ** 2
        )

        self.progress_bar.setFormat(
            "Progress: %p%"
        )

        layout.addWidget(self.difficulty_label)
        layout.addWidget(self.mistakes_label)
        layout.addWidget(self.progress_bar, 1)

        return layout

    def create_board(self) -> QWidget:

        board_widget = QWidget()

        layout = QGridLayout(board_widget)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):

                cell = SudokuCell(row, col)

                cell.clicked.connect(
                    self.select_cell
                )

                self.cells[(row, col)] = cell

                layout.addWidget(cell, row, col)

        return board_widget

    def create_number_buttons(self) -> QHBoxLayout:

        layout = QHBoxLayout()

        for value in range(1, GRID_SIZE + 1):

            button = QPushButton(str(value))

            button.setObjectName("numberButton")
            button.setMinimumHeight(48)

            button.clicked.connect(
                lambda checked=False, n=value:
                self.enter_number(n)
            )

            layout.addWidget(button)

        return layout

    def create_action_buttons(self) -> QHBoxLayout:

        layout = QHBoxLayout()

        self.notes_button = QPushButton("Notes OFF")
        self.notes_button.setCheckable(True)

        self.notes_button.clicked.connect(
            self.toggle_notes
        )

        erase_button = QPushButton("Erase")
        erase_button.clicked.connect(
            self.erase_selected
        )

        hint_button = QPushButton("Hint")
        hint_button.clicked.connect(
            self.show_hint
        )

        layout.addWidget(self.notes_button)
        layout.addWidget(erase_button)
        layout.addWidget(hint_button)

        return layout

    def create_sidebar(self) -> QWidget:

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setMinimumWidth(230)

        layout = QVBoxLayout(sidebar)
        layout.setSpacing(14)

        title = QLabel("Solving Guide")
        title.setObjectName("sectionTitle")

        layout.addWidget(title)

        instructions = QLabel(
            "1. Scan the board from top-left "
            "to bottom-right.\n\n"
            "2. Select an empty cell.\n\n"
            "3. Eliminate numbers already present "
            "in its row, column and box.\n\n"
            "4. If only one candidate remains, "
            "place that number and restart.\n\n"
            "5. If multiple candidates remain, "
            "continue scanning."
        )

        instructions.setWordWrap(True)

        layout.addWidget(instructions)

        hint_title = QLabel("Current Hint")
        hint_title.setObjectName("sectionTitle")

        layout.addWidget(hint_title)

        self.hint_label = QLabel(
            "Press Hint for logical guidance."
        )

        self.hint_label.setWordWrap(True)
        self.hint_label.setObjectName("hintLabel")

        layout.addWidget(self.hint_label)

        layout.addStretch()

        return sidebar

    def create_footer(self) -> QHBoxLayout:

        layout = QHBoxLayout()

        new_button = QPushButton("New Game")
        new_button.setObjectName("primaryButton")

        new_button.clicked.connect(
            self.new_game
        )

        reset_button = QPushButton("Reset Puzzle")

        reset_button.clicked.connect(
            self.reset_game
        )

        layout.addWidget(new_button)
        layout.addWidget(reset_button)

        return layout

    # ======================================
    # Board Rendering
    # ======================================

    def refresh_board(self):

        for (row, col), cell in self.cells.items():

            cell.value = self.game.board.get_cell(
                row, col
            )

            cell.notes = self.game.get_notes(
                row, col
            )

            cell.fixed = self.game.is_fixed(
                row, col
            )

            cell.selected = (
                self.selected_cell == (row, col)
            )

            cell.hinted = (
                self.hint_cell == (row, col)
            )

            cell.highlighted = False

            if self.selected_cell is not None:

                selected_row, selected_col = (
                    self.selected_cell
                )

                same_row = row == selected_row
                same_col = col == selected_col

                same_box = (
                    row // BOX_ROWS
                    == selected_row // BOX_ROWS
                    and col // BOX_COLS
                    == selected_col // BOX_COLS
                )

                cell.highlighted = (
                    same_row or same_col or same_box
                )

            cell.update()

        self.refresh_statistics()

    def refresh_statistics(self):

        self.difficulty_label.setText(
            f"Difficulty: "
            f"{self.game.difficulty.value.title()}"
        )

        self.mistakes_label.setText(
            f"Mistakes: {self.game.mistakes}"
        )

        filled, total = self.game.get_progress()

        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(filled)

        self.notes_button.setChecked(
            self.game.notes_mode
        )

        self.notes_button.setText(
            "Notes ON"
            if self.game.notes_mode
            else "Notes OFF"
        )

    # ======================================
    # Game Actions
    # ======================================

    def select_cell(self, row: int, col: int):

        self.selected_cell = (row, col)

        self.refresh_board()

        self.status_label.setText(
            f"Selected: Row {row + 1}, "
            f"Column {col + 1}"
        )

        self.setFocus()

    def enter_number(self, value: int):

        if self.game.is_complete():
            return

        if self.selected_cell is None:

            self.status_label.setText(
                "Select a cell first."
            )

            return

        row, col = self.selected_cell

        result = self.game.enter_number(
            row, col, value
        )

        messages = {
            MoveResult.CORRECT:
                "Correct number!",

            MoveResult.INCORRECT:
                "Incorrect number. Try again.",

            MoveResult.NOTE_ADDED:
                f"Note {value} added.",

            MoveResult.NOTE_REMOVED:
                f"Note {value} removed.",

            MoveResult.FIXED_CELL:
                "Original clues cannot be modified.",

            MoveResult.OCCUPIED_CELL:
                "Erase the value before adding notes.",

            MoveResult.INVALID_INPUT:
                "Invalid input.",

            MoveResult.COMPLETED:
                "Puzzle completed!",
        }

        self.status_label.setText(
            messages.get(result, "")
        )

        if result in (
            MoveResult.CORRECT,
            MoveResult.COMPLETED,
        ):

            self.hint_cell = None

            self.hint_label.setText(
                "Press Hint for logical guidance."
            )

        self.refresh_board()

        if result == MoveResult.COMPLETED:
            self.show_completion_dialog()

        self.setFocus()

    def toggle_notes(self):

        enabled = self.game.toggle_notes_mode()

        self.status_label.setText(
            "Notes mode enabled."
            if enabled
            else "Notes mode disabled."
        )

        self.refresh_statistics()
        self.setFocus()

    def erase_selected(self):

        if self.game.is_complete():
            return

        if self.selected_cell is None:
            return

        row, col = self.selected_cell

        if self.game.erase(row, col):

            self.hint_cell = None

            self.hint_label.setText(
                "Press Hint for logical guidance."
            )

            self.status_label.setText(
                "Cell cleared."
            )

        else:

            self.status_label.setText(
                "Original clues cannot be erased."
            )

        self.refresh_board()
        self.setFocus()

    def show_hint(self):

        hint = self.game.get_hint()

        if hint is None:

            self.hint_label.setText(
                "No empty cells remaining."
            )

            return

        row, col, value, technique = hint

        self.hint_cell = (row, col)
        self.selected_cell = (row, col)

        if technique == "Naked Single":

            explanation = (
                f"Row {row + 1}, Column {col + 1} "
                f"has only one possible candidate: "
                f"{value}."
            )

        elif technique == "Hidden Single":

            explanation = (
                f"Number {value} can occupy only "
                f"Row {row + 1}, Column {col + 1} "
                f"within one of its units."
            )

        else:

            explanation = (
                "Basic logical techniques are "
                "insufficient.\n\n"
                f"The solution for Row {row + 1}, "
                f"Column {col + 1} is {value}."
            )

        self.hint_label.setText(
            f"{technique}\n\n{explanation}"
        )

        self.refresh_board()
        self.setFocus()

    def new_game(self):

        difficulty, accepted = QInputDialog.getItem(
            self,
            "New Game",
            "Select difficulty:",
            ["Easy", "Medium", "Hard"],
            0,
            False,
        )

        if not accepted:
            return

        try:

            new_game = Game(difficulty.lower())

        except RuntimeError as error:

            QMessageBox.warning(
                self,
                "Generation Failed",
                str(error),
            )

            return

        self.game = new_game

        self.selected_cell = None
        self.hint_cell = None

        self.hint_label.setText(
            "Press Hint for logical guidance."
        )

        self.status_label.setText(
            f"New {difficulty.lower()} game started."
        )

        self.refresh_board()
        self.setFocus()

    def reset_game(self):

        answer = QMessageBox.question(
            self,
            "Reset Puzzle",
            "Reset your progress and mistakes?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.game.reset()

        self.selected_cell = None
        self.hint_cell = None

        self.hint_label.setText(
            "Press Hint for logical guidance."
        )

        self.status_label.setText(
            "Puzzle reset successfully."
        )

        self.refresh_board()
        self.setFocus()

    def show_completion_dialog(self):

        QMessageBox.information(
            self,
            "Congratulations!",
            "You solved the Sudoku puzzle!\n\n"
            f"Difficulty: "
            f"{self.game.difficulty.value.title()}\n"
            f"Mistakes: {self.game.mistakes}",
        )

    # ======================================
    # Keyboard Input
    # ======================================

    def keyPressEvent(self, event):

        key = event.key()
        text = event.text()

        if text in ("1", "2", "3", "4", "5", "6"):

            self.enter_number(int(text))
            return

        if key in (
            Qt.Key.Key_Backspace,
            Qt.Key.Key_Delete,
        ):

            self.erase_selected()
            return

        if key == Qt.Key.Key_N:

            self.toggle_notes()
            return

        if key == Qt.Key.Key_H:

            self.show_hint()
            return

        directions = {
            Qt.Key.Key_Up: (-1, 0),
            Qt.Key.Key_Down: (1, 0),
            Qt.Key.Key_Left: (0, -1),
            Qt.Key.Key_Right: (0, 1),
        }

        if key in directions:

            if self.selected_cell is None:

                self.select_cell(0, 0)
                return

            row, col = self.selected_cell

            delta_row, delta_col = directions[key]

            row = max(
                0,
                min(GRID_SIZE - 1, row + delta_row),
            )

            col = max(
                0,
                min(GRID_SIZE - 1, col + delta_col),
            )

            self.select_cell(row, col)
            return

        super().keyPressEvent(event)

