# polymarket-copy-research

Research on copying / following top-performing Polymarket traders.

## Project structure

- `src/`: Python source code (fetching, analysis, backtests, pipeline)
- `data/raw/`: raw data, snapshots, large JSON/CSV dumps (not committed by default)
- `data/processed/`: processed/intermediate data (not committed by default)
- `outputs/`: final analysis outputs, exported CSVs/plots (optional)
- `scripts/`: convenience shell scripts / one-command entrypoints
- `notebooks/`: exploratory notebooks (if any)

## Key outputs

- `signals_ranked_realized_primary.csv`: primary ranked candidate list by realized PnL, used for manual review.

## Setup

Recommend Python 3.11+ and a virtualenv:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

(TODO: fill in `requirements.txt`.)

## Usage (sketch)

Example commands (to be refined as the code is organized):

```bash
# Fetch leaderboard / winners
python -m src.fetch_leaderboard
python -m src.fetch_biggest_winners

# Build candidate trader sets
python -m src.build_traders_top3000

# Run main analysis / pipeline
python -m src.pipeline
```

Update this section as the automation flow is finalized.
