#!/usr/bin/env python3
"""Simple Polymarket copy-trading backtest for a single trader.

Usage (from this directory, with venv activated):

  python copy_backtest.py --user 0x145c5DaD6033A1de0930DC1EC9aE107Fc61f43bC \
      --copy-pct 500 --max-order 50 --max-market 100 --max-total 400

  python copy_backtest.py --user 0xee50a31c3f5a7c77824b12a941a54388a2827ed6 \
      --copy-pct 5 --max-order 50 --max-market 100 --max-total 300

This backtester:
- Pulls the last N days of /trades for the given proxy wallet
- Replays them in time order
- For each trade, computes a simulated copy order based on:
  * copy_pct: % of leader notional to copy (e.g. 500=5x, 5=5%)
  * max_order: per-order USDC cap
  * max_market: per-market total exposure cap
  * max_total: global exposure cap
- Tracks your notional exposure per market & side
- Uses last trade price per market as mark-to-market to compute:
  * equity_timeline (approximate)
  * final PnL
  * max drawdown (peak-to-trough on equity curve)

This is intentionally simple and mark-to-market only; it does not model
fees or on-chain settlement nuances.
"""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

import requests

DATA_API = "https://data-api.polymarket.com"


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


def fetch_trades(user: str, days: int = 90, max_trades: int = 5000) -> List[Trade]:
    since_ts = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp())
    trades: List[Trade] = []
    offset = 0
    limit = 100
    headers = {"User-Agent": "copy-backtest"}

    while offset <= 2900 and len(trades) < max_trades:
        url = f"{DATA_API}/trades?user={user}&limit={limit}&offset={offset}"
        resp = requests.get(url, timeout=10, headers=headers)
        resp.raise_for_status()
        batch = resp.json()
        if not isinstance(batch, list) or not batch:
            break
        for item in batch:
            ts = int(item.get("timestamp", 0))
            if ts < since_ts:
                return trades
            side = (item.get("side") or "").upper()
            size = float(item.get("size", 0) or 0)
            price = float(item.get("price", 0) or 0)
            if size <= 0 or price <= 0:
                continue
            market = item.get("eventSlug") or item.get("slug") or item.get("title") or "?"
            trades.append(Trade(ts=ts, market=market, side=side, size=size, price=price))
        if len(batch) < limit:
            break
        offset += limit

    return trades


def backtest(trades: List[Trade], copy_pct: float, max_order: float, max_market: float, max_total: float, starting_capital: float = 1000.0):
    """Backtest copy strategy with simple mark-to-market equity.

    This models:
    - cash balance
    - position size per market (in shares)
    - equity = cash + sum(position * last_price)
    """
    trades = sorted(trades, key=lambda t: t.ts)

    # position size per market (in shares) and last traded price
    positions: Dict[str, float] = defaultdict(float)
    last_price: Dict[str, float] = {}

    # exposure caps are enforced on notional basis
    market_exposure: Dict[str, float] = defaultdict(float)
    total_exposure = 0.0

    cash = starting_capital
    equity = starting_capital
    peak = starting_capital
    max_dd = 0.0
    equity_timeline = []

    copied = 0
    skipped_cap = 0

    for tr in trades:
        last_price[tr.market] = tr.price

        # compute desired copy notional
        desired = (copy_pct / 100.0) * tr.notional
        order_notional = min(desired, max_order)
        if order_notional <= 0:
            continue

        # cap per market and global (notional exposure)
        if market_exposure[tr.market] + order_notional > max_market:
            skipped_cap += 1
            continue
        if total_exposure + order_notional > max_total:
            skipped_cap += 1
            continue

        order_size = order_notional / tr.price

        # apply copy trade to cash & positions
        if tr.side == "BUY":
            cash -= order_notional
            positions[tr.market] += order_size
            signed_notional = order_notional
        elif tr.side == "SELL":
            cash += order_notional
            positions[tr.market] -= order_size
            signed_notional = -order_notional
        else:
            continue

        market_exposure[tr.market] += signed_notional
        total_exposure += signed_notional
        copied += 1

        # recompute equity as cash + mark-to-market of all positions
        equity = cash + sum(positions[m] * last_price.get(m, 0.0) for m in positions)
        peak = max(peak, equity)
        dd = peak - equity
        max_dd = max(max_dd, dd)
        equity_timeline.append((tr.ts, equity))

    final_pnl = equity - starting_capital

    return {
        "copied_trades": copied,
        "skipped_cap": skipped_cap,
        "final_pnl": final_pnl,
        "max_drawdown": max_dd,
        "equity_timeline": equity_timeline,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True, help="Proxy wallet address (0x...) of leader")
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--copy-pct", type=float, default=5.0, help="Copy percentage of leader notional")
    ap.add_argument("--max-order", type=float, default=50.0, help="Max USDC per copied order")
    ap.add_argument("--max-market", type=float, default=100.0, help="Max USDC exposure per market")
    ap.add_argument("--max-total", type=float, default=300.0, help="Max total USDC exposure")
    args = ap.parse_args()

    print(f"\n=== Copy backtest for {args.user} ===")
    print(f"  window: {args.days}d, copy_pct={args.copy_pct}%, max_order={args.max_order}, max_market={args.max_market}, max_total={args.max_total}")

    trades = fetch_trades(args.user, days=args.days)
    print(f"  fetched trades: {len(trades)}")

    res = backtest(trades, args.copy_pct, args.max_order, args.max_market, args.max_total, starting_capital=1000.0)
    print("\n--- Backtest summary ---")
    print(f"  copied trades: {res['copied_trades']}")
    print(f"  skipped due to caps: {res['skipped_cap']}")
    print(f"  final PnL (approx): {res['final_pnl']:.2f} USDC")
    print(f"  max drawdown (approx): {res['max_drawdown']:.2f} USDC")

    # Save equity timeline for optional plotting/analysis
    out = Path("equity_timeline_" + args.user + ".json")
    out.write_text(str(res["equity_timeline"]), encoding="utf-8")
    print(f"  saved equity timeline to {out}")


if __name__ == "__main__":
    main()
