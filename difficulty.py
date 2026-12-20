from enum import Enum

from board import Board, BOX_ROWS, BOX_COLS
from validator import Validator


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class DifficultyClassifier:

    @staticmethod
    def find_naked_single(
        board: Board,
    ) -> tuple[int, int, int] | None:

        for row in range(board.size):
            for col in range(board.size):

                candidates = Validator.get_candidates(
                    board, row, col
                )

                if len(candidates) == 1:
                    value = next(iter(candidates))
                    return row, col, value

        return None

    @staticmethod
    def get_units(
        board: Board,
    ) -> list[list[tuple[int, int]]]:

        units: list[list[tuple[int, int]]] = []

        # Row units
        for row in range(board.size):
            units.append([
                (row, col)
                for col in range(board.size)
            ])

        # Column units
        for col in range(board.size):
            units.append([
                (row, col)
                for row in range(board.size)
            ])

        # Box units
        for row in range(0, board.size, BOX_ROWS):
            for col in range(0, board.size, BOX_COLS):

                units.append([
                    (r, c)
                    for r in range(row, row + BOX_ROWS)
                    for c in range(col, col + BOX_COLS)
                ])

        return units

    @staticmethod
    def find_hidden_single(
        board: Board,
    ) -> tuple[int, int, int] | None:

        units = DifficultyClassifier.get_units(board)

        for unit in units:

            positions: dict[
                int, list[tuple[int, int]]
            ] = {}

            for row, col in unit:

                candidates = Validator.get_candidates(
                    board, row, col
                )

                for value in candidates:

                    positions.setdefault(
                        value, []
                    ).append((row, col))

            for value, cells in positions.items():

                if len(cells) == 1:
                    row, col = cells[0]
                    return row, col, value

        return None

    @staticmethod
    def classify(puzzle: Board) -> Difficulty:

        board = Board()

        board.grid = [
            row.copy()
            for row in puzzle.grid
        ]

        used_hidden_single = False

        while not Validator.is_complete(board):

            naked = DifficultyClassifier.find_naked_single(
                board
            )

            if naked is not None:
                row, col, value = naked
                board.set_cell(row, col, value)
                continue

            hidden = DifficultyClassifier.find_hidden_single(
                board
            )

            if hidden is not None:
                row, col, value = hidden
                board.set_cell(row, col, value)

                used_hidden_single = True
                continue

            return Difficulty.HARD

        if used_hidden_single:
            return Difficulty.MEDIUM

        return Difficulty.EASY
