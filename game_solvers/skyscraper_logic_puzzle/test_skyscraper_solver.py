"""Test the tree solver against all of the puzzles in the folder"""
from skyscraper_solver import SKYSCRAPER_PUZZLES_PATH
from skyscraper_solver import read_board, solve_board
import time
from game_solvers.logger import set_log_level, LOG
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    TextColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)
import cProfile
import pstats


set_log_level(LOG, "WARN")

score_count = {
    "solved": 0,
    "failed": 0
}

progress_bar = Progress(
    TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
    BarColumn(),
    MofNCompleteColumn(),
    TextColumn("•"),
    TimeElapsedColumn(),
    TextColumn("•"),
    TimeRemainingColumn(),
)

def main():
    start = time.time()
    unsolved = []
    with progress_bar as p:
        task = p.add_task("Solving...", total=len(list(SKYSCRAPER_PUZZLES_PATH.glob("**/*.csv"))))

        for file_path in SKYSCRAPER_PUZZLES_PATH.glob("**/*.csv"):
            print(file_path)
            board = read_board(file_path)
            solved = solve_board(board)

            if solved:
                score_count["solved"] += 1
            else:
                unsolved.append(board.name)
                score_count["failed"] += 1

            p.advance(task)

    total_tests = sum(score_count.values())
    end = time.time()

    print("Results:")
    print(f"Number of tests ran: {total_tests}")
    print(f"Solved: {score_count["solved"]} ({100 * score_count["solved"] / total_tests :2f}%)")
    print(f"Failed: {score_count["failed"]} ({100 * score_count["failed"] / total_tests :2f}%)")
    print()
    print(f"Tests ran in: {end - start} seconds")
    print()
    if unsolved:
        print("Failures were:")
        for file_name in unsolved:
            print(file_name)
        print()


if __name__ == "__main__":
    cProfile.run('main()', 'profile_output.prof')

    p = pstats.Stats('profile_output.prof')
    p.strip_dirs().sort_stats('cumulative').print_stats(20)