
from PySide6.QtCore import Qt
from PySide6.QtGui import QShortcut, QKeySequence
from PySide6.QtWidgets import (
    QWidget,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QInputDialog,
)

from board import GRID_SIZE
from game import Game, MoveResult

from .board import SudokuBoard
from .components import (
    StatisticsPanel,
    NumberPad,
    GameControls,
    GameFooter,
    HintSidebar,
)


class SudokuWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sudoku")
        self.setMinimumSize(850, 720)

        self.game = Game("easy")

        self.create_components()
        self.build_layout()
        self.connect_signals()
        self.register_shortcuts()
        self.refresh()

    # ======================================
    # Component initialization
    # ======================================

    def create_components(self) -> None:

        self.board = SudokuBoard()
        self.statistics = StatisticsPanel()
        self.number_pad = NumberPad(GRID_SIZE)
        self.controls = GameControls()
        self.sidebar = HintSidebar()
        self.footer = GameFooter()

        self.status_label = QLabel(
            "Select an empty cell to begin."
        )

        self.status_label.setObjectName("statusLabel")
        self.status_label.setWordWrap(True)

    # ======================================
    # Layout composition
    # ======================================

    def build_layout(self) -> None:

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Sudoku")
        title.setObjectName("pageTitle")

        layout.addWidget(title)
        layout.addWidget(self.statistics)

        content = QHBoxLayout()
        content.setSpacing(24)

        left = QVBoxLayout()
        left.setSpacing(12)

        left.addWidget(
            self.board,
            alignment=Qt.AlignmentFlag.AlignHCenter,
        )

        left.addWidget(self.number_pad)
        left.addWidget(self.controls)

        content.addLayout(left)
        content.addWidget(self.sidebar, 1)

        layout.addLayout(content)
        layout.addWidget(self.footer)
        layout.addWidget(self.status_label)

    # ======================================
    # Signal connections
    # ======================================

    def connect_signals(self) -> None:

        self.board.cell_selected.connect(
            self.select_cell
        )

        self.number_pad.number_selected.connect(
            self.enter_number
        )

        self.controls.notes_requested.connect(
            self.toggle_notes
        )

        self.controls.erase_requested.connect(
            self.erase
        )

        self.controls.hint_requested.connect(
            self.show_hint
        )

        self.footer.new_game_requested.connect(
            self.new_game
        )

        self.footer.reset_requested.connect(
            self.reset
        )

    # ======================================
    # State synchronization
    # ======================================

    def refresh(self) -> None:

        self.board.refresh(self.game)

        filled, total = self.game.get_progress()

        self.statistics.update_statistics(
            difficulty=self.game.difficulty.value,
            mistakes=self.game.mistakes,
            filled=filled,
            total=total,
        )

        self.controls.set_notes_mode(
            self.game.notes_mode
        )

    def set_status(self, message: str) -> None:
        self.status_label.setText(message)

    def select_cell(self, row: int, col: int) -> None:

        self.set_status(
            f"Row {row + 1}, Column {col + 1}"
        )

        self.refresh()

    def clear_hint(self) -> None:

        self.board.hinted = None
        self.sidebar.clear_hint()

    def clear_selection(self) -> None:

        self.board.clear_selection()
        self.clear_hint()

    # ======================================
    # Game actions
    # ======================================

    def enter_number(self, value: int) -> None:

        if self.game.is_complete():
            return

        if self.board.selected is None:
            self.set_status("Select a cell first.")
            return

        row, col = self.board.selected

        result = self.game.enter_number(
            row, col, value
        )

        self.handle_move_result(result, value)

        self.refresh()

        if result == MoveResult.COMPLETED:
            self.show_completion()

    def handle_move_result(
        self,
        result: MoveResult,
        value: int,
    ) -> None:

        messages = {
            MoveResult.CORRECT:
                "Correct number!",

            MoveResult.INCORRECT:
                "Incorrect. Try again.",

            MoveResult.NOTE_ADDED:
                f"Note {value} added.",

            MoveResult.NOTE_REMOVED:
                f"Note {value} removed.",

            MoveResult.FIXED_CELL:
                "Cannot modify original clues.",

            MoveResult.OCCUPIED_CELL:
                "Erase the value first.",

            MoveResult.INVALID_INPUT:
                "Invalid input.",

            MoveResult.COMPLETED:
                "Puzzle completed!",
        }

        self.set_status(messages[result])

        if result in (
            MoveResult.CORRECT,
            MoveResult.COMPLETED,
        ):
            self.clear_hint()

    def toggle_notes(self) -> None:

        enabled = self.game.toggle_notes_mode()

        self.set_status(
            "Notes enabled."
            if enabled
            else "Notes disabled."
        )

        self.refresh()

    def erase(self) -> None:

        if self.game.is_complete():
            return

        if self.board.selected is None:
            return

        row, col = self.board.selected

        if self.game.erase(row, col):

            self.clear_hint()
            self.set_status("Cell cleared.")

        else:

            self.set_status(
                "Cannot erase original clues."
            )

        self.refresh()

    # ======================================
    # Hint handling
    # ======================================

    def show_hint(self) -> None:

        hint = self.game.get_hint()

        if hint is None:
            self.sidebar.set_hint("Puzzle is complete.")
            return

        row, col, value, technique = hint

        self.board.hinted = (row, col)
        self.board.select(row, col)

        position = f"Row {row + 1}, Column {col + 1}"

        explanations = {
            "Naked Single":
                f"{position} has only one candidate: "
                f"{value}.",

            "Hidden Single":
                f"Number {value} can only occupy "
                f"{position} within one of its units.",

            "Solution Reveal":
                f"The solution for {position} is {value}.",
        }

        explanation = explanations.get(
            technique,
            f"Place {value} at {position}.",
        )

        self.sidebar.set_hint(
            f"{technique}\n\n{explanation}"
        )

        self.refresh()

    # ======================================
    # Game lifecycle
    # ======================================

    def new_game(self) -> None:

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

        self.clear_selection()

        self.set_status(
            f"New {difficulty.lower()} game started."
        )

        self.refresh()

    def reset(self) -> None:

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
        self.clear_selection()
        self.set_status("Puzzle reset.")

        self.refresh()

    def show_completion(self) -> None:

        QMessageBox.information(
            self,
            "Congratulations!",
            "You solved the Sudoku puzzle!\n\n"
            f"Difficulty: "
            f"{self.game.difficulty.value.title()}\n"
            f"Mistakes: {self.game.mistakes}",
        )

    # ======================================
    # Keyboard shortcuts
    # ======================================

    def register_shortcuts(self) -> None:

        shortcuts = {
            "N": self.toggle_notes,
            "H": self.show_hint,
            "Backspace": self.erase,
            "Delete": self.erase,
            "Up": lambda: self.board.navigate(-1, 0),
            "Down": lambda: self.board.navigate(1, 0),
            "Left": lambda: self.board.navigate(0, -1),
            "Right": lambda: self.board.navigate(0, 1),
        }

        for number in range(1, GRID_SIZE + 1):

            shortcuts[str(number)] = (
                lambda n=number: self.enter_number(n)
            )

        self.shortcuts = []

        for key, callback in shortcuts.items():

            shortcut = QShortcut(
                QKeySequence(key), self
            )

            shortcut.activated.connect(callback)

            self.shortcuts.append(shortcut)

