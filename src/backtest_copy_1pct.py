# backtest_copy_1pct.py
import json
import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, List

from backtest_aceplus1_dynamic import fetch_trades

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

def backtest_user(
    user: str,
    days: int = 90,
    copy_pct: float = 1.0,
    min_order: float = 1.0,
    fee_rate: float = 0.001,
    slippage_rate: float = 0.001,
    perf_fee_rate: float = 0.02,
) -> Dict:
    raw = fetch_trades(user, days=days)
    trades: List[Trade] = [
        Trade(ts=t.ts, market=t.market, side=t.side, size=t.size, price=t.price)
        for t in raw
    ]
    trades_sorted = sorted(trades, key=lambda t: t.ts)

    positions: Dict[str, float] = defaultdict(float)
    last_price: Dict[str, float] = {}

    cash = 1000.0
    equity = 1000.0
    peak = 1000.0
    trough = 1000.0
    max_dd = 0.0

    copied = 0
    skipped_price = 0

    for tr in trades_sorted:
        last_price[tr.market] = tr.price
        notional = tr.notional
        if notional <= 0:
            continue

        # 不跟价格>0.99的买单
        if tr.side.upper() == "BUY" and tr.price > 0.99:
            skipped_price += 1
            continue

        order_notional = (copy_pct / 100.0) * notional
        if abs(order_notional) < min_order:
            continue

        fee = fee_rate * abs(order_notional)
        side = tr.side.upper()

        # 简单滑点：买贵 / 卖便宜
        if side == "BUY":
            effective_price = tr.price * (1.0 + slippage_rate)
        elif side == "SELL":
            effective_price = tr.price * (1.0 - slippage_rate)
        else:
            continue

        order_size = order_notional / effective_price

        if side == "BUY":
            cash -= (order_notional + fee)
            positions[tr.market] += order_size
        else:  # SELL
            cash += (order_notional - fee)
            positions[tr.market] -= order_size

        copied += 1

        equity = cash + sum(
            positions[m] * last_price.get(m, 0.0) for m in positions
        )
        peak = max(peak, equity)
        trough = min(trough, equity)
        dd = peak - equity
        max_dd = max(max_dd, dd)

    gross_pnl = equity - 1000.0
    if gross_pnl > 0:
        net_pnl = gross_pnl * (1.0 - perf_fee_rate)
    else:
        net_pnl = gross_pnl

    return {
        "user": user,
        "trades": len(trades_sorted),
        "copied_trades": copied,
        "skipped_price": skipped_price,
        "gross_pnl": gross_pnl,
        "net_pnl_after_perf_fee": net_pnl,
        "max_drawdown": max_dd,
        "peak_equity": peak,
        "trough_equity": trough,
        "final_equity": equity,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, help="traders_*.json 文件路径")
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--copy-pct", type=float, default=1.0)
    ap.add_argument("--min-order", type=float, default=1.0)
    args = ap.parse_args()

    with open(args.source, "r") as f:
        traders = json.load(f)

    results = []
    for t in traders:
        user = t["address"]
        label = t.get("label", user)
        print(f"[info] backtesting {label} ({user})...")
        res = backtest_user(
            user,
            days=args.days,
            copy_pct=args.copy_pct,
            min_order=args.min_order,
        )
        res["label"] = label
        results.append(res)

    results_sorted = sorted(
        results, key=lambda r: r["net_pnl_after_perf_fee"], reverse=True
    )

    print(
        f"\n[RESULT] {args.copy_pct}% per-trade copy backtest "
        f"for {args.source} (min_order={args.min_order}, "
        "skip BUY>0.99, fee=0.1%, slippage=0.1%, profit fee=2%):"
    )
    for r in results_sorted:
        print(
            f"{r['label']},{r['user']},"
            f"net_pnl={r['net_pnl_after_perf_fee']:.2f},"
            f"maxDD={r['max_drawdown']:.2f},"
            f"copied_trades={r['copied_trades']}"
        )

if __name__ == "__main__":
    main()
