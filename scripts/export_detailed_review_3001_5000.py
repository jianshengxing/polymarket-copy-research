#!/usr/bin/env python3
"""导出 3001-5000 Top 10 候选的详细交易记录，并进行异常检测。"""

import csv
import json
from collections import defaultdict
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

DATA_API = "https://data-api.polymarket.com"
ROOT = Path(__file__).resolve().parent.parent

# 读取 3001-5000 top 10 候选
top10_csv = ROOT / "final_3001_5000" / "top20_by_realized_with_header.csv"
if not top10_csv.exists():
    print(f"错误：找不到 {top10_csv}，请确认分析已完成")
    exit(1)

top_candidates = []
with top10_csv.open() as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader, 1):
        if i > 10:
            break
        top_candidates.append({
            "rank": i,
            "label": row["label"],
            "user": row["user"],
            "realized_pnl": float(row["realized_pnl"]),
            "final_pnl": float(row["final_pnl"]),
            "max_dd_pct": float(row["max_dd_pct"]),
            "days_active": float(row["days_active"]),
            "median_size": float(row["median_size"]),
        })

print(f"选取 Top 10 候选进行详细审查\n")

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
        flip_ratio = alt_count / len(m_trades) if len(m_trades) > 0 else 0
        if flip_ratio > 0.5:
            anomalies.append(f"市场 {market} 买卖交替频繁 ({alt_count}/{len(m_trades)}, {flip_ratio:.1%})")
            details.append({
                "type": "frequent_flip",
                "market": market,
                "total_trades": len(m_trades),
                "flip_count": alt_count,
                "ratio": flip_ratio
            })
    
    # 2. 检查小额交易占比
    small_trades = [t for t in trades if t.notional < 10]
    small_ratio = len(small_trades) / total if total > 0 else 0
    if small_ratio > 0.8 and total > 50:
        anomalies.append(f"小额交易占比过高 ({len(small_trades)}/{total}, {small_ratio:.1%})")
        details.append({
            "type": "high_small_trades",
            "small_count": len(small_trades),
            "total": total,
            "ratio": small_ratio
        })
    
    # 3. 检查交易时间间隔（最小间隔）
    if total > 1:
        times = [datetime.fromtimestamp(t.ts, tz=timezone.utc) for t in trades]
        times.sort()
        min_gap_sec = min((times[i+1] - times[i]).total_seconds() for i in range(len(times)-1))
        if min_gap_sec < 0.5:
            anomalies.append(f"交易时间间隔极短，最小 {min_gap_sec:.3f}s")
            details.append({"type": "ultra_frequent", "min_gap_sec": min_gap_sec})
    
    # 4. 检查对敲嫌疑（相同 size/price 的反向交易）
    for market, m_trades in by_market.items():
        trades_by_sp = defaultdict(list)
        for t in m_trades:
            key = (round(t.size, 2), round(t.price, 4))
            trades_by_sp[key].append(t)
        for key, lst in trades_by_sp.items():
            if len(lst) >= 2:
                sides = set(t.side for t in lst)
                if len(sides) > 1:
                    anomalies.append(f"市场 {market} 可能存在对敲: {len(lst)} 笔反向交易 size={key[0]:.2f} price={key[1]:.4f}")
                    details.append({
                        "type": "potential_wash",
                        "market": market,
                        "count": len(lst),
                        "size": key[0],
                        "price": key[1]
                    })
                    break  # 每个市场只报告一次
    
    # 5. 计算净头寸与盈亏
    net_position_by_market = {}
    net_pnl_by_market = {}
    for market, m_trades in by_market.items():
        buy_size = sum(t.size for t in m_trades if t.side == "BUY")
        sell_size = sum(t.size for t in m_trades if t.side == "SELL")
        net_pos = abs(buy_size - sell_size)
        total_volume = buy_size + sell_size
        net_pnl = sum(t.notional for t in m_trades if t.side == "SELL") - sum(t.notional for t in m_trades if t.side == "BUY")
        net_position_by_market[market] = net_pos
        net_pnl_by_market[market] = net_pnl
        
        # 如果净头寸接近0但有大量交易，警告
        turnover_ratio = total_volume / (net_pos if net_pos > 0 else 1)
        if net_pos < total_volume * 0.1 and total_volume > 100:
            anomalies.append(f"市场 {market} 净头寸极低 ({net_pos:.2f} vs 总量 {total_volume:.2f}), turnover={turnover_ratio:.1f}x")
            details.append({
                "type": "low_net_position",
                "market": market,
                "net_position": net_pos,
                "total_volume": total_volume,
                "turnover_ratio": turnover_ratio
            })
    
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
                "net_position": net_position_by_market.get(m, 0),
                "net_pnl": net_pnl_by_market.get(m, 0),
            }
            for m, lst in by_market.items()
        ]
    }

def main():
    all_reports = []
    out_dir = ROOT / "detailed_review_3001_5000_top10"
    out_dir.mkdir(exist_ok=True)
    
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
        anom_count = len(analysis["anomalies"])
        print(f"  检测到 {anom_count} 条异常")
        for a in analysis["anomalies"][:5]:  # 只显示前5条
            print(f"    • {a}")
        if anom_count > 5:
            print(f"    ... 还有 {anom_count-5} 条")
        
        # 导出交易明细 (CSV 为人工审阅)
        safe_user = user.replace("0x", "")[:12]
        out_csv = out_dir / f"review_trades_{cand['rank']}_{safe_user}.csv"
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
                "days_active": cand["days_active"],
                "median_size": cand["median_size"],
            },
            "trades_fetched": len(trades),
            "unique_markets": analysis["unique_markets"],
            "anomaly_count": anom_count,
            "anomaly_analysis": analysis,
            "detail_file": str(out_csv.name),
        }
        all_reports.append(report)
    
    # 保存综合 JSON
    summary_path = out_dir / f"detailed_review_top{len(all_reports)}.json"
    summary_path.write_text(json.dumps(all_reports, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n{'='*80}\n详细审查报告已保存: {summary_path}\n{'='*80}")
    
    # 打印摘要表格
    print("\n关键发现概览:")
    print("-"*80)
    print(f"{'Rank':<4} {'Address':<12} {'Trades':<8} {'Markets':<8} {'Anomalies':<8} {'Realized':<12} {'DD%':<8}")
    print("-"*80)
    for r in all_reports:
        addr = r["user"].replace("0x", "")[:12]
        trades = r["trades_fetched"]
        markets = r["unique_markets"]
        anom = r["anomaly_count"]
        pnl = r["signals_metrics"]["realized_pnl"]
        dd = r["signals_metrics"]["max_dd_pct"] * 100
        print(f"{r['rank']:<4} {addr:<12} {trades:<8} {markets:<8} {anom:<8} {pnl:<12.2f} {dd:<8.2f}%")
    
    # 生成简要评估建议
    print("\n风险评估建议:")
    for r in all_reports:
        addr = r["user"][:12]
        anom = r["anomaly_count"]
        dd = r["signals_metrics"]["max_dd_pct"]
        pnl = r["signals_metrics"]["realized_pnl"]
        
        if anom == 0 and dd < 0.1:
            level = "✅ 推荐"
        elif anom <= 3 and dd < 0.2:
            level = "🟡 可考虑"
        elif anom <= 6 and dd < 0.3:
            level = "🟠 谨慎"
        else:
            level = "🔴 高风险"
        
        print(f"  #{r['rank']} {addr}: {level} (异常{anom}条, DD={dd:.2%}, PnL={pnl:.2f})")
    
    print(f"\n全部完成。详细数据在 {out_dir}")

if __name__ == "__main__":
    main()
