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
    row_sets = [set(row) for row in board]
    col_sets = [set(col) for col in board.T]
    box_sets = [set(box.ravel()) for box in sub_grids(board)]
    digits = set(range(1, 10))
    
    options = np.empty(board.shape, dtype=object)
    for row, values in enumerate(board):
        for col, value in enumerate(values):
            if value != 0:
                options[row, col] = {value}

            else:
                box = (row // 3) * 3 + col // 3
                options[row, col] = (
                    digits - row_sets[row] - col_sets[col] - box_sets[box]
                )
            
    return options


def get_subgrid_values(board:np.ndarray, row: int, col: int) -> set:
    sg_row = 3 * (row // 3)
    sg_col = 3 * (col // 3)
    return set(
        board[sg_row: sg_row + 3, sg_col: sg_col + 3].ravel()
    )

def assign_board_value(board: np.ndarray, options: np.ndarray, row: int, col: int, value: int):
    """Assign value to cell in board and remove it from other options"""
    board[row, col] = value
    for option in options[row]:
        option.discard(value)
    for option in options[:, col]:
        option.discard(value)
    
    sg_row = 3 * (row // 3)
    sg_col = 3 * (col // 3)
    for option in options[sg_row:sg_row + 3, sg_col:sg_col + 3].flat:
        option.discard(value)

    # Restore assigned cell
    options[row, col] = {value}

    return board, options

def apply_naked_singles(board: np.ndarray, options: np.ndarray) -> np.ndarray:
    """If any of the options are len() = 1 then assign the value"""
    altered = False
    for j, row in enumerate(options):
        for i, cell_options in enumerate(row):
            if len(cell_options) == 1 and board[j, i] == 0:
                board, options = assign_board_value(board, options, j, i, next(iter(cell_options)))
                altered = True
    return board, options, altered


def apply_hidden_singles(board: np.ndarray, options: np.ndarray) -> np.ndarray:
    altered = False
    # Rows
    for row_idx, row in enumerate(options):
        for value in range(1, 10):
            col_idx = value_in_exactly_one_option(value, row)
            if col_idx is None or board[row_idx, col_idx] != 0:
                continue
            board, options = assign_board_value(board, options, row_idx, col_idx, value)
            altered = True

    #  Cols
    for col_idx, col in enumerate(options.T):
        for value in range(1, 10):
            row_idx = value_in_exactly_one_option(value, col)
            if row_idx is None or board[row_idx, col_idx] != 0:
                continue
            board, options = assign_board_value(board, options, row_idx, col_idx, value)
            altered = True

    # Subgrids
    for sg_idx, subgrid in enumerate(sub_grids(options)):
        flat_options = subgrid.ravel()
        for value in range(1, 10):
            sg_internal_idx = value_in_exactly_one_option(value, flat_options)
            if sg_internal_idx is None:
                continue

            row_idx = (sg_idx // 3) * 3 + sg_internal_idx // 3
            col_idx = (sg_idx % 3) * 3 + sg_internal_idx % 3

            if board[row_idx, col_idx] != 0:
                continue

            board, options = assign_board_value(board, options, row_idx, col_idx, value)
            altered = True
    return board, options, altered


def solve_sudoku(board: np.ndarray) -> np.ndarray:
    altered = False
    option_grid = get_possible_values(board)
    
    while 0 in board:
        board, option_grid, altered = apply_naked_singles(board, option_grid)
        if altered:
            # Allow us to run multiple passes of naked_singles
            continue

        # Hidden Singles
        board, option_grid, altered = apply_hidden_singles(board, option_grid)

        if not altered:
            break

    return board, 0 not in board


def value_in_exactly_one_option(value: int, options: list[set]) -> int | None:
    match = None
    for index, cell_options in enumerate(options):
        if value in cell_options:
            if match is not None:
                # Second time - exit
                return None
            match = index
    return match


if __name__ == "__main__":
    solved_count = 0
    count = 0
    for count, (puzzle, solution) in enumerate(
        get_sudoku_by_difficulty("Very Easy"), start=1
    ):
        solved_board, is_solved = solve_sudoku(puzzle)
        is_correct = is_solved and np.array_equal(solved_board, solution)
        solved_count += 1 if is_correct else 0

        if not is_solved:
            display_sudoku(solved_board, start_board=puzzle, solutions=solution)

        if count % 1000 == 0:
            print(
                f"Tested: {count} cases. Successful: {solved_count}. "
            )
    print(
        f"Finished: {count} cases. Successful: {solved_count}. "
    )
