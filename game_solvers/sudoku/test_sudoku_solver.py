"""Benchmark Sudoku puzzles with --limit, --difficulty, and optional --profile PATH."""

import argparse
import cProfile
import pstats
from itertools import islice
from pathlib import Path
from time import perf_counter

from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    TextColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)

from game_solvers.sudoku.readers import get_sudoku_by_difficulty
from game_solvers.sudoku.sudoku_solver import Solver


def main(
    limit: int, difficulty: str, profiler: cProfile.Profile | None = None
) -> None:
    solved = 0
    incomplete = 0
    incorrect = 0
    count = 0
    solve_time = 0.0
    start = perf_counter()

    with Progress(
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        TimeRemainingColumn(),
        auto_refresh=False,
    ) as progress:
        task = progress.add_task("Solving...", total=limit)
        puzzles = get_sudoku_by_difficulty(difficulty)
        for puzzle, solution in islice(puzzles, limit):
            solve_start = perf_counter()
            sudoku_solver = Solver(puzzle, solution)
            if profiler is None:
                _, is_solved, is_correct = sudoku_solver.solve_sudoku()
            else:
                _, is_solved, is_correct = profiler.runcall(sudoku_solver.solve_sudoku)
            solve_time += perf_counter() - solve_start
            count += 1
            if not is_solved:
                incomplete += 1
            elif is_correct:
                solved += 1
            else:
                incorrect += 1
            progress.advance(task)
            if count % 100 == 0:
                progress.refresh()
        progress.update(task, total=count)

    elapsed = perf_counter() - start
    print(f"Tested: {count}. Solved: {solved}. Incomplete: {incomplete}. Incorrect: {incorrect}")
    print(f"Elapsed: {elapsed:.3f}s. Solve time: {solve_time:.3f}s")
    if count:
        print(f"Average solve time: {solve_time / count * 1000:.3f}ms/puzzle")
        if profiler is None:
            print(f"Projected elapsed for 1,000,000 similar puzzles: {elapsed / count * 1_000_000 / 60:.1f} minutes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=1000)
    parser.add_argument(
        "--difficulty",
        choices=("Very Easy", "Easy", "Medium", "Hard"),
        default="Very Easy",
    )
    parser.add_argument(
        "--profile", type=Path,
        help="Save a solver-only cProfile capture (profiling adds timing overhead).",
    )
    args = parser.parse_args()
    if args.limit <= 0:
        parser.error("--limit must be greater than zero")

    if args.profile is None:
        main(args.limit, args.difficulty)
    else:
        print("Profiling enabled; reported timings include profiler overhead.")
        profiler = cProfile.Profile()
        main(args.limit, args.difficulty, profiler)
        profiler.dump_stats(str(args.profile))
        print(f"Profile saved to: {args.profile}")
        pstats.Stats(profiler).strip_dirs().sort_stats("cumulative").print_stats(20)
