from collections import Counter, defaultdict

import numpy as np

from game_solvers.sudoku.display import display_sudoku, display_sudoku_options
from game_solvers.sudoku.readers import get_sudoku_by_difficulty


class Solver:
    def __init__(self, board: np.ndarray, solution: np.ndarray | None = None):
        self.board = board.copy()
        self.start_board = board
        self.solution = solution
        self.option_grid = get_possible_values(board)

    @property
    def is_complete(self):
        return 0 not in self.board

    @property
    def is_correct(self):
        return np.array_equal(self.board, self.solution)

    def apply_naked_singles(self) -> bool:
        """If any of the options are len() = 1 then assign the value"""
        altered = False
        for j, row in enumerate(self.option_grid):
            for i, cell_options in enumerate(row):
                if len(cell_options) == 1 and self.board[j, i] == 0:
                    self.assign_board_value(j, i, next(iter(cell_options)))
                    altered = True
        return altered

    def assign_board_value(self, row: int, col: int, value: int):
        """Assign value to cell in board and remove it from other options"""
        self.board[row, col] = value
        for option in self.option_grid[row]:
            option.discard(value)
        for option in self.option_grid[:, col]:
            option.discard(value)
        
        sg_row = 3 * (row // 3)
        sg_col = 3 * (col // 3)
        for option in self.option_grid[sg_row:sg_row + 3, sg_col:sg_col + 3].flat:
            option.discard(value)

        # Restore assigned cell
        self.option_grid[row, col] = {value}

    def apply_hidden_singles(self) -> bool:
        # Rows
        for row_idx, row in enumerate(self.option_grid):
            for value, col_idx in find_hidden_singles(row).items():
                if self.board[row_idx, col_idx] == 0:
                    self.assign_board_value(row_idx, col_idx, value)
                    return True

        # Columns
        for col_idx, col in enumerate(self.option_grid.T):
            for value, row_idx in find_hidden_singles(col).items():
                if self.board[row_idx, col_idx] == 0:
                    self.assign_board_value(row_idx, col_idx, value)
                    return True

        # Subgrids
        for sg_idx, subgrid in enumerate(sub_grids(self.option_grid)):
            for value, internal_idx in find_hidden_singles(subgrid).items():
                row_idx = (sg_idx // 3) * 3 + internal_idx // 3
                col_idx = (sg_idx % 3) * 3 + internal_idx % 3

                if self.board[row_idx, col_idx] == 0:
                    self.assign_board_value(row_idx, col_idx, value)
                    return True

        return False


    def apply_naked_pairs(self):
        """If there are 2 pairs in a row/col/subgrid
        then neither value can be in any other cell in the row/col/subgrid
        """
        altered = False
        for row in self.option_grid:
            altered |= self.eliminate_naked_pairs(row)

        for col in self.option_grid.T:
            altered |= self.eliminate_naked_pairs(col)

        for subgrid in sub_grids(self.option_grid):
            altered |= self.eliminate_naked_pairs(subgrid)
        return altered

    def eliminate_naked_pairs(self, options: np.ndarray):
        pairs = defaultdict(list)

        for idx, candidates in enumerate(options.flat):
            if len(candidates) == 2:
                pairs[frozenset(candidates)].append(idx)

        altered = False

        for pair, indices in pairs.items():
            if len(indices) != 2:
                continue
            
            # Remove pair values from all other cells
            for idx, candidates in enumerate(options.flat):
                if idx in indices:
                    continue

                if candidates.intersection(pair):
                    candidates.difference_update(pair)
                    altered = True

        return altered

    def apply_pointing_pairs(self):
        """Includes pointing triples"""
        altered = False
        for sg_idx, subgrid in enumerate(sub_grids(self.option_grid)):
            sg_row = (sg_idx // 3) * 3
            sg_col = (sg_idx % 3) * 3
            
            for value in range(1, 10):
                indices = [
                    idx
                    for idx, candidates in enumerate(subgrid.flat)
                    if value in candidates
                    and self.board[sg_row + idx // 3, sg_col + idx % 3] == 0
                ]

                if len(indices) < 2:
                    continue

                rows = {sg_row + idx // 3 for idx in indices}
                cols = {sg_col + idx % 3 for idx in indices}
                    
                if len(rows) == 1:
                    row = next(iter(rows))

                    for col in range(9):
                        if sg_col <= col < sg_col + 3:
                            continue

                        if value in self.option_grid[row, col]:
                            self.option_grid[row, col].discard(value)
                            altered = True

                if len(cols) == 1:
                    col = next(iter(cols))

                    for row in range(9):
                        if sg_row <= row < sg_row + 3:
                            continue

                        if value in self.option_grid[row, col]:
                            self.option_grid[row, col].discard(value)
                            altered = True
        return altered
    

    def solve_sudoku(self) -> tuple[np.ndarray, bool, bool]:
        altered = False
        
        while not self.is_complete:
            if self.apply_naked_singles():
                continue

            # Hidden Singles
            if self.apply_hidden_singles():
                continue

            if self.apply_naked_pairs():
                continue

            if self.apply_pointing_pairs():
                continue

            if not altered:
                break

        return self.board, self.is_complete, self.is_correct, self.option_grid


def sub_grids(board: np.ndarray) -> list[np.ndarray]:
    """Return a list of all 3x3 sub-grids in the Sudoku board."""
    grids = []
    for i in range(0, 9, 3):
        for j in range(0, 9, 3):
            grids.append(board[i:i+3, j:j+3])
    return grids


def find_hidden_singles(options):
    counts = Counter(
        value
        for cell_options in options.flat
        for value in cell_options
    )

    return {
        value: index
        for index, cell_options in enumerate(options.flat)
        for value in cell_options
        if counts[value] == 1
    }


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
        get_sudoku_by_difficulty("Easy"), start=1
    ):  
        sudoku_solver = Solver(puzzle, solution)
        solved_board, is_solved, is_correct, option_grid = sudoku_solver.solve_sudoku()
        solved_count += 1 if is_correct else 0

        if not is_solved:
            display_sudoku(solved_board, start_board=puzzle, solutions=solution)
            display_sudoku_options(solved_board, option_grid)
            print(option_grid)

        if count % 1000 == 0:
            print(
                f"Tested: {count} cases. Successful: {solved_count}. "
            )
    print(
        f"Finished: {count} cases. Successful: {solved_count}. "
    )
