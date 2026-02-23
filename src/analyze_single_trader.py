#!/usr/bin/env python3
"""Behavior analysis for a single Polymarket trader.

Usage (from repo root):

  python -m src.analyze_single_trader --user 0x... --days 90

This script:
- Fetches raw trades for a single proxy wallet via the data API
- Computes basic behavior statistics:
  * Trade frequency & active days
  * Holding time distribution (approximate, per-market netting)
  * Position concentration per market
  * PnL contribution and concentration by market
- Emits a markdown report to `single_trader_{user}.md` in repo root.

NOTE: This is a first, simplified version focused on high-level behavior,
not a full PnL-resolution accounting engine.
"""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

import requests

from src.config import DEFAULT_DAYS

DATA_API = "https://data-api.polymarket.com"


@dataclass
class Trade:
    ts: int
    market: str
    side: str  # BUY/SELL
    size: float
    price: float

    @property
    def notional(self) -> float:
        return self.size * self.price


def fetch_trades(user: str, days: int = DEFAULT_DAYS, max_trades: int = 5000) -> List[Trade]:
    """Fetch recent trades for a proxy wallet from Polymarket data API."""
    since_ts = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp())
    trades: List[Trade] = []
    offset = 0
    limit = 100
    headers = {"User-Agent": "single-trader-analyzer"}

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
                item.get("eventSlug")
                or item.get("slug")
                or item.get("title")
                or "?"
            )
            trades.append(
                Trade(ts=ts, market=market, side=side, size=size, price=price)
            )
        if len(batch) < limit:
            break
        offset += limit

    return trades


def analyze_behavior(trades: List[Trade]) -> Dict:
    if not trades:
        return {"trades": 0}

    trades = sorted(trades, key=lambda t: t.ts)

    # 1) 时间与交易频率
    days_active = set(datetime.fromtimestamp(t.ts, tz=timezone.utc).date() for t in trades)
    first_ts = trades[0].ts
    last_ts = trades[-1].ts
    window_days = max(1, (last_ts - first_ts) // 86400 + 1)

    # 按日期计数
    trades_per_day: Dict[str, int] = defaultdict(int)
    for t in trades:
        d = datetime.fromtimestamp(t.ts, tz=timezone.utc).date().isoformat()
        trades_per_day[d] += 1

    total_trades = len(trades)
    avg_trades_per_active_day = total_trades / max(1, len(days_active))

    # 2) 市场维度：成交额与频率 + 最后价格
    market_stats: Dict[str, Dict] = defaultdict(lambda: {
        "trades": 0,
        "notional": 0.0,
        "buy_notional": 0.0,
        "sell_notional": 0.0,
        "buy_shares": 0.0,
        "sell_shares": 0.0,
    })
    last_price_by_market: Dict[str, float] = {}
    buy_shares_by_market: Dict[str, float] = defaultdict(float)
    sell_shares_by_market: Dict[str, float] = defaultdict(float)

    for t in trades:
        m = t.market
        last_price_by_market[m] = t.price  # 逐步更新，最后留下的是最近成交价
        s = market_stats[m]
        s["trades"] += 1
        s["notional"] += t.notional
        if t.side == "BUY":
            s["buy_notional"] += t.notional
            s["buy_shares"] += t.size
            buy_shares_by_market[m] += t.size
        elif t.side == "SELL":
            s["sell_notional"] += t.notional
            s["sell_shares"] += t.size
            sell_shares_by_market[m] += t.size

    # 3) 持仓时长与盈亏（按市场，FIFO 配对）
    # 每个市场维护一个买入队列 [(ts, size, price)]
    buy_queues: Dict[str, List] = defaultdict(list)
    holding_seconds: List[float] = []  # 每笔完整配对的持仓秒数
    pnl_by_market: Dict[str, float] = defaultdict(float)  # 已实现盈亏，仅配对完成后计入

    # 先遍历累计买入/卖出，再回测配对逻辑（简化：每次卖出先用最早未配对买入）
    for t in trades:
        m = t.market
        if t.side == "BUY":
            buy_queues[m].append((t.ts, t.size, t.price))
        elif t.side == "SELL":
            q = buy_queues[m]
            remaining = float(t.size)
            while remaining > 1e-9 and q:
                b_ts, b_size, b_price = q[0]
                if b_size <= remaining + 1e-9:
                    # 完全配对
                    hold_sec = t.ts - b_ts
                    holding_seconds.append(hold_sec)
                    # 盈亏：卖出金额 - 买入成本
                    pnl = (t.price - b_price) * b_size
                    pnl_by_market[m] += pnl
                    remaining -= b_size
                    q.pop(0)
                else:
                    # 部分配对
                    hold_sec = t.ts - b_ts
                    holding_seconds.append(hold_sec)
                    pnl = (t.price - b_price) * remaining
                    pnl_by_market[m] += pnl
                    q[0] = (b_ts, b_size - remaining, b_price)
                    remaining = 0.0

    # 决定市场是否“已结算”（近似：买卖总量接近）
    settled_markets: Dict[str, bool] = {}
    for m, stats in market_stats.items():
        buy = stats["buy_notional"]
        sell = stats["sell_notional"]
        # 设置一个 1 USDC 的容忍误差
        settled = abs(buy - sell) < 1.0
        stats["settled"] = settled
        settled_markets[m] = settled

    # 4) 未结算盈亏估算（仅对净多头）
    unrealized_pnl_by_market: Dict[str, float] = {}
    for m in market_stats:
        total_buy_shares = buy_shares_by_market.get(m, 0.0)
        total_sell_shares = sell_shares_by_market.get(m, 0.0)
        net_shares = total_buy_shares - total_sell_shares
        if net_shares > 1e-9 and m in last_price_by_market:
            # 剩余买入队列应该等于 net_shares
            remaining_queue = buy_queues.get(m, [])
            if remaining_queue:
                total_remaining_size = sum(item[1] for item in remaining_queue)
                if total_remaining_size > 0:
                    avg_buy_price = sum(item[1] * item[2] for item in remaining_queue) / total_remaining_size
                else:
                    avg_buy_price = 0.0
            else:
                # 队列已空但 net_shares > 0？不太可能； fallback 用整体平均买价
                if total_buy_shares > 0:
                    avg_buy_price = market_stats[m]["buy_notional"] / total_buy_shares
                else:
                    avg_buy_price = 0.0
            last_price = last_price_by_market[m]
            unrealized_pnl_by_market[m] = net_shares * (last_price - avg_buy_price)
        else:
            # 净空头或无数据，暂不计算未实现盈亏
            unrealized_pnl_by_market[m] = None

    # 5) 题材分类（基于 market 字符串的关键词）
    def classify_market(name: str) -> str:
        name_l = name.lower()
        if any(k in name_l for k in [
            'president', 'election', 'vote', 'congress', 'senate',
            'parliament', 'prime-minister', 'government', 'party',
            'nominee', 'ballot', 'referendum', 'candidate']):
            return 'Politics'
        if any(k in name_l for k in [
            'btc', 'bitcoin', 'eth', 'ethereum', 'crypto', 'blockchain',
            'defi', 'token', 'nft', 'web3', 'up-or-down', 'updown']):
            return 'Crypto'
        if any(k in name_l for k in [
            'nba', 'nfl', 'mlb', 'nhl', 'football', 'soccer', 'basketball',
            'tennis', 'golf', 'ufc', 'mma', 'championship', 'league', 'cup',
            'match', 'game', 'sports', 'super-bowl', 'epl', 'laliga', 'bundesliga']):
            return 'Sports'
        return 'Other'

    topic_stats: Dict[str, Dict] = defaultdict(lambda: {
        "trades": 0,
        "notional": 0.0,
        "pnl": 0.0,
        "unrealized_pnl": 0.0,
        "markets": set(),
    })
    for m, stats in market_stats.items():
        topic = classify_market(m)
        t = topic_stats[topic]
        t["trades"] += stats["trades"]
        t["notional"] += stats["notional"]
        t["markets"].add(m)
        if m in pnl_by_market:
            t["pnl"] += pnl_by_market[m]
        if m in unrealized_pnl_by_market and unrealized_pnl_by_market[m] is not None:
            t["unrealized_pnl"] += unrealized_pnl_by_market[m]

    # net_by_market（整体净额，用于未结算市场展示）
    net_by_market = {m: stats["buy_notional"] - stats["sell_notional"] for m, stats in market_stats.items()}

    return {
        "trades": total_trades,
        "window_days": window_days,
        "active_days": len(days_active),
        "avg_trades_per_active_day": avg_trades_per_active_day,
        "trades_per_day": dict(trades_per_day),
        "market_stats": market_stats,
        "net_by_market": net_by_market,
        "holding_seconds": holding_seconds,
        "pnl_by_market": dict(pnl_by_market),
        "unrealized_pnl_by_market": unrealized_pnl_by_market,
        "topic_stats": {k: {"trades": v["trades"], "notional": v["notional"], "pnl": v["pnl"], "unrealized_pnl": v["unrealized_pnl"], "markets": list(v["markets"])} for k, v in topic_stats.items()},
        "settled_markets": settled_markets,
    }


def render_markdown(user: str, days: int, analysis: Dict) -> str:
    if analysis.get("trades", 0) == 0:
        return f"# Trader {user}\n\n在过去 {days} 天内没有找到任何交易记录。\n"

    lines = []
    lines.append(f"# Trader {user} 行为分析（最近 {days} 天）\n")

    # 概览
    lines.append("## 概览")
    lines.append("")
    lines.append("| 指标 | 数值 |")
    lines.append("|------|------|")
    lines.append(f"| 总交易笔数 | {analysis['trades']} |")
    lines.append(f"| 窗口天数（首尾 span） | {analysis['window_days']} |")
    lines.append(f"| 活跃交易天数 | {analysis['active_days']} |")
    lines.append(f"| 平均每日交易数（按活跃日） | {analysis['avg_trades_per_active_day']:.2f} |")
    lines.append("")

    # 按天分布（只列出最多前 10 天）
    lines.append("## 每日交易频次（最多前 10 天）")
    lines.append("")
    tpd = analysis["trades_per_day"]
    if tpd:
        items = sorted(tpd.items())
        lines.append("| 日期 | 笔数 |")
        lines.append("|------|------|")
        for d, n in items[:10]:
            lines.append(f"| {d} | {n} |")
        if len(items) > 10:
            lines.append(f"\n（其余 {len(items) - 10} 天已省略）")
    else:
        lines.append("无数据。")
    lines.append("")

    # 题材分类汇总
    lines.append("## 题材分类汇总")
    lines.append("")
    topic_stats = analysis.get("topic_stats", {})
    if topic_stats:
        lines.append("| 题材 | 交易笔数 | 总成交额 | 已实现 PnL | 未实现 PnL | 市场数量 |")
        lines.append("|------|----------|----------|-------------|--------------|----------|")
        topics_sorted = sorted(
            topic_stats.items(),
            key=lambda kv: kv[1]["notional"],
            reverse=True,
        )
        for topic, s in topics_sorted:
            lines.append(
                f"| {topic} | {s['trades']} | {s['notional']:.2f} | {s.get('pnl',0.0):.2f} | {s.get('unrealized_pnl',0.0):.2f} | {len(s.get('markets',[]))} |")
    else:
        lines.append("暂无题材分类数据。")
    lines.append("")

    # 按市场的交易与仓位行为（已结算）
    lines.append("## 按市场的交易与仓位行为（仅已结算事件）")
    lines.append("")
    market_stats = analysis.get("market_stats", {})
    settled_markets = analysis.get("settled_markets", {})
    pnl_by_market = analysis.get("pnl_by_market", {})
    if market_stats:
        settled_items = [
            (m, s) for m, s in market_stats.items() if settled_markets.get(m, False)
        ]
        if settled_items:
            lines.append("| 市场 | 笔数 | 总成交额 | 买入额 | 卖出额 | 净额 | 已实现 PnL |")
            lines.append("|------|------|----------|--------|--------|------|------------|")
            net = analysis["net_by_market"]
            top_markets = sorted(
                settled_items, key=lambda kv: kv[1]["notional"], reverse=True
            )[:10]
            for market, s in top_markets:
                settle_pnl = pnl_by_market.get(market, 0.0)
                lines.append(
                    f"| {market[:40]} | {s['trades']} | {s['notional']:.2f} | "
                    f"{s['buy_notional']:.2f} | {s['sell_notional']:.2f} | {net.get(market,0.0):.2f} | {settle_pnl:.2f} |"
                )
            if len(settled_items) > 10:
                lines.append(f"\n（其余 {len(settled_items) - 10} 个已结算市场已省略）")
        else:
            lines.append("暂無比对后已结算（净仓接近平仓）的市场。")
    else:
        lines.append("无市场级数据。")

    lines.append("")

    # 未结算持仓市场
    lines.append("## 未结算持仓市场（净仓不为零）")
    lines.append("")
    unsettled = [
        (m, s) for m, s in market_stats.items() if not settled_markets.get(m, False)
    ]
    if unsettled:
        lines.append("| 市场 | 笔数 | 总成交额 | 买入额 | 卖出额 | 净额 | 未实现 PnL 估算 |")
        lines.append("|------|------|----------|--------|--------|------|----------------|")
        net = analysis["net_by_market"]
        unrealized = analysis.get("unrealized_pnl_by_market", {})
        for market, s in sorted(
            unsettled, key=lambda kv: abs(kv[1]["buy_notional"] - kv[1]["sell_notional"]), reverse=True
        )[:10]:
            u_val = unrealized.get(market)
            u_display = f"{u_val:.2f}" if u_val is not None else "-"
            lines.append(
                f"| {market[:40]} | {s['trades']} | {s['notional']:.2f} | "
                f"{s['buy_notional']:.2f} | {s['sell_notional']:.2f} | {net.get(market,0.0):.2f} | {u_display} |"
            )
        if len(unsettled) > 10:
            lines.append(f"\n（其余 {len(unsettled) - 10} 个未平仓市场已省略）")
    else:
        lines.append("没有未结算持仓。")
    lines.append("")

    lines.append("> 注：持仓时长基于买卖成交对（FIFO）估算；题材分类基于市场名称关键词；已实现 PnL 仅对完成配对（已结算）的交易计算；未平仓市场单独列出，不计入已实现 PnL。")

    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Analyze single Polymarket trader behavior")
    ap.add_argument("--user", required=True, help="Proxy wallet address (0x...)")
    ap.add_argument("--days", type=int, default=DEFAULT_DAYS, help="Time window in days")
    args = ap.parse_args()

    trades = fetch_trades(args.user, days=args.days)
    analysis = analyze_behavior(trades)
    md = render_markdown(args.user, args.days, analysis)

    out_path = Path(f"single_trader_{args.user}.md")
    out_path.write_text(md, encoding="utf-8")
    print(f"[output] wrote {out_path} (trades={analysis.get('trades', 0)})")


if __name__ == "__main__":
    main()
