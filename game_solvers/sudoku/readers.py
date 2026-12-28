from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pandas as pd

from game_solvers.logger import LOG

DEFAULT_SUDOKU_FILE = Path("game_data/sudoku/sudoku-3m.csv")


def load_sudoku_dataset(file_path: Path | None = None) -> pd.DataFrame:
    """Load the Sudoku dataset from a CSV file."""
    if file_path is None:
        file_path = DEFAULT_SUDOKU_FILE
    return pd.read_csv(file_path)


def sudoku_board_from_string(board_str: str) -> np.ndarray:
    """Convert a Sudoku board string to a 9x9 numpy array."""
    board = np.zeros((9, 9), dtype=int)
    for i in range(9):
        for j in range(9):
            board[i, j] = 0 if board_str[i * 9 + j] == "." else int(board_str[i * 9 + j])
    return board


def get_sudoku(id: int) -> np.ndarray:
    """Retrieve a Sudoku puzzle by its ID."""
    # Placeholder implementation, replace with actual file reading logic
    LOG.info(f"Sudoku puzzle with ID {id}")
    dataset = load_sudoku_dataset()
    puzzle = dataset.iloc[id]["puzzle"]
    return sudoku_board_from_string(puzzle)


def get_sudoku_solution(id: int) -> np.ndarray:
    """Retrieve the solution for a Sudoku puzzle by its ID."""
    LOG.info(f"Sudoku solution with ID {id}")
    dataset = load_sudoku_dataset()
    solution = dataset.iloc[id]["solution"]
    return sudoku_board_from_string(solution)


def get_sudoku_by_difficulty(
    difficulty: str,
) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    if difficulty not in ("Very Easy", "Easy", "Medium", "Hard"):
        raise ValueError(f"Invalid difficulty: {difficulty}")

    def matching_boards():
        for chunk in pd.read_csv(
            DEFAULT_SUDOKU_FILE,
            usecols=["puzzle", "solution", "difficulty"],
            dtype={"puzzle": str, "solution": str},
            chunksize=50_000,
        ):
            score = chunk["difficulty"]
            if difficulty == "Very Easy":
                mask = score == 0
            elif difficulty == "Easy":
                mask = (score > 0) & (score <= 3)
            elif difficulty == "Medium":
                mask = (score > 3) & (score <= 6)
            else:
                mask = score > 6

            rows = chunk.loc[mask, ["puzzle", "solution"]]
            for puzzle, solution in rows.itertuples(index=False, name=None):
                yield (
                    sudoku_board_from_string(puzzle),
                    sudoku_board_from_string(solution),
                )

    return matching_boards()
