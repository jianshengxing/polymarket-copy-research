#!/usr/bin/env python3
"""深度验证 top candidates: 检查异常行为、未平仓计算、已实现与最终 PnL 差异。"""

import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

DATA_API = "https://data-api.polymarket.com"
ROOT = Path(__file__).resolve().parent.parent

@dataclass
class Trade:
    ts: int
    market: str
    side: str
    size: float
    price: float
    tx_id: str = ""

    @property
    def notional(self) -> float:
        return self.size * self.price

def fetch_all_trades(user: str, days: int = 90) -> list[Trade]:
    """获取指定用户在最近N天的全部交易（不分页上限，尽可能多取）。"""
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
            print(f"[warn] 获取 {user} 交易失败 (offset={offset}): {e}")
            break
            
        if not isinstance(batch, list) or not batch:
            break
            
        for item in batch:
            ts = int(item.get("timestamp", 0))
            if ts < since_ts:
                # 超出时间窗口，忽略并继续获取可能还有更早的记录？
                # 但 /trades 通常按时间倒序？文档未说明，保险起见继续翻页
                pass
            else:
                side = (item.get("side") or "").upper()
                size = float(item.get("size", 0) or 0)
                price = float(item.get("price", 0) or 0)
                if size <= 0 or price <= 0:
                    continue
                market = item.get("eventSlug") or item.get("slug") or item.get("title") or "?"
                tx_id = str(item.get("txId") or "")
                trades.append(Trade(ts=ts, market=market, side=side, size=size, price=price, tx_id=tx_id))
        
        if len(batch) < limit:
            break
        offset += limit
        
    # 按时间排序
    trades.sort(key=lambda t: t.ts)
    return trades

def fetch_positions(user: str) -> list[dict]:
    """获取当前未平仓持仓。"""
    url = f"{DATA_API}/positions?user={user}"
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "deep-validator"})
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list):
            return data
        return []
    except Exception:
        return []

def analyze_trades(trades: list[Trade]) -> dict:
    """分析交易行为模式，检测异常。"""
    total = len(trades)
    if total == 0:
        return {"error": "no trades"}
    
    # 基本统计
    by_market = defaultdict(list)
    by_side = defaultdict(int)
    tx_ids = set()
    
    for t in trades:
        by_market[t.market].append(t)
        by_side[t.side] += 1
        if t.tx_id:
            tx_ids.add(t.tx_id)
    
    # 计算持仓周期：同一市场开平仓的配对
    opens = []  # (market, ts, size, price, side)
    round_trips = []
    for market, m_trades in by_market.items():
        # 按时间顺序，BUY 开仓，SELL 平仓（假设只有 YES/NO 两种，简化处理）
        # 更好的方法是跟踪净仓位变化
        position = 0.0
        avg_price = 0.0
        for t in m_trades:
            signed = t.size if t.side == "BUY" else -t.size
            if position == 0:
                position = signed
                avg_price = t.price
            else:
                # 有持仓，继续累加
                if (position > 0 and signed > 0) or (position < 0 and signed < 0):
                    # 加仓
                    total_cost = abs(position) * avg_price + abs(signed) * t.price
                    position += signed
                    avg_price = total_cost / abs(position) if position != 0 else 0
                else:
                    # 反向操作，部分/全部平仓
                    close_size = min(abs(position), abs(signed))
                    entry = avg_price
                    exit_price = t.price
                    pnl_per_unit = (exit_price - entry) if position > 0 else (entry - exit_price)
                    pnl = close_size * pnl_per_unit
                    round_trips.append({
                        "market": market,
                        "entry_ts": t.ts,  # 简化：这里记录平仓时间，实际需要记录开仓时间
                        "exit_ts": t.ts,
                        "size": close_size,
                        "entry_price": entry,
                        "exit_price": exit_price,
                        "pnl": pnl,
                    })
                    # 更新剩余仓位
                    new_position = abs(position) - close_size
                    if new_position > 0:
                        position = new_position if position > 0 else -new_position
                        # avg_price 不变
                    else:
                        position = 0
                        avg_price = 0
    
    # 异常检测
    anomalies = []
    
    # 1. 自成交检测：同一市场在极短时间内的买卖对（如果 tx_id 不同但价格相同或接近）
    # 简化：检查是否存在买卖方向密集交替
    for market, m_trades in by_market.items():
        if len(m_trades) < 2:
            continue
        # 检查时间窗口内的买卖交替
        alt_count = 0
        last_side = None
        for t in m_trades:
            if last_side is not None and t.side != last_side:
                alt_count += 1
            last_side = t.side
        if alt_count > len(m_trades) * 0.5:
            anomalies.append(f"市场 {market} 买卖交替频繁 ({alt_count}/{len(m_trades)})")
    
    # 2. 刷单模式检测：大量小额交易，方向快速切换
    small_trades = [t for t in trades if t.notional < 10]
    if len(small_trades) > total * 0.8:
        anomalies.append(f"小额交易占比过高 ({len(small_trades)}/{total})")
    
    # 3. 交易时间分布：是否在短时间内集中
    if total > 100:
        times = sorted([datetime.fromtimestamp(t.ts, tz=timezone.utc) for t in trades])
        max_gap = max((times[i+1] - times[i]).total_seconds() for i in range(len(times)-1))
        if max_gap < 0.1:  # 0.1秒内连续交易
            anomalies.append(f"交易时间间隔极短，最大 {max_gap:.3f}s")
    
    # 4. 重复 tx_id（如果数据提供）
    if len(tx_ids) < total * 0.9 and total > 10:
        dup_rate = 1 - len(tx_ids) / total
        anomalies.append(f"可能存在重复交易记录 (不同笔数 {len(tx_ids)} vs 总交易 {total})")
    
    # 统计
    avg_notional = sum(t.notional for t in trades) / total if total else 0
    
    return {
        "total_trades": total,
        "unique_markets": len(by_market),
        "by_market_count": {m: len(lst) for m, lst in by_market.items()},
        "by_side": dict(by_side),
        "avg_notional": avg_notional,
        "tx_id_count": len(tx_ids),
        "round_trips_estimated": len(round_trips),
        "anomalies": anomalies,
    }

def validate_candidate(label: str, user: str) -> dict:
    """对单个候选进行完整验证。"""
    print(f"\n{'='*80}\n验证候选: {label} ({user})\n{'='*80}")
    
    # 1. 获取交易历史
    print("[1/4] 获取最近 90 天交易历史...")
    trades = fetch_all_trades(user, days=90)
    print(f"      获取到 {len(trades)} 笔交易")
    
    # 2. 获取当前未平仓
    print("[2/4] 获取当前未平仓持仓...")
    positions = fetch_positions(user)
    open_value = sum(float(p.get("currentValue", 0)) for p in positions)
    open_cash_pnl = sum(float(p.get("cashPnl", 0)) for p in positions)
    print(f"      未平仓数: {len(positions)}, 当前价值: {open_value:.2f}, 未实现PnL: {open_cash_pnl:.2f}")
    
    # 3. 分析交易行为
    print("[3/4] 分析交易行为与异常检测...")
    analysis = analyze_trades(trades)
    
    # 4. 检查未平仓计价方式
    print("[4/4] 检查未平仓计价逻辑...")
    mark_to_market_ok = True
    if positions:
        # 检查每个持仓的 currentValue 是否与 last price 匹配（无法直接验证，因为缺少 mark price）
        # 这里只能检查格式合理性
        for p in positions:
            init = float(p.get("initialValue", 0))
            curr = float(p.get("currentValue", 0))
            if abs(curr) > 1e6:  # 异常大
                mark_to_market_ok = False
    else:
        mark_to_market_ok = None
    
    # 5. 如果 per-slice signals 文件中有该候选的 realized vs final 对比
    in_signals = {}
    for csv_path in ROOT.glob("signals_ranked_*_*.csv"):
        if "_by_realized" in csv_path.name:
            continue
        try:
            with csv_path.open() as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row["label"].lower() == label.lower() or row["user"].lower() == user.lower():
                        in_signals = {
                            "slice": csv_path.stem,
                            "final_pnl": float(row["final_pnl"]),
                            "realized_pnl": float(row["realized_pnl"]),
                            "max_drawdown": float(row["max_drawdown"]),
                            "score": float(row["score"]),
                        }
                        break
        except:
            pass
        if in_signals:
            break
    
    # 编译报告
    report = {
        "label": label,
        "user": user,
        "signals_data": in_signals,
        "trades_fetched": len(trades),
        "positions": {
            "count": len(positions),
            "total_current_value": open_value,
            "total_cash_pnl": open_cash_pnl,
        },
        "trade_analysis": analysis,
        "mark_to_market_check": "OK" if mark_to_market_ok else ("SUSPICIOUS" if mark_to_market_ok is False else "NO_POSITIONS"),
    }
    
    # 打印摘要
    print("\n" + "="*80)
    print("验证结果摘要")
    print("="*80)
    print(f"总交易笔数: {analysis['total_trades']}")
    print(f"涉及市场数: {analysis['unique_markets']}")
    print(f"平均交易规模: {analysis['avg_notional']:.2f} USDC")
    print(f"未平仓数量: {len(positions)}")
    print(f"未平仓总价值: {open_value:.2f} USDC")
    print(f"未平仓浮动PnL: {open_cash_pnl:.2f} USDC")
    
    if in_signals:
        print(f"\nSignals 记录:")
        print(f"  Slice: {in_signals['slice']}")
        print(f"  Final PnL (MTM): {in_signals['final_pnl']:.2f}")
        print(f"  Realized PnL: {in_signals['realized_pnl']:.2f}")
        print(f"  差额 (未实现): {in_signals['final_pnl'] - in_signals['realized_pnl']:.2f}")
        print(f"  Max DD: {in_signals['max_drawdown']:.2f}")
        print(f"  Score (MTM): {in_signals['score']:.4f}")
    
    if analysis['anomalies']:
        print("\n⚠️  异常警告:")
        for a in analysis['anomalies']:
            print(f"  - {a}")
    else:
        print("\n✅ 未发现明显异常")
    
    print(f"\nMark-to-Market 检查: {report['mark_to_market_check']}")
    
    return report

def main():
    # 读取 overall top 候选
    top_csv = ROOT / "overall_top_candidates_detailed.csv"
    if not top_csv.exists():
        print(f"错误: 找不到 {top_csv}")
        return
    
    with top_csv.open() as f:
        candidates = list(csv.DictReader(f))
    
    # 取前 10 名
    top10 = candidates[:10]
    
    reports = []
    
    for c in top10:
        label = c["label"]
        user = c["user"]
        try:
            rpt = validate_candidate(label, user)
            reports.append(rpt)
        except Exception as e:
            print(f"[error] 验证 {label} 失败: {e}")
            import traceback; traceback.print_exc()
    
    # 保存综合报告
    report_path = ROOT / f"validation_report_top{len(reports)}.json"
    report_path.write_text(json.dumps(reports, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n{'='*80}\n完整验证报告已保存到: {report_path}\n{'='*80}")

if __name__ == "__main__":
    main()
