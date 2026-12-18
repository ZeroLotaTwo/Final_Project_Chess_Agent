# Chess Project

## Estimate `FinishedChessAgent` Elo

`estimate_elo.py` plays `FinishedChessAgent` against the Stockfish engine using their
UCI strength-limiting option, then estimates the agent's performance Elo from
the game scores. The agent plays both colors, alternating each game.

### Requirements

- Python 3.10 or newer
- Stockfish 16 or another UCI-compatible Stockfish build
- The Syzygy tablebase files in this project's `tablebase/` directory
- The local opening data downloaded as described below

### Setup on Linux or WSL
Uses a venv envirnment to have local versions
From the repository root:
```bash
cd Chess_Project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install python-chess
sudo apt update
sudo apt install stockfish
git clone --depth 1 https://github.com/lichess-org/chess-openings.git opening_book_data
```

The opening data comes from the
[Lichess chess-openings dataset](https://github.com/lichess-org/chess-openings),
which is released under CC0.

If Stockfish is already installed, you can skip its installation. Check its
location with:

```bash
command -v stockfish
```

### Run

Go into the `Chess_Project` directory then run:

```bash
python estimate_elo.py --engine=/usr/games/stockfish --games="# of games to simulate"
```

### Reading the results

Each game prints the `FinishedChessAgent` score:

- `1.0` means a win
- `0.5` means a draw
- `0.0` means a loss

The summary reports the total score and an Elo estimate relative to the selected
Stockfish strength. A short run or a run of only wins/losses is especially
uncertain; use more games and consider comparing results across multiple runs.
