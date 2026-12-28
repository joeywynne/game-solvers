import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes


def _draw_sudoku_board(sudoku_board: np.ndarray) -> Axes:
    _, ax = plt.subplots(figsize=(6, 6))
    ax.matshow(np.ones((9, 9)), cmap="Greys", alpha=0.1)
    for i in range(9):
        for j in range(9):
            print(i, j)
            print(sudoku_board)
            value = sudoku_board[i, j]
            if value != 0:
                ax.text(j, i, str(value), va="center", ha="center")

    ax.set_xticks(np.arange(-0.5, 9, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 9, 1), minor=True)
    ax.grid(which="minor", color="black", linestyle="-", linewidth=2)
    for i in range(0, 10, 3):
        ax.axhline(i - 0.5, color="black", linewidth=5)
        ax.axvline(i - 0.5, color="black", linewidth=5)
    ax.set_xticks([])
    ax.set_yticks([])
    return ax


def display_sudoku(
    sudoku_board: np.ndarray,
    start_board: np.ndarray | None = None,
    solutions: np.ndarray | None = None
) -> None:
    """Display a Sudoku board using matplotlib."""
    ax = _draw_sudoku_board(sudoku_board)
    for i in range(9):
        for j in range(9):
            value = sudoku_board[i, j]
            if value != 0:
                if start_board is not None and start_board[i, j] != 0:
                    # Shade the cell if it was part of the starting board
                    ax.add_patch(plt.Rectangle((j-0.5, i-0.5), 1, 1, color="grey", alpha=0.5))
                if solutions is not None:
                    solution_value = solutions[i, j]
                    shade_colour = "lightgreen" if solution_value == value else "red"
                    ax.add_patch(plt.Rectangle((j-0.5, i-0.5), 1, 1, color=shade_colour, alpha=0.5))
    plt.show()


def display_sudoku_options(
    sudoku_board: np.ndarray,
    option_grid: np.ndarray
) -> None:
    """Display a Sudoku board with possible values for each cell."""
    ax = _draw_sudoku_board(sudoku_board)
    for i in range(9):
        for j in range(9):
            if sudoku_board[i, j] == 0:
                options = option_grid[i, j]
                if options:
                    ax.text(j, i, ",".join(map(str, options)), va="center", ha="center", fontsize=8)
    plt.show()
