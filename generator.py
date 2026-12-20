import random

from board import Board
from solver import Solver


DIFFICULTY_CLUES: dict[str, int] = {
    "easy": 24,
    "medium": 18,
    "hard": 12,
}


class Generator:

    @staticmethod
    def generate_solution() -> Board:
        board = Board()

        if not Solver.solve(board, randomized=True):
            raise RuntimeError(
                "Failed to generate a Sudoku solution."
            )

        return board

    @staticmethod
    def generate(
        difficulty: str = "easy",
    ) -> tuple[Board, Board]:

        difficulty = difficulty.strip().lower()

        if difficulty not in DIFFICULTY_CLUES:
            raise ValueError(
                "Difficulty must be easy, medium or hard."
            )

        target_clues = DIFFICULTY_CLUES[difficulty]

        solution = Generator.generate_solution()

        puzzle = Board()

        # Copy the solution without sharing row references.
        puzzle.grid = [
            row.copy()
            for row in solution.grid
        ]

        positions = [
            (row, col)
            for row in range(puzzle.size)
            for col in range(puzzle.size)
        ]

        random.shuffle(positions)

        remaining_clues = puzzle.size ** 2

        for row, col in positions:

            if remaining_clues <= target_clues:
                break

            original_value = puzzle.get_cell(row, col)

            # Remove a number.
            puzzle.set_cell(row, col, 0)

            # Verify uniqueness.
            count = Solver.count_solutions(puzzle)

            if count == 1:
                remaining_clues -= 1
            else:
                # Restore the number.
                puzzle.set_cell(
                    row, col, original_value
                )

        return puzzle, solution
