import random

from board import Board
from solver import Solver
from difficulty import Difficulty, DifficultyClassifier


DIFFICULTY_CLUES: dict[str, int] = {
    "easy": 24,
    "medium": 18,
    "hard": 12,
}


class Generator:

    @staticmethod
    def generate_solution() -> Board:
        """Generate a randomized, fully solved Sudoku board."""

        board = Board()

        if not Solver.solve(board, randomized=True):
            raise RuntimeError(
                "Failed to generate a Sudoku solution."
            )

        return board

    @staticmethod
    def generate_by_clues(
        difficulty: str = "easy",
    ) -> tuple[Board, Board]:
        """Generate a uniquely solvable puzzle using a clue target."""

        difficulty = difficulty.strip().lower()

        if difficulty not in DIFFICULTY_CLUES:
            raise ValueError(
                "Difficulty must be easy, medium or hard."
            )

        target_clues = DIFFICULTY_CLUES[difficulty]

        # Generate a complete Sudoku solution.
        solution = Generator.generate_solution()

        # Create an independent copy of the solution.
        puzzle = Board()

        puzzle.grid = [
            row.copy()
            for row in solution.grid
        ]

        # Generate all possible cell coordinates.
        positions = [
            (row, col)
            for row in range(puzzle.size)
            for col in range(puzzle.size)
        ]

        # Randomize the order of clue removal.
        random.shuffle(positions)

        remaining_clues = puzzle.size ** 2

        for row, col in positions:

            if remaining_clues <= target_clues:
                break

            original_value = puzzle.get_cell(row, col)

            # Temporarily remove the clue.
            puzzle.set_cell(row, col, 0)

            # Check whether the puzzle remains uniquely solvable.
            count = Solver.count_solutions(puzzle, limit=2)

            if count == 1:
                remaining_clues -= 1
            else:
                # Restore the clue if uniqueness is lost.
                puzzle.set_cell(row, col, original_value)

        return puzzle, solution

    @staticmethod
    def generate(
        difficulty: str = "easy",
        max_attempts: int = 100,
    ) -> tuple[Board, Board]:
        """Generate a puzzle matching the requested difficulty."""

        requested = Difficulty(
            difficulty.strip().lower()
        )

        if max_attempts < 1:
            raise ValueError(
                "Maximum attempts must be positive."
            )

        for _ in range(max_attempts):

            puzzle, solution = Generator.generate_by_clues(
                requested.value
            )

            actual = DifficultyClassifier.classify(puzzle)

            if actual == requested:
                return puzzle, solution

        raise RuntimeError(
            f"Unable to generate a {requested.value} "
            f"puzzle after {max_attempts} attempts."
        )
