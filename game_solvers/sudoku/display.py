import matplotlib.pyplot as plt
import numpy as np


def display_sudoku(
    sudoku_board: np.ndarray,
    start_board: np.ndarray | None = None,
    solutions: np.ndarray | None = None
) -> None:
    """Display a Sudoku board using matplotlib."""
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.matshow(np.ones((9, 9)), cmap="Greys", alpha=0.1)
    for i in range(9):
        for j in range(9):
            value = sudoku_board[i, j]
            if value != 0:
                if start_board and start_board[i, j] != 0:
                    # Shade the cell if it was part of the starting board
                    ax.add_patch(plt.Rectangle((j-0.5, i-0.5), 1, 1, color="lightgrey", alpha=0.5))
                if solutions:
                    solution_value = solutions[i, j]
                    shade_colour = "lightgreen" if solution_value == value else "red"
                    ax.add_patch(plt.Rectangle((j-0.5, i-0.5), 1, 1, color=shade_colour, alpha=0.5))
                ax.text(j, i, str(value), va="center", ha="center")
    ax.set_xticks(np.arange(-0.5, 9, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 9, 1), minor=True)
    ax.grid(which="minor", color="black", linestyle="-", linewidth=2)
    ax.set_xticks([])
    ax.set_yticks([])
    plt.show()
