#!/usr/bin/env python3
"""导出 top N 异常候选的详细交易记录，供人工审查。"""

import csv
import json
from collections import defaultdict
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

DATA_API = "https://data-api.polymarket.com"
ROOT = Path(__file__).resolve().parent.parent

# 读取重新排名后的 top 30 候选
ranked_csv = ROOT / "signals_ranked_realized_primary.csv"
if not ranked_csv.exists():
    print(f"错误：找不到 {ranked_csv}，请先运行 regenerate_ranking_realized_primary.py")
    exit(1)

top_candidates = []
with ranked_csv.open() as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader, 1):
        if i > 30:
            break
        top_candidates.append({
            "rank": i,
            "label": row["label"],
            "user": row["user"],
            "realized_pnl": float(row["realized_pnl"]),
            "final_pnl": float(row["final_pnl"]),
            "max_dd_pct": float(row["max_dd_pct"]),
            "slice": row["slice"],
        })

print(f"选取 top {len(top_candidates)} 候选进行详细审查")

@dataclass
class Trade:
    ts: int
    datetime_utc: str
    market: str
    side: str
    size: float
    price: float
    notional: float
    tx_id: str = ""

def fetch_all_trades(user: str, days: int = 90) -> list[Trade]:
    """获取完整交易历史（尽力而为）。"""
    since_ts = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp())
    trades = []
    offset = 0
    limit = 100
    headers = {"User-Agent": "deep-validator"}
    
    while True:
        url = f"{DATA_API}/trades?user={user}&limit={limit}&offset={offset}"
        try:
            resp = requests.get(url, timeout=15, headers=headers)
            resp.raise_for_status()
            batch = resp.json()
        except Exception as e:
            print(f"[warn] 获取 {user[:12]}... 失败 (offset={offset}): {e}")
            break
            
        if not isinstance(batch, list) or not batch:
            break
            
        for item in batch:
            ts = int(item.get("timestamp", 0))
            if ts >= since_ts:
                side = (item.get("side") or "").upper()
                size = float(item.get("size", 0) or 0)
                price = float(item.get("price", 0) or 0)
                if size <= 0 or price <= 0:
                    continue
                market = item.get("eventSlug") or item.get("slug") or item.get("title") or "?"
                tx_id = str(item.get("txId") or "")
                dt_str = datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
                trades.append(Trade(
                    ts=ts,
                    datetime_utc=dt_str,
                    market=market,
                    side=side,
                    size=size,
                    price=price,
                    notional=size*price,
                    tx_id=tx_id
                ))
        
        if len(batch) < limit:
            break
        offset += limit
        
    # 按时间排序
    trades.sort(key=lambda t: t.ts)
    return trades

def analyze_anomalies(trades: list[Trade]) -> dict:
    """检测异常模式，返回详细报告。"""
    total = len(trades)
    if total == 0:
        return {"error": "no trades"}
    
    # 按市场组织
    by_market = defaultdict(list)
    for t in trades:
        by_market[t.market].append(t)
    
    anomalies = []
    details = []
    
    # 1. 检查买卖交替频繁
    for market, m_trades in by_market.items():
        if len(m_trades) < 2:
            continue
        alt_count = 0
        last_side = None
        for t in m_trades:
            if last_side is not None and t.side != last_side:
                alt_count += 1
            last_side = t.side
        if alt_count > len(m_trades) * 0.5:
            anomalies.append(f"市场 {market} 买卖交替频繁 ({alt_count}/{len(m_trades)})")
            details.append({
                "type": "frequent_flip",
                "market": market,
                "total_trades": len(m_trades),
                "flip_count": alt_count,
                "ratio": alt_count / len(m_trades)
            })
    
    # 2. 检查小额交易刷单
    small_trades = [t for t in trades if t.notional < 10]
    if len(small_trades) > total * 0.8:
        anomalies.append(f"小额交易占比过高 ({len(small_trades)}/{total})")
        details.append({
            "type": "high_small_trades",
            "small_count": len(small_trades),
            "total": total,
            "ratio": len(small_trades)/total
        })
    
    # 3. 检查交易时间密集度
    if total > 100:
        times = [datetime.fromtimestamp(t.ts, tz=timezone.utc) for t in trades]
        times.sort()
        max_gap_sec = 0
        for i in range(len(times)-1):
            gap = (times[i+1] - times[i]).total_seconds()
            max_gap_sec = min(max_gap_sec, gap) if max_gap_sec > 0 else gap
        # 实际上我们关心的是最小间隔，不是最大间隔
        min_gap_sec = min((times[i+1] - times[i]).total_seconds() for i in range(len(times)-1))
        if min_gap_sec < 0.1:
            anomalies.append(f"交易时间间隔极短，最小 {min_gap_sec:.3f}s")
            details.append({"type": "ultra_frequent", "min_gap_sec": min_gap_sec})
    
    # 4. 检查是否存在对敲模式（同一市场买卖价格相同或接近，时间接近）
    # 简化：同一市场是否存在完全相反的相同数量交易
    for market, m_trades in by_market.items():
        # 用 (size, price) 近似匹配
        trades_by_sp = defaultdict(list)
        for t in m_trades:
            key = (round(t.size, 2), round(t.price, 4))
            trades_by_sp[key].append(t)
        for key,lst in trades_by_sp.items():
            if len(lst) >= 2:
                # 检查这些交易是否买卖方向相反
                sides = set(t.side for t in lst)
                if len(sides) > 1:
                    anomalies.append(f"市场 {market} 可能存在对敲: {len(lst)} 笔反向交易 size/price 相同")
                    details.append({
                        "type": "potential_wash",
                        "market": market,
                        "count": len(lst),
                        "size": key[0],
                        "price": key[1]
                    })
                    break  # 只报告一次
    
    return {
        "total_trades": total,
        "unique_markets": len(by_market),
        "anomalies": anomalies,
        "details": details,
        "market_summary": [
            {
                "market": m,
                "trades": len(lst),
                "avg_notional": sum(t.notional for t in lst)/len(lst),
                "buy_count": sum(1 for t in lst if t.side == "BUY"),
                "sell_count": sum(1 for t in lst if t.side == "SELL"),
            }
            for m, lst in by_market.items()
        ]
    }

def main():
    all_reports = []
    
    for cand in top_candidates:
        label = cand["label"]
        user = cand["user"]
        print(f"\n{'='*80}\n处理候选 #{cand['rank']}: {label[:20]}... ({user})\n{'='*80}")
        
        # 获取全部交易
        print("  获取交易历史...")
        trades = fetch_all_trades(user, days=90)
        print(f"  获取到 {len(trades)} 笔交易")
        
        # 分析异常
        print("  分析异常模式...")
        analysis = analyze_anomalies(trades)
        
        # 导出交易明细 (CSV 为人工审阅)
        out_csv = ROOT / f"review_trades_{cand['rank']}_{user[:12]}.csv"
        with out_csv.open("w", newline="") as f:
            if trades:
                fieldnames = ["datetime_utc", "market", "side", "size", "price", "notional", "tx_id"]
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for t in trades:
                    writer.writerow({
                        "datetime_utc": t.datetime_utc,
                        "market": t.market,
                        "side": t.side,
                        "size": t.size,
                        "price": t.price,
                        "notional": t.notional,
                        "tx_id": t.tx_id,
                    })
        print(f"  交易明细已保存: {out_csv.name}")
        
        # 汇总报告
        report = {
            "rank": cand["rank"],
            "label": label,
            "user": user,
            "signals_metrics": {
                "realized_pnl": cand["realized_pnl"],
                "final_pnl": cand["final_pnl"],
                "max_dd_pct": cand["max_dd_pct"],
                "slice": cand["slice"],
            },
            "trades_fetched": len(trades),
            "anomaly_analysis": analysis,
            "detail_file": out_csv.name,
        }
        all_reports.append(report)
    
    # 保存综合 JSON
    summary_path = ROOT / f"detailed_review_top{len(all_reports)}.json"
    summary_path.write_text(json.dumps(all_reports, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n{'='*80}\n详细审查报告已保存: {summary_path}\n{'='*80}")
    
    # 打印摘要
    print("\n关键发现概览:")
    print("-"*80)
    for r in all_reports:
        anom_count = len(r["anomaly_analysis"]["anomalies"])
        print(f"#{r['rank']:2} {r['label'][:20]:20} 交易{r['trades_fetched']:4}笔 异常{anom_count:2}条  RealizedPnL={r['signals_metrics']['realized_pnl']:8.2f}")

if __name__ == "__main__":
    main()
