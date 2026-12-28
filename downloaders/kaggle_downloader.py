from pathlib import Path

import kagglehub
from dotenv import load_dotenv

DATASET_HANDLE = "radcliffe/3-million-sudoku-puzzles-with-ratings"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")
DATASET_DIR = PROJECT_ROOT / "game_data" / "sudoku"


def download_dataset() -> Path:
    """Download the latest Sudoku dataset into the project's local data folder."""
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    path = kagglehub.dataset_download(DATASET_HANDLE, output_dir=str(DATASET_DIR))
    return Path(path)


if __name__ == "__main__":
    print(f"Path to dataset files: {download_dataset()}")
