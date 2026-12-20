import random

from board import Board
from validator import Validator


class Solver:

    @staticmethod
    def find_empty_cell(
        board: Board,
    ) -> tuple[int, int] | None:

        for row in range(board.size):
            for col in range(board.size):
                if board.is_empty(row, col):
                    return row, col

        return None

    @staticmethod
    def solve(
        board: Board,
        randomized: bool = False,
    ) -> bool:

        empty_cell = Solver.find_empty_cell(board)

        if empty_cell is None:
            return Validator.is_complete(board)

        row, col = empty_cell

        candidates = sorted(
            Validator.get_candidates(board, row, col)
        )

        if randomized:
            random.shuffle(candidates)

        for value in candidates:
            board.set_cell(row, col, value)

            if Solver.solve(board, randomized):
                return True

            board.set_cell(row, col, 0)

        return False

    @staticmethod
    def count_solutions(
        board: Board,
        limit: int = 2,
    ) -> int:

        if limit <= 0:
            return 0

        empty_cell = Solver.find_empty_cell(board)

        if empty_cell is None:
            return int(Validator.is_complete(board))

        row, col = empty_cell

        candidates = Validator.get_candidates(
            board, row, col
        )

        count = 0

        for value in sorted(candidates):
            board.set_cell(row, col, value)

            count += Solver.count_solutions(
                board, limit - count
            )

            board.set_cell(row, col, 0)

            if count >= limit:
                break

        return count
