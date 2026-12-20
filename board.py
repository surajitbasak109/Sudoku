GRID_SIZE = 6
BOX_ROWS = 2
BOX_COLS = 3


class Board:
    def __init__(self):
        self.size = GRID_SIZE
        self.grid: list[list[int]] = [
            [0 for _ in range(self.size)]
            for _ in range(self.size)
        ]

    def get_cell(self, row: int, col: int) -> int:
        return self.grid[row][col]

    def set_cell(self, row: int, col: int, value: int) -> None:
        self.grid[row][col] = value

    def is_empty(self, row: int, col: int) -> bool:
        return self.get_cell(row, col) == 0

    def get_row(self, row: int) -> list[int]:
        return self.grid[row].copy()

    def get_column(self, col: int) -> list[int]:
        return [
            self.grid[row][col]
            for row in range(self.size)
        ]

    def get_box(self, row: int, col: int) -> list[int]:
        start_row = (row // BOX_ROWS) * BOX_ROWS
        start_col = (col // BOX_COLS) * BOX_COLS

        values: list[int] = []

        for r in range(start_row, start_row + BOX_ROWS):
            for c in range(start_col, start_col + BOX_COLS):
                values.append(self.grid[r][c])

        return values

    def display(self) -> None:
        for row in self.grid:
            print(" ".join(str(value) for value in row))
