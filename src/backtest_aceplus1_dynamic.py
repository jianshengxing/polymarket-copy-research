#!/usr/bin/env python3
"""专门针对 Aceplus1 的动态 notional copy 回测。

对比两种策略：
1) baseline 固定 5% copy（模板 A）：copy_pct=5, max_order=50, max_market=75, max_total=150
2) dynamic 分段 copy：
   - leader_notional < 50 → copy_pct=2
   - 50 <= leader_notional < 200 → copy_pct=4
   - >=200 → copy_pct=5
   其余上限同模板 A。

输出两套策略的:
- final_pnl
- max_drawdown
- copied_trades

用法：
  cd polymarket-copy-research
  source ~/polymarket-weather-bot/.venv/bin/activate
  python backtest_aceplus1_dynamic.py
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, List

import requests

DATA_API = "https://data-api.polymarket.com"
PROXY = "0xff12ffde498c958dc037def603dcbcc0052f09f9"  # Aceplus1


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
    headers = {"User-Agent": "backtest-aceplus1-dynamic"}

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


def backtest(trades: List[Trade], dynamic: bool) -> Dict:
    """简单 mark-to-market 回测，dynamic=True 使用分段 copy_pct。"""
    trades = sorted(trades, key=lambda t: t.ts)

    # 持仓（shares）和价格
    positions: Dict[str, float] = defaultdict(float)
    last_price: Dict[str, float] = {}

    # notional exposure caps
    max_order = 50.0
    max_market = 75.0
    max_total = 150.0

    market_exposure: Dict[str, float] = defaultdict(float)
    total_exposure = 0.0

    cash = 1000.0
    equity = 1000.0
    peak = 1000.0
    max_dd = 0.0

    copied = 0
    skipped_cap = 0

    for tr in trades:
        last_price[tr.market] = tr.price

        leader_notional = tr.notional
        if leader_notional <= 0:
            continue

        # 选择 copy_pct
        if dynamic:
            if leader_notional < 50:
                copy_pct = 2.0
            elif leader_notional < 200:
                copy_pct = 4.0
            else:
                copy_pct = 5.0
        else:
            copy_pct = 5.0

        desired = (copy_pct / 100.0) * leader_notional
        order_notional = min(desired, max_order)
        if order_notional <= 0:
            continue

        # caps
        if market_exposure[tr.market] + order_notional > max_market:
            skipped_cap += 1
            continue
        if total_exposure + order_notional > max_total:
            skipped_cap += 1
            continue

        order_size = order_notional / tr.price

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

        # 更新 equity
        equity = cash + sum(positions[m] * last_price.get(m, 0.0) for m in positions)
        peak = max(peak, equity)
        dd = peak - equity
        max_dd = max(max_dd, dd)

    final_pnl = equity - 1000.0

    return {
        "dynamic": dynamic,
        "copied_trades": copied,
        "skipped_cap": skipped_cap,
        "final_pnl": final_pnl,
        "max_drawdown": max_dd,
    }


def main() -> None:
    print("[info] fetching trades for Aceplus1...")
    trades = fetch_trades(PROXY, days=90)
    print(f"[info] fetched {len(trades)} trades in last 90d")

    print("\n[info] running baseline 5% strategy (template A)...")
    res_base = backtest(trades, dynamic=False)
    print("baseline:", res_base)

    print("\n[info] running dynamic notional copy strategy...")
    res_dyn = backtest(trades, dynamic=True)
    print("dynamic:", res_dyn)


if __name__ == "__main__":
    main()
