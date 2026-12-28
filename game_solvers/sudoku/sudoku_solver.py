from time import perf_counter

import numpy as np

from game_solvers.sudoku.display import display_sudoku, display_sudoku_options
from game_solvers.sudoku.readers import get_sudoku_by_difficulty


def sub_grids(board: np.ndarray) -> list[np.ndarray]:
    """Return a list of all 3x3 sub-grids in the Sudoku board."""
    grids = []
    for i in range(0, 9, 3):
        for j in range(0, 9, 3):
            grids.append(board[i:i+3, j:j+3])
    return grids


def get_possible_values(board: np.ndarray) -> np.ndarray:
    options = np.empty(board.shape, dtype=object)
    for index in np.ndindex(options.shape):
        options[index] = []

    for j, row in enumerate(board):
        for i, value in enumerate(row):
            if value != 0:
                options[(j, i)] = {value}
                continue

            impossible_values = get_blocking_values(board, j, i)
            options[(j, i)] = set(range(1, 10)) - impossible_values
    return options


def get_subgrid_values(board:np.ndarray, row: int, col: int) -> set:
    sg_row = 3 * (row // 3)
    sg_col = 3 * (col // 3)
    return set(
        board[sg_row: sg_row + 3, sg_col: sg_col + 3].ravel()
    )


def get_blocking_values(board: np.ndarray, row: int, col: int) -> set[int]:
    """Return a set of values that cannot be placed at the given position."""
    row_vals = set(board[row, :])
    col_vals = set(board[:, col])
    sub_grid_vals = get_subgrid_values(board, row, col)
    return row_vals.union(col_vals).union(sub_grid_vals) - {0}


def one_value_options(board: np.ndarray, options: np.ndarray) -> np.ndarray:
    altered = False
    for j, row in enumerate(options):
        for i, cell_options in enumerate(row):
            if len(cell_options) == 1 and board[j, i] == 0:
                board[j, i] = next(iter(cell_options))
                altered = True
    return board, altered


def solve_sudoku(board: np.ndarray) -> np.ndarray:
    while 0 in board:
        altered = False
        option_grid = get_possible_values(board)

        # If any of the options are len() = 1 then assign the value
        board, altered = one_value_options(board, option_grid)
        if altered:
            continue

        # If a value only exists in one cell of the row/col/subgrid
        # Rows
        for row_idx, row in enumerate(option_grid):
            for value in range(1, 10):
                col_idx = value_in_exactly_one_option(value, row)
                if col_idx is None or board[row_idx, col_idx] != 0:
                    continue
                board[row_idx, col_idx] = value
                altered = True

        #  Cols
        for col_idx, col in enumerate(option_grid.T):
            for value in range(1, 10):
                row_idx = value_in_exactly_one_option(value, col)
                if row_idx is None or board[row_idx, col_idx] != 0:
                    continue
                board[row_idx, col_idx] = value
                altered = True

        # Subgrids
        for sg_idx, subgrid in enumerate(sub_grids(option_grid)):
            for value in range(1, 10):
                sg_internal_idx = value_in_exactly_one_option(value, subgrid)
                # Subgrids
        for sg_idx, subgrid in enumerate(sub_grids(option_grid)):
            for value in range(1, 10):
                sg_internal_idx = value_in_exactly_one_option(value, subgrid.ravel())
                if sg_internal_idx is None:
                    continue

                row_idx = (sg_idx // 3) * 3 + sg_internal_idx // 3
                col_idx = (sg_idx % 3) * 3 + sg_internal_idx % 3

                if board[row_idx, col_idx] != 0:
                    continue

                board[row_idx, col_idx] = value
                altered = True

        if not altered:
            # We have not found a solution
            break
    return board, 0 not in board


def value_in_exactly_one_option(value: int, options: list[set]) -> int | None:
    value_in_options = [value in o for o in options]
    if sum(value_in_options) == 1:
        return value_in_options.index(True)

if __name__ == "__main__":
    solved_count = 0
    count = 0
    total_solve_time = 0.0
    run_start = perf_counter()
    for count, (puzzle, solution) in enumerate(
        get_sudoku_by_difficulty("Very Easy"), start=1
    ):
        solve_start = perf_counter()
        solved_board, is_solved = solve_sudoku(puzzle)
        total_solve_time += perf_counter() - solve_start
        is_correct = is_solved and np.array_equal(solved_board, solution)
        solved_count += 1 if is_correct else 0

        if count % 1000 == 0:
            print(
                f"Tested: {count} cases. Successful: {solved_count}. "
                f"Solve time: {total_solve_time:.3f}s. "
                f"Average: {total_solve_time / count * 1000:.3f}ms/puzzle"
            )

    elapsed = perf_counter() - run_start
    print(
        f"Finished: {count} cases. Successful: {solved_count}. "
        f"Elapsed: {elapsed:.3f}s. Solve time: {total_solve_time:.3f}s"
    )
    if count:
        print(f"Average solve time: {total_solve_time / count * 1000:.3f}ms/puzzle")
