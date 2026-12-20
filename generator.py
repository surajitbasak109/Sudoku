import random

from board import Board, GRID_SIZE, BOX_ROWS, BOX_COLS
from solver import Solver
from difficulty import Difficulty, DifficultyClassifier


DIFFICULTY_CLUES = {
    "easy": (22, 26),
    "medium": (16, 21),
    "hard": (10, 15),
}

DIFFICULTY_RANK = {
    Difficulty.EASY: 0,
    Difficulty.MEDIUM: 1,
    Difficulty.HARD: 2,
}


class Generator:
    @staticmethod
    def generate_solution() -> Board:
        """Generate a randomized, fully solved Sudoku board."""

        def pattern(row: int, col: int) -> int:
            return (
                BOX_COLS * (row % BOX_ROWS)
                + row // BOX_ROWS
                + col
            ) % GRID_SIZE

        def shuffle(values):
            return random.sample(list(values), len(values))

        rows = [
            group * BOX_ROWS + row
            for group in shuffle(range(GRID_SIZE // BOX_ROWS))
            for row in shuffle(range(BOX_ROWS))
        ]

        cols = [
            group * BOX_COLS + col
            for group in shuffle(range(GRID_SIZE // BOX_COLS))
            for col in shuffle(range(BOX_COLS))
        ]

        numbers = shuffle(range(1, GRID_SIZE + 1))

        board = Board()

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                value = numbers[
                    pattern(rows[row], cols[col])
                ]

                board.set_cell(row, col, value)

        return board

    @staticmethod
    def copy_board(board: Board) -> Board:
        """Create an independent copy of a board."""

        copied = Board()

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                copied.set_cell(
                    row,
                    col,
                    board.get_cell(row, col),
                )

        return copied

    @staticmethod
    def count_clues(board: Board) -> int:
        """Count the number of populated cells."""

        return sum(
            1
            for row in range(GRID_SIZE)
            for col in range(GRID_SIZE)
            if board.get_cell(row, col) != 0
        )

    @staticmethod
    def generate_by_clues(
        difficulty: str = "easy",
    ) -> tuple[Board, Board]:
        """Generate a puzzle while preserving a unique solution."""

        requested = Difficulty(difficulty.lower())

        min_clues, max_clues = DIFFICULTY_CLUES[
            requested.value
        ]

        target_clues = random.randint(
            min_clues,
            max_clues,
        )

        solution = Generator.generate_solution()
        puzzle = Generator.copy_board(solution)

        positions = [
            (row, col)
            for row in range(GRID_SIZE)
            for col in range(GRID_SIZE)
        ]

        random.shuffle(positions)

        remaining_clues = GRID_SIZE * GRID_SIZE

        for row, col in positions:
            if remaining_clues <= target_clues:
                break

            original_value = puzzle.get_cell(row, col)

            puzzle.set_cell(row, col, 0)

            candidate = Generator.copy_board(puzzle)

            solution_count = Solver.count_solutions(
                candidate,
                limit=2,
            )

            if solution_count == 1:
                remaining_clues -= 1
            else:
                puzzle.set_cell(
                    row,
                    col,
                    original_value,
                )

        return puzzle, solution

    @staticmethod
    def generate(
        difficulty: str = "easy",
        max_attempts: int = 100,
    ) -> tuple[Board, Board]:
        """
        Generate a puzzle matching the requested difficulty.

        If an exact match cannot be generated, return the
        closest valid puzzle instead of raising RuntimeError.
        """

        requested = Difficulty(difficulty.lower())

        requested_rank = DIFFICULTY_RANK[requested]

        best_puzzle = None
        best_solution = None
        best_score = float("inf")

        min_clues, max_clues = DIFFICULTY_CLUES[
            requested.value
        ]

        preferred_clues = (
            min_clues + max_clues
        ) / 2

        for _ in range(max(1, max_attempts)):
            puzzle, solution = Generator.generate_by_clues(
                requested.value
            )

            actual_difficulty = DifficultyClassifier.classify(
                Generator.copy_board(puzzle)
            )

            actual_rank = DIFFICULTY_RANK[
                actual_difficulty
            ]

            if actual_difficulty == requested:
                return puzzle, solution

            difficulty_distance = abs(
                requested_rank - actual_rank
            )

            clue_distance = abs(
                Generator.count_clues(puzzle)
                - preferred_clues
            )

            score = (
                difficulty_distance * 100
                + clue_distance
            )

            if score < best_score:
                best_score = score
                best_puzzle = puzzle
                best_solution = solution

        # Return the closest valid puzzle.
        # Never raise an error due to exhausted attempts.
        if (
            best_puzzle is not None
            and best_solution is not None
        ):
            return best_puzzle, best_solution

        # Defensive fallback.
        return Generator.generate_by_clues(
            requested.value
        )
