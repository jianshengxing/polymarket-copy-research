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
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import sqrt
from pathlib import Path
from typing import Dict, List

import random
import requests

from src.config import (
    DEFAULT_DAYS,
    MAX_DRAWDOWN_PCT,
    MIN_COPIED_TRADES,
    STARTING_CAPITAL,
    EXEC_LAG_MIN_SEC,
    EXEC_LAG_MAX_SEC,
    GAS_COST_USD_PER_TX,
    SPREAD_BPS,
    LIQUIDITY_UNIT_USD,
    MAX_SLIPPAGE_BPS,
    MAX_COPY_FRACTION_OF_ORIGINAL,
)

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


def fetch_trades(
    user: str, days: int = DEFAULT_DAYS, max_trades: int = 5000
) -> List[Trade]:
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
            market = (
                item.get("eventSlug") or item.get("slug") or item.get("title") or "?"
            )
            trades.append(
                Trade(ts=ts, market=market, side=side, size=size, price=price)
            )
        if len(batch) < limit:
            break
        offset += limit

    return trades


def backtest(
    trades: List[Trade],
    copy_pct: float,
    max_order: float,
    max_market: float,
    max_total: float,
    starting_capital: float = STARTING_CAPITAL,
    mode: str = "baseline",
):
    """Run a simple or realistic copy-trading backtest with separate realized and MTM PnL.

    mode="baseline"      → original simple model (no fees/lag/slippage)
    mode="realistic_v1"  → includes lag + spread/slippage + gas + leader-size cap
    """
    trades = sorted(trades, key=lambda t: t.ts)

    # Position tracking: shares and average entry price per market
    position_shares: Dict[str, float] = defaultdict(float)
    position_avg: Dict[str, float] = {}  # average entry price (positive)

    last_price: Dict[str, float] = {}

    market_exposure: Dict[str, float] = defaultdict(float)
    total_exposure = 0.0

    cash = starting_capital
    equity = starting_capital
    peak = starting_capital
    max_dd = 0.0
    equity_timeline = []

    copied = 0
    skipped_cap = 0
    skipped_liquidity = 0
    total_gas_cost = 0.0
    realized_pnl_total = 0.0

    # simple slippage scaling constant (bps); can be moved to config later
    SLIPPAGE_K_BPS = 10.0

    for tr in trades:
        last_price[tr.market] = tr.price

        # desired notional based on leader trade
        desired = (copy_pct / 100.0) * tr.notional
        order_notional = min(desired, max_order)
        if order_notional <= 0:
            continue

        # additional cap: do not exceed a fraction of leader notional
        if mode == "realistic_v1":
            max_by_original = MAX_COPY_FRACTION_OF_ORIGINAL * tr.notional
            order_notional = min(order_notional, max_by_original)
            if order_notional <= 0:
                continue

        # exposure caps
        if market_exposure[tr.market] + order_notional > max_market:
            skipped_cap += 1
            continue
        if total_exposure + order_notional > max_total:
            skipped_cap += 1
            continue

        exec_price = tr.price

        if mode == "realistic_v1":
            # 1) simulate execution lag (currently informational only)
            lag_sec = random.uniform(EXEC_LAG_MIN_SEC, EXEC_LAG_MAX_SEC)

            # 2) estimate slippage in bps as a function of order_notional
            if order_notional > 0 and LIQUIDITY_UNIT_USD > 0:
                slippage_bps = SLIPPAGE_K_BPS * sqrt(
                    order_notional / LIQUIDITY_UNIT_USD
                )
            else:
                slippage_bps = 0.0

            if slippage_bps > MAX_SLIPPAGE_BPS:
                # market too thin – treat as not executable at reasonable cost
                skipped_liquidity += 1
                continue

            total_bps = SPREAD_BPS + slippage_bps
            if tr.side == "BUY":
                exec_price = tr.price * (1.0 + total_bps / 10000.0)
            elif tr.side == "SELL":
                exec_price = tr.price * (1.0 - total_bps / 10000.0)

        # convert notional to size using execution price
        order_size = order_notional / exec_price

        # Determine position changes
        old_shares = position_shares.get(tr.market, 0.0)
        old_avg = position_avg.get(tr.market, 0.0) if old_shares != 0 else 0.0
        delta = order_size if tr.side == "BUY" else -order_size

        # Realized PnL when closing position
        if old_shares != 0 and ((old_shares > 0 and delta < 0) or (old_shares < 0 and delta > 0)):
            close_qty = min(abs(old_shares), abs(delta))
            if old_shares > 0:
                # closing long
                realized = (exec_price - old_avg) * close_qty
            else:
                # closing short
                realized = (old_avg - exec_price) * close_qty
            realized_pnl_total += realized

        # Update cash
        if tr.side == "BUY":
            cash -= order_notional
            signed_notional = order_notional
        elif tr.side == "SELL":
            cash += order_notional
            signed_notional = -order_notional
        else:
            continue

        # Update position shares and average cost
        new_shares = old_shares + delta
        if new_shares == 0:
            position_shares.pop(tr.market, None)
            position_avg.pop(tr.market, None)
        else:
            if old_shares == 0:
                # Opening new position
                position_shares[tr.market] = new_shares
                position_avg[tr.market] = exec_price
            else:
                # old_shares != 0
                if (old_shares > 0 and delta > 0) or (old_shares < 0 and delta < 0):
                    # Adding to same direction
                    total_abs = abs(old_shares) + abs(delta)
                    new_avg = (abs(old_shares) * old_avg + abs(delta) * exec_price) / total_abs
                    position_shares[tr.market] = new_shares
                    position_avg[tr.market] = new_avg
                elif abs(delta) > abs(old_shares):
                    # Full close and flip
                    position_shares[tr.market] = new_shares
                    position_avg[tr.market] = exec_price
                else:
                    # Partial close, same sign net
                    position_shares[tr.market] = new_shares
                    # avg remains old_avg

        if mode == "realistic_v1":
            total_gas_cost += GAS_COST_USD_PER_TX

        market_exposure[tr.market] += signed_notional
        total_exposure += signed_notional
        copied += 1

        # Equity mark-to-market using latest price and current positions
        equity = cash + sum(
            shares * last_price.get(m, 0.0) for m, shares in position_shares.items()
        )
        peak = max(peak, equity)
        dd = peak - equity
        max_dd = max(max_dd, dd)
        equity_timeline.append((tr.ts, equity))

    final_pnl = equity - starting_capital
    max_dd_pct = max_dd / starting_capital if starting_capital > 0 else 0.0

    result = {
        "mode": mode,
        "copied_trades": copied,
        "skipped_cap": skipped_cap,
        "final_pnl": final_pnl,
        "realized_pnl": realized_pnl_total,
        "max_drawdown": max_dd,
        "max_dd_pct": max_dd_pct,
        "equity_timeline": equity_timeline,
    }

    if mode == "realistic_v1":
        result["skipped_liquidity"] = skipped_liquidity
        result["gas_cost_usd"] = total_gas_cost

    return result


def check_skip(
    result: dict, max_dd_pct: float, min_copied_trades: int
) -> tuple[bool, list[str]]:
    reasons = []
    if result["max_dd_pct"] > max_dd_pct:
        reasons.append(f"max_dd_pct={result['max_dd_pct']:.2%} > {max_dd_pct:.0%}")
    if result["final_pnl"] < 0:
        reasons.append(f"final_pnl={result['final_pnl']:.2f} < 0")
    if result["copied_trades"] < min_copied_trades:
        reasons.append(f"copied_trades={result['copied_trades']} < {min_copied_trades}")
    return len(reasons) > 0, reasons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--user", required=True, help="Proxy wallet address (0x...) of leader"
    )
    ap.add_argument("--days", type=int, default=DEFAULT_DAYS)
    ap.add_argument(
        "--copy-pct", type=float, default=5.0, help="Copy percentage of leader notional"
    )
    ap.add_argument(
        "--mode",
        choices=["baseline", "realistic_v1"],
        default="baseline",
        help="Backtest mode: baseline (simple) or realistic_v1 (lag+slippage+gas)",
    )
    ap.add_argument(
        "--max-order", type=float, default=50.0, help="Max USDC per copied order"
    )
    ap.add_argument(
        "--max-market", type=float, default=100.0, help="Max USDC exposure per market"
    )
    ap.add_argument(
        "--max-total", type=float, default=300.0, help="Max total USDC exposure"
    )
    ap.add_argument(
        "--max-dd-pct",
        type=float,
        default=MAX_DRAWDOWN_PCT,
        help="Max drawdown percentage threshold",
    )
    ap.add_argument(
        "--min-copied-trades",
        type=int,
        default=MIN_COPIED_TRADES,
        help="Min copied trades threshold",
    )
    ap.add_argument("--json-output", action="store_true", help="Output results as JSON")
    args = ap.parse_args()

    trades = fetch_trades(args.user, days=args.days)
    res = backtest(
        trades,
        args.copy_pct,
        args.max_order,
        args.max_market,
        args.max_total,
        starting_capital=STARTING_CAPITAL,
        mode=args.mode,
    )

    skip, reasons = check_skip(res, args.max_dd_pct, args.min_copied_trades)
    res["skip"] = skip
    res["skip_reasons"] = reasons

    if args.json_output:
        print(json.dumps(res))
        return

    print(f"\n=== Copy backtest for {args.user} ({args.mode}) ===")
    print(
        f"  window: {args.days}d, copy_pct={args.copy_pct}%, max_order={args.max_order}, max_market={args.max_market}, max_total={args.max_total}"
    )
    print(f"  fetched trades: {len(trades)}")
    print("\n--- Backtest summary ---")
    print(f"  copied trades: {res['copied_trades']}")
    print(f"  skipped due to caps: {res['skipped_cap']}")
    print(f"  final PnL (approx): {res['final_pnl']:.2f} USDC")
    print(
        f"  max drawdown (approx): {res['max_drawdown']:.2f} USDC ({res['max_dd_pct']:.1%})"
    )
    if skip:
        print(f"  [SKIP] {', '.join(reasons)}")

    out = Path("equity_timeline_" + args.user + ".json")
    out.write_text(str(res["equity_timeline"]), encoding="utf-8")
    print(f"  saved equity timeline to {out}")


if __name__ == "__main__":
    main()
