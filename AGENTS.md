# AGENTS.md

Guide for AI coding agents working in this repository.

## Project Overview

Research project for analyzing and backtesting copy-trading strategies on Polymarket. Fetches trader data via the Polymarket data-api, analyzes trading patterns, and simulates copy-trading performance.

**Tech Stack**: Python 3.11+, requests, standard library (json, csv, argparse, dataclasses, pathlib, datetime)

---

## Build/Lint/Test Commands

### Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Full Automated Analysis

Run the complete pipeline in one command:

```bash
python -m src.auto_analyze

# With custom time window
python -m src.auto_analyze --days 30

# Select specific leaderboard ranks
python -m src.auto_analyze --rank-start 50 --rank-end 200

# With custom skip thresholds
python -m src.auto_analyze --days 30 --max-dd-pct 0.3 --min-trades 20

# With custom backtest parameters
python -m src.auto_analyze --copy-pct 5 --max-order 50 --max-market 100 --max-total 300

# Skip fetching (use existing snapshots)
python -m src.auto_analyze --skip-fetch

# Skip backtests (faster, just analyze)
python -m src.auto_analyze --skip-backtest
```

**Key Parameters:**
| Parameter | Default | Description |
|-----------|---------|-------------|
| `--days` | 90 | Time window for analysis (presets: 7, 30, 90, 180, 365) |
| `--rank-start` | 1 | Start rank (inclusive) for trader selection |
| `--rank-end` | None | End rank (inclusive) for trader selection |
| `--max-dd-pct` | 0.30 | Max drawdown percentage to allow (Stage 2 skip) |
| `--min-trades` | 20 | Min trades required (Stage 1 skip) |
| `--min-copied-trades` | 10 | Min copied trades in backtest (Stage 2 skip) |
| `--min-open-pnl` | -5000 | Min open PnL allowed (Stage 1 skip) |
| `--copy-pct` | auto | Copy percentage of trader's position (e.g., 5 for 5%) |
| `--max-order` | auto | Max USDC per copied order |
| `--max-market` | auto | Max USDC exposure per market |
| `--max-total` | auto | Max total USDC exposure |

**Note**: When `--copy-pct`, `--max-order`, `--max-market`, `--max-total` are all provided, they override the automatic template selection.

**Output Files:**
- `analysis_report.md` - Comprehensive markdown report
- `signals_ranked.csv` - Top copy-trading candidates ranked by score
- `skipped_traders.csv` - Traders skipped due to bad metrics (with reasons)

### Running Modules

All modules are run via `python -m` from the repository root:

```bash
# Fetch data
python -m src.fetch_leaderboard
python -m src.fetch_biggest_winners

# Build trader datasets
python -m src.build_traders_top3000

# Run main pipeline
python -m src.pipeline <command> [options]

# Run individual backtests
python -m src.copy_backtest --user 0xADDRESS --copy-pct 5 --max-order 50
```

### Pipeline Commands

```bash
python -m src.pipeline describe --user 0xADDRESS
python -m src.pipeline backtest-copy --user 0xADDRESS --days 30 --copy-pct 5
python -m src.pipeline rank-sustained --days 30 --max-dd-pct 0.3 --top-n 10
python -m src.pipeline full-scan --days 30  # refresh + rank in one go
python -m src.pipeline refresh-summary
```

### Single-Trader Backtest

```bash
# Basic backtest with skip thresholds
python -m src.copy_backtest --user 0xADDRESS --days 30 --max-dd-pct 0.3 --min-copied-trades 10

# JSON output for programmatic use
python -m src.copy_backtest --user 0xADDRESS --days 30 --json-output
```

### Testing

No formal test framework is configured. To test a module manually:

```bash
python -m src.<module_name>
```

### Linting/Formatting

No linter or formatter is currently configured. Consider using:

```bash
# Optional - if you add these tools
ruff check src/
ruff format src/
```

---

## Project Structure

```
polymarket-copy-research/
├── src/                    # Python source modules
│   ├── pipeline.py         # Main CLI entry point
│   ├── analyze_traders.py  # Trader behavior analysis
│   ├── copy_backtest.py    # Single-trader backtest
│   ├── fetch_*.py          # Data fetching scripts
│   ├── backtest_*.py       # Various backtest implementations
│   └── __init__.py
├── data/
│   ├── raw/                # Raw API snapshots (gitignored)
│   └── processed/          # Intermediate data (gitignored)
├── scripts/                # Shell convenience scripts
├── notebooks/              # Jupyter notebooks (if any)
├── outputs/                # Final analysis outputs
└── README.md
```

---

## Code Style Guidelines

### File Headers

```python
#!/usr/bin/env python3
"""Module docstring with usage examples.

Usage:
    python -m src.module_name --arg value
"""
```

### Imports

Group imports in this order, separated by blank lines:

```python
# Standard library
import argparse
import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

# Third-party
import requests
```

### Type Hints

- Use type hints for function parameters and return values
- For container types, prefer `list[Item]` (Python 3.9+) or `List[Item]` from typing
- Use `Dict[str, float]` for dictionaries with known key/value types

```python
def fetch_trades(user: str, days: int = 90) -> list[Trade]:
    ...

def summarize_positions(user: str) -> dict:
    ...
```

### Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Modules | snake_case | `fetch_leaderboard.py` |
| Functions | snake_case | `fetch_page()`, `run_analyze_traders()` |
| Classes | PascalCase | `Trade`, `TradeAnalyzer` |
| Constants | UPPER_SNAKE_CASE | `DATA_API`, `BASE_URL`, `ROOT` |
| Variables | snake_case | `trades`, `market_exposure`, `final_pnl` |

### Dataclasses

Use `@dataclass` for simple data containers:

```python
@dataclass
class Trade:
    ts: int
    market: str
    side: str
    size: float
    price: float

    @property
    def notional(self) -> float:
        return self.size * self.price
```

### CLI Arguments

Use `argparse` with subparsers for multi-command CLIs:

```python
def main() -> None:
    ap = argparse.ArgumentParser(description="...")
    sub = ap.add_subparsers(dest="cmd", required=True)
    
    p_cmd = sub.add_parser("command", help="...")
    p_cmd.add_argument("--user", required=True)
    p_cmd.set_defaults(func=cmd_function)
    
    args = ap.parse_args()
    args.func(args)
```

### Error Handling

- Handle specific exceptions when possible
- Use `raise_for_status()` for HTTP responses
- For acceptable failures in pipelines, catch broadly and continue:

```python
try:
    resp = requests.get(url, timeout=10, headers={"User-Agent": "bot"})
    resp.raise_for_status()
except requests.RequestException as e:
    print(f"[warn] failed: {e}")
    return []
```

### File I/O

Use `pathlib.Path` for all file operations:

```python
ROOT = Path(__file__).resolve().parent

# Reading
data = json.loads((ROOT / "traders.json").read_text())

# Writing
with (ROOT / "output.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
```

### Constants

Define module-level constants at the top:

```python
DATA_API = "https://data-api.polymarket.com"
BASE_URL = "https://data-api.polymarket.com/v1/leaderboard"
ROOT = Path(__file__).resolve().parent
```

### Comments

- Use English for all comments and docstrings
- Avoid inline comments that merely restate code
- Explain "why" not "what"

### Print Statements

Use informational prefixes for user feedback:

```python
print(f"[info] wrote {len(rows)} rows to {out}")
print(f"[warn] no data fetched")
print(f"[step 1] refreshing trader summary...")
```

---

## Data Files

- `traders.json` - List of trader objects with `label` and `address` fields
- `trader_summary.csv` - Per-trader analysis output (with `window_days` column)
- `skipped_traders.csv` - Record of traders skipped due to bad metrics
- `signals_ranked.csv` - Ranked copy-trading candidates
- `leaderboard_snapshot_*.csv` - Daily leaderboard snapshots
- `equity_timeline_*.json` - Backtest equity curves

### Skip Logic

Traders are skipped in two stages:

**Stage 1 (pre-backtest):**
- Open PnL < -5000 USDC (bad current positions)
- Total trades < 20 (insufficient history)

**Stage 2 (post-backtest):**
- Max drawdown > 30% of capital
- Final PnL < 0 (negative returns)
- Copied trades < 10 (too few signals)

All skipped traders are recorded in `skipped_traders.csv` with:
- `stage`: "stage1" or "stage2"
- `reason`: Specific skip reason(s)
- `days`: Time window used
- All relevant metrics

### Trader Object Format

```json
[
  {"label": "trader_name", "address": "0x..."}
]
```

---

## API Notes

- **Base URL**: `https://data-api.polymarket.com`
- **Endpoints**:
  - `/trades?user=0x...&limit=100&offset=0`
  - `/positions?user=0x...`
  - `/v1/leaderboard?timePeriod=all&orderBy=VOL&limit=20`
- **Rate Limiting**: No explicit limits documented; use reasonable timeouts (10-15s)
- **User-Agent**: Include a descriptive User-Agent header

---

## Important Files

| File | Purpose |
|------|---------|
| `src/config.py` | Shared constants and thresholds |
| `src/pipeline.py` | Main CLI, orchestration |
| `src/analyze_traders.py` | Fetch trades, classify behavior |
| `src/analyze_single_trader.py` | Single trader deep analysis |
| `src/copy_backtest.py` | Single-trader copy simulation |
| `src/filter_candidates.py` | Stage 1 skip logic |
| `src/auto_analyze.py` | Full automated pipeline |
| `src/fetch_leaderboard.py` | Leaderboard snapshots |
| `src/fetch_biggest_winners.py` | Biggest winners snapshots |
| `src/build_traders_top3000.py` | Build trader list from leaderboard |
| `README.md` | Project overview and usage

## Additional Scripts

| File | Purpose |
|------|---------|
| `src/slice_traders.py` | Slice traders into rank ranges |
| `src/run_slices.py` | Run analysis on trader slices |
| `src/backtest_*.py` | Various backtest implementations |
| `src/sync_traders_from_snapshots.py` | Sync traders from snapshots | |
