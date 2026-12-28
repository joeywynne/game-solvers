# Game Solvers

Tools for downloading and solving logic-game puzzles.

## Download the Sudoku dataset

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a local `.env` file from the template:

```bash
cp .env.example .env
```

Add your Kaggle token to `.env` as the value of `KAGGLE_API_TOKEN`. The
downloader loads it automatically; `.env` is excluded from Git. From the
project root, run:

```bash
python downloaders/kaggle_downloader.py
```

The dataset is saved locally in `game_data/sudoku`. To load a CSV from that
folder, use `pandas.read_csv`; inspect the downloaded filenames first. For
example:

```python
import pandas as pd

df = pd.read_csv("game_data/sudoku/<csv-file-name>.csv")
```
