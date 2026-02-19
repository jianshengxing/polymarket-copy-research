#!/usr/bin/env python
"""Quick Polymarket trader analyzer (data-api.polymarket.com).

Usage:
  source /home/jason/polymarket-weather-bot/.venv/bin/activate
  cd /home/jason/polymarket-copy-research
  python analyze_traders.py
"""
import json
import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

DATA_API = "https://data-api.polymarket.com"


def classify_behaviour(trade_count: int, days_active: int, median_size: float) -> str:
    """Classify trader behaviour pattern.

    - burst_hf: single-day high-frequency small trades
    - inactive: no trades in window
    - sustained: everything else
    """
    if trade_count == 0:
        return "inactive"
    if trade_count >= 3000 and days_active <= 2 and median_size <= 5:
        return "burst_hf"
    return "sustained"


def summarize_positions(user: str) -> dict:
    """Summarize current open positions for a user via /positions.

    Errors are treated as zero exposure to avoid breaking the pipeline.
    """
    url = f"{DATA_API}/positions?user={user}"
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "copy-research-bot"})
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        data = []

    if not isinstance(data, list) or not data:
        return {
            "open_positions_count": 0,
            "open_initial_sum": 0.0,
            "open_current_sum": 0.0,
            "open_cashPnl_sum": 0.0,
            "worst_position_cashPnl": 0.0,
        }

    init_sum = 0.0
    curr_sum = 0.0
    cash_sum = 0.0
    worst = None
    for p in data:
        iv = float(p.get("initialValue", 0) or 0)
        cv = float(p.get("currentValue", 0) or 0)
        cp = float(p.get("cashPnl", 0) or 0)
        init_sum += iv
        curr_sum += cv
        cash_sum += cp
        worst = cp if worst is None else min(worst, cp)

    return {
        "open_positions_count": len(data),
        "open_initial_sum": init_sum,
        "open_current_sum": curr_sum,
        "open_cashPnl_sum": cash_sum,
        "worst_position_cashPnl": worst or 0.0,
    }


@dataclass
class Trade:
    timestamp: int
    usdc_size: float  # notional in USDC (size * price)
    side: str         # 'BUY' or 'SELL'


def fetch_trades(user: str, days: int = 90, max_trades: int = 3000) -> list[Trade]:
    """Fetch recent trades for a user via data-api /trades endpoint.

    NOTE: `user` must be the Polymarket proxy wallet address (0x...), not a
    display username. Username -> proxy mapping has to be resolved separately
    from the frontend/profile APIs.
    """
    since_ts = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp())

    trades: list[Trade] = []
    offset = 0
    limit = 100
    max_offset = 2900  # avoid known 3000 offset cap

    while offset <= max_offset and len(trades) < max_trades:
        url = f"{DATA_API}/trades?user={user}&limit={limit}&offset={offset}"
        resp = requests.get(url, timeout=10, headers={"User-Agent": "copy-research-bot"})
        resp.raise_for_status()
        batch = resp.json()
        if not isinstance(batch, list) or not batch:
            break

        for item in batch:
            ts = int(item.get("timestamp", 0))
            if ts < since_ts:
                # older than window; we can stop early
                return trades
            # trades endpoint exposes `size` (shares) and `price`.
            # We approximate notional as size * price (USDC), which is
            # sufficient for median trade size / volume profiling.
            size = float(item.get("size", 0) or 0)
            price = float(item.get("price", 0) or 0)
            side = (item.get("side") or "").upper()
            notional = size * price
            trades.append(Trade(timestamp=ts, usdc_size=notional, side=side))

        if len(batch) < limit:
            break
        offset += limit

    return trades


def summarize_trades(trades: list[Trade]):
    if not trades:
        return {
            "trade_count": 0,
            "days_active": 0,
            "median_usdc_size": 0.0,
        }

    # group by date (UTC) just to count active days
    daily = {}
    for t in trades:
        day = datetime.fromtimestamp(t.timestamp, tz=timezone.utc).date()
        d = daily.setdefault(day, {"volume": 0.0})
        d["volume"] += t.usdc_size

    # median usdc size
    sizes = sorted(t.usdc_size for t in trades if t.usdc_size > 0)
    if sizes:
        mid = len(sizes) // 2
        if len(sizes) % 2:
            median_size = sizes[mid]
        else:
            median_size = 0.5 * (sizes[mid - 1] + sizes[mid])
    else:
        median_size = 0.0

    return {
        "trade_count": len(trades),
        "days_active": len(daily),
        "median_usdc_size": median_size,
    }

    # median usdc size
    sizes = sorted(t.usdc_size for t in trades if t.usdc_size > 0)
    if sizes:
        mid = len(sizes) // 2
        if len(sizes) % 2:
            median_size = sizes[mid]
        else:
            median_size = 0.5 * (sizes[mid - 1] + sizes[mid])
    else:
        median_size = 0.0

    return {
        "trade_count": len(trades),
        "days_active": len(daily),
        "pnl_sum": pnl_sum,
        "pnl_daily": days_sorted,
        "max_drawdown": max_dd,
        "median_usdc_size": median_size,
    }


def main():
    root = Path(__file__).parent
    traders = json.loads((root / "traders.json").read_text())

    rows = []
    for t in traders:
        label = t["label"]
        user = t["address"]
        print(f"\n=== Analyzing {label} ({user}) ===")
        try:
            trades = fetch_trades(user)
        except Exception as e:  # noqa: BLE001
            print(f"  ! fetch error: {e}")
            continue

        summary = summarize_trades(trades)
        tc = summary["trade_count"]
        da = summary["days_active"]
        med = summary["median_usdc_size"]

        behaviour = classify_behaviour(tc, da, med)
        pos = summarize_positions(user)

        print(f"  trades_90d = {tc}, days_active = {da}")
        print(f"  median_size= {med:,.2f} USDC")
        print(f"  behaviour  = {behaviour}")
        print(f"  open_pos   = {pos['open_positions_count']}, open_cashPnl = {pos['open_cashPnl_sum']:,.2f} USDC")

        row = {
            "label": label,
            "user": user,
            "behaviour_type": behaviour,
            "trades_90d": tc,
            "days_active_90d": da,
            "pnl_90d": 0.0,            # placeholder, equity handled separately
            "max_dd_90d": 0.0,         # placeholder
            "median_usdc_size": med,
        }
        row.update(pos)
        rows.append(row)

    # write CSV summary
    if rows:
        import csv

        out = root / "trader_summary_90d.csv"
        with out.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"\nSummary written to {out}")


if __name__ == "__main__":
    main()
