from board import Board


class Validator:
    @staticmethod
    def get_candidates(
        board: Board,
        row: int,
        col: int,
    ) -> set[int]:

        if not board.is_empty(row, col):
            return set()

        allowed = set(range(1, board.size + 1))

        row_values = set(board.get_row(row))
        col_values = set(board.get_column(col))
        box_values = set(board.get_box(row, col))

        used = row_values | col_values | box_values

        return allowed - used

    @staticmethod
    def is_valid(
        board: Board,
        row: int,
        col: int,
        value: int,
    ) -> bool:

        if not (0 <= row < board.size):
            return False

        if not (0 <= col < board.size):
            return False

        if not (1 <= value <= board.size):
            return False

        return value in Validator.get_candidates(
            board, row, col
        )

    @staticmethod
    def is_complete(board: Board) -> bool:
        expected = set(range(1, board.size + 1))

        for index in range(board.size):
            if set(board.get_row(index)) != expected:
                return False

            if set(board.get_column(index)) != expected:
                return False

        for row in range(board.size):
            for col in range(board.size):
                if set(board.get_box(row, col)) != expected:
                    return False

        return True
