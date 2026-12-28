import numpy as np

from game_solvers.sudoku.display import display_sudoku
from game_solvers.sudoku.readers import get_sudoku_by_difficulty


def solve_sudoku(board: np.ndarray) -> np.ndarray:
    return board


if __name__ == "__main__":
    for puzzle, solution in get_sudoku_by_difficulty("Very Easy"):
        solved = solve_sudoku(puzzle)
        display_sudoku(solved)
