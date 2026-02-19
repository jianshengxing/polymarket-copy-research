#!/usr/bin/env python3
"""Aceplus1 仓位跟随策略回测（研究版）。

对比：
1. 跟单策略（已有）：直接按每笔 trade 固定 copy_pct 下单 + caps
2. 仓位跟随策略：按事件级仓位曲线，目标持仓 = k * leader_position(event)

本脚本只实现仓位跟随策略（k% 仓位），并输出：
- final_pnl
- max_drawdown
- 跟随的 event 数量

参数（可调）：
- k: 跟随比例（例如 0.05）
- caps: max_order, max_market, max_total
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Set

import requests

DATA_API = "https://data-api.polymarket.com"
PROXY = "0xff12ffde498c958dc037def603dcbcc0052f09f9"  # Aceplus1


@dataclass
class RawTrade:
    ts: int
    market: str
    side: str
    size: float
    price: float

    @property
    def notional(self) -> float:
        return self.size * self.price


def fetch_trades(user: str, days: int = 90, max_trades: int = 5000) -> List[RawTrade]:
    since_ts = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp())
    trades: List[RawTrade] = []
    offset = 0
    limit = 100
    headers = {"User-Agent": "aceplus1-positions-backtest"}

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
            # 只考虑 NBA 盘口（以 nba- 前缀识别）
            if not str(market).startswith("nba-"):
                continue
            trades.append(RawTrade(ts=ts, market=market, side=side, size=size, price=price))
        if len(batch) < limit:
            break
        offset += limit

    return trades


def backtest_positions(k: float = 0.05,
                       max_order: float = 50.0,
                       max_market: float = 200.0,
                       max_total: float = 300.0,
                       min_order: float = 1.0) -> Dict:
    """仓位跟随策略回测：我的目标仓位 = k * leader_position(event)。"""
    trades = fetch_trades(PROXY, days=90)
    print(f"[info] fetched {len(trades)} NBA trades for Aceplus1 in last 90d")
    trades_sorted = sorted(trades, key=lambda t: t.ts)

    # 领导者仓位（shares）
    leader_pos: Dict[str, float] = defaultdict(float)
    last_price: Dict[str, float] = {}

    # 我的仓位（shares）
    my_pos: Dict[str, float] = defaultdict(float)

    # 记录 event 集合
    events_seen: Set[str] = set()

    # 约束
    market_exposure: Dict[str, float] = defaultdict(float)  # 我的 notional per event
    total_exposure = 0.0

    cash = 1000.0
    equity = 1000.0
    peak = 1000.0
    max_dd = 0.0

    adjusted_trades = 0
    skipped_cap = 0

    for tr in trades_sorted:
        events_seen.add(tr.market)
        price = tr.price
        last_price[tr.market] = price

        # 更新 leader 仓位（shares）
        if tr.side == "BUY":
            leader_pos[tr.market] += tr.size
        elif tr.side == "SELL":
            leader_pos[tr.market] -= tr.size

        # 目标我的仓位（shares）
        target_my_pos = k * leader_pos[tr.market]

        # 当前我的仓位 notional（粗略按当前价）
        current_my_notional = my_pos[tr.market] * price
        target_my_notional = target_my_pos * price
        delta_notional = target_my_notional - current_my_notional

        # 如果变化太小，就忽略
        if abs(delta_notional) < min_order:
            continue

        # 拟下单 notional
        order_notional = min(abs(delta_notional), max_order)
        # 检查 caps
        new_market_exp = market_exposure[tr.market] + order_notional
        new_total_exp = total_exposure + order_notional
        if new_market_exp > max_market or new_total_exp > max_total:
            skipped_cap += 1
            continue

        # 确定方向
        side = "BUY" if delta_notional > 0 else "SELL"
        order_size = order_notional / price

        # 执行我的调整
        if side == "BUY":
            cash -= order_notional
            my_pos[tr.market] += order_size
            market_exposure[tr.market] += order_notional
            total_exposure += order_notional
        else:  # SELL
            cash += order_notional
            my_pos[tr.market] -= order_size
            market_exposure[tr.market] -= order_notional
            total_exposure -= order_notional

        adjusted_trades += 1

        # 更新 equity
        equity = cash + sum(my_pos[m] * last_price.get(m, 0.0) for m in my_pos)
        peak = max(peak, equity)
        dd = peak - equity
        max_dd = max(max_dd, dd)

    final_pnl = equity - 1000.0
    return {
        "k": k,
        "adjusted_trades": adjusted_trades,
        "skipped_cap": skipped_cap,
        "final_pnl": final_pnl,
        "max_drawdown": max_dd,
        "max_order": max_order,
        "max_market": max_market,
        "max_total": max_total,
        "min_order": min_order,
        "events_tracked": len(events_seen),
    }


def main() -> None:
    res = backtest_positions(k=0.05,
                             max_order=50.0,
                             max_market=200.0,
                             max_total=300.0,
                             min_order=1.0)
    print("\n[RESULT] Aceplus1 position-following (k=5%, caps 50/200/300):")
    print(res)


if __name__ == "__main__":
    main()
