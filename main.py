from generator import Generator
from difficulty import DifficultyClassifier
from solver import Solver
from time import perf_counter


def main() -> None:

    for difficulty in ("easy", "medium", "hard"):

        print(f"\n{'=' * 30}")
        print(f"Requested difficulty: {difficulty}")

        start = perf_counter()

        try:
            puzzle, solution = Generator.generate(
                difficulty
            )

        except RuntimeError as error:
            print(error)
            continue

        elapsed = perf_counter() - start

        actual = DifficultyClassifier.classify(puzzle)

        clues = sum(
            value != 0
            for row in puzzle.grid
            for value in row
        )

        print(f"Actual difficulty: {actual.value}")
        print(f"Remaining clues: {clues}")
        print(f"Empty cells: {puzzle.size ** 2 - clues}")
        print(f"Generation time: {elapsed:.4f}s")

        print(
            "Unique solution:",
            Solver.count_solutions(puzzle) == 1
        )

        print("\nPuzzle:")
        puzzle.display()

        print("\nSolution:")
        solution.display()


if __name__ == "__main__":
    main()
