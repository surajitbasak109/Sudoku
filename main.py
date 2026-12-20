from generator import Generator
from solver import Solver
from validator import Validator


def main() -> None:

    puzzle, solution = Generator.generate("easy")

    print("Generated Sudoku Puzzle:")
    puzzle.display()

    print("\nOriginal Solution:")
    solution.display()

    clues = sum(
        value != 0
        for row in puzzle.grid
        for value in row
    )

    print(f"\nRemaining clues: {clues}")
    print(f"Empty cells: {36 - clues}")

    print(
        "Unique solution:",
        Solver.count_solutions(puzzle) == 1
    )

    print(
        "Valid solution:",
        Validator.is_complete(solution)
    )


if __name__ == "__main__":
    main()
