#!/usr/bin/env python3
"""Shared configuration and constants for the Polymarket copy-trading pipeline.

All thresholds and defaults are centralized here for easy tuning and consistency.
"""

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent

# Time range defaults
DEFAULT_DAYS = 90
VALID_DAYS_PRESETS = [7, 30, 90, 180, 365]

# Skip thresholds - Stage 1 (pre-backtest)
MIN_TRADES_STAGE1 = 20
MAX_OPEN_PNL = -5000.0

# Skip thresholds - Stage 2 (post-backtest)
MAX_DRAWDOWN_PCT = 0.30
MIN_COPIED_TRADES = 10

# Backtest defaults
STARTING_CAPITAL = 1000.0
DEFAULT_COPY_PCT = 5.0
DEFAULT_MAX_ORDER = 50.0
DEFAULT_MAX_MARKET = 100.0
DEFAULT_MAX_TOTAL = 300.0

# Realistic v1 backtest parameters (can be tuned based on further research)
EXEC_LAG_MIN_SEC = 0.3  # bot-level execution lag lower bound (seconds)
EXEC_LAG_MAX_SEC = 2.0  # bot-level execution lag upper bound (seconds)

# Approximate average Polygon (PoS) gas cost per on-chain interaction in USD
GAS_COST_USD_PER_TX = 0.0026

# Estimated one-sided bid-ask spread cost in basis points (1 bp = 0.01%)
SPREAD_BPS = 25.0

# Slippage model parameters
LIQUIDITY_UNIT_USD = 100.0  # reference notional size for slippage scaling
MAX_SLIPPAGE_BPS = 300.0    # if estimated slippage exceeds this, skip the trade
MAX_COPY_FRACTION_OF_ORIGINAL = 0.5  # do not copy more than 50% of leader notional

# Skip CSV schema
SKIP_CSV_COLUMNS = [
    "timestamp",
    "user",
    "label",
    "stage",
    "reason",
    "days",
    "open_pnl",
    "trade_count",
    "copied_trades",
    "max_dd",
    "max_dd_pct",
    "final_pnl",
]


def summary_filename() -> str:
    return "trader_summary.csv"


def skip_filename() -> str:
    return "skipped_traders.csv"


def append_skip_record(filepath: Path, record: dict[str, Any]) -> None:
    """Append a skip record to CSV, creating file with header if needed.

    Args:
        filepath: Path to the skip CSV file
        record: Dictionary with keys matching SKIP_CSV_COLUMNS
    """
    file_exists = filepath.exists()

    with filepath.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SKIP_CSV_COLUMNS, extrasaction="ignore")
        if not file_exists:
            writer.writeheader()

        row = {"timestamp": datetime.now(timezone.utc).isoformat()}
        row.update(record)
        writer.writerow(row)
