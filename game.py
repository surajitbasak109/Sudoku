from enum import Enum

from board import Board
from generator import Generator
from difficulty import Difficulty, DifficultyClassifier
from validator import Validator


class MoveResult(str, Enum):
    CORRECT = "correct"
    INCORRECT = "incorrect"
    NOTE_ADDED = "note_added"
    NOTE_REMOVED = "note_removed"
    FIXED_CELL = "fixed_cell"
    OCCUPIED_CELL = "occupied_cell"
    INVALID_INPUT = "invalid_input"
    COMPLETED = "completed"


class Game:

    def __init__(self, difficulty: str = "easy"):

        self.difficulty = Difficulty(
            difficulty.strip().lower()
        )

        self.board, self.solution = Generator.generate(
            self.difficulty.value
        )

        self.initial_board = Board()

        self.initial_board.grid = [
            row.copy()
            for row in self.board.grid
        ]

        self.notes: dict[
            tuple[int, int], set[int]
        ] = {}

        self.notes_mode: bool = False
        self.mistakes: int = 0

        self.fixed_cells: set[tuple[int, int]] = {
            (row, col)
            for row in range(self.board.size)
            for col in range(self.board.size)
            if self.board.get_cell(row, col) != 0
        }

    def is_valid_position(
        self,
        row: int,
        col: int,
    ) -> bool:

        return (
            0 <= row < self.board.size
            and 0 <= col < self.board.size
        )

    def is_fixed(self, row: int, col: int) -> bool:
        return (row, col) in self.fixed_cells

    def toggle_notes_mode(self) -> bool:
        self.notes_mode = not self.notes_mode
        return self.notes_mode

    def get_notes(
        self,
        row: int,
        col: int,
    ) -> set[int]:

        return self.notes.get(
            (row, col), set()
        ).copy()

    def toggle_note(
        self,
        row: int,
        col: int,
        value: int,
    ) -> MoveResult:

        if not self.is_valid_position(row, col):
            return MoveResult.INVALID_INPUT

        if not 1 <= value <= self.board.size:
            return MoveResult.INVALID_INPUT

        if self.is_fixed(row, col):
            return MoveResult.FIXED_CELL

        if not self.board.is_empty(row, col):
            return MoveResult.OCCUPIED_CELL

        position = (row, col)

        candidates = self.notes.setdefault(
            position, set()
        )

        if value in candidates:

            candidates.remove(value)

            if not candidates:
                self.notes.pop(position)

            return MoveResult.NOTE_REMOVED

        candidates.add(value)

        return MoveResult.NOTE_ADDED

    def enter_number(
        self,
        row: int,
        col: int,
        value: int,
    ) -> MoveResult:

        if not self.is_valid_position(row, col):
            return MoveResult.INVALID_INPUT

        if not 1 <= value <= self.board.size:
            return MoveResult.INVALID_INPUT

        if self.is_fixed(row, col):
            return MoveResult.FIXED_CELL

        # Notes mode: do not validate Sudoku rules.
        if self.notes_mode:
            return self.toggle_note(row, col, value)

        # Normal mode: validate against the solution.
        correct_value = self.solution.get_cell(
            row, col
        )

        if value != correct_value:

            self.mistakes += 1

            return MoveResult.INCORRECT

        self.board.set_cell(row, col, value)

        # Remove notes from the completed cell.
        self.notes.pop((row, col), None)

        if self.is_complete():
            return MoveResult.COMPLETED

        return MoveResult.CORRECT

    def erase(self, row: int, col: int) -> bool:

        if not self.is_valid_position(row, col):
            return False

        if self.is_fixed(row, col):
            return False

        self.board.set_cell(row, col, 0)

        self.notes.pop((row, col), None)

        return True

    def is_complete(self) -> bool:
        return Validator.is_complete(self.board)

    def get_progress(self) -> tuple[int, int]:

        total = self.board.size ** 2

        filled = sum(
            value != 0
            for row in self.board.grid
            for value in row
        )

        return filled, total

    def reset(self) -> None:

        self.board.grid = [
            row.copy()
            for row in self.initial_board.grid
        ]

        self.notes.clear()

        self.notes_mode = False
        self.mistakes = 0

    def get_hint(
        self,
    ) -> tuple[int, int, int, str] | None:

        naked = DifficultyClassifier.find_naked_single(
            self.board
        )

        if naked is not None:

            row, col, value = naked

            return row, col, value, "Naked Single"

        hidden = DifficultyClassifier.find_hidden_single(
            self.board
        )

        if hidden is not None:

            row, col, value = hidden

            return row, col, value, "Hidden Single"

        # Fallback when basic logical techniques fail.
        for row in range(self.board.size):
            for col in range(self.board.size):

                if self.board.is_empty(row, col):

                    value = self.solution.get_cell(
                        row, col
                    )

                    return row, col, value, "Solution Reveal"

        return None
