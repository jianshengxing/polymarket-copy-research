#!/usr/bin/env python3
"""分析前两名候选的异常交易，列出具体记录并解释如何验证。"""

import csv
import json
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent

# 加载 review 数据
review = json.loads((ROOT / "detailed_review_top30.json").read_text())

# 前两名候选
top2 = [r for r in review if r["rank"] in [1, 2]]

for cand in top2:
    print("\n" + "="*100)
    print(f"Candidate #{cand['rank']}: {cand['label'][:20]}...")
    print(f"Realized PnL: {cand['signals_metrics']['realized_pnl']:.2f} USDC")
    print(f"Total trades: {cand['trades_fetched']}, Unique markets: {cand['anomaly_analysis']['unique_markets']}")
    print(f"Anomalies count: {len(cand['anomaly_analysis']['anomalies'])}")
    print("-"*100)
    
    # 列出异常详情
    anomalies = cand["anomaly_analysis"]["anomalies"]
    details = cand["anomaly_analysis"]["details"]
    
    print("\n【异常列表】")
    for i, a in enumerate(anomalies, 1):
        print(f"  {i}. {a}")
    
    # 按类型分组
    print("\n【异常类型统计】")
    type_counts = {}
    for d in details:
        t = d["type"]
        type_counts[t] = type_counts.get(t, 0) + 1
    for t, cnt in sorted(type_counts.items(), key=lambda x: -x[1]):
        print(f"  - {t}: {cnt} 个市场")
    
    # 尝试读取对应的 CSV 文件，展示具体交易样本
    csv_path = ROOT / f"review_trades_{cand['rank']}_{cand['label'][:12]}.csv"
    if csv_path.exists():
        print(f"\n【交易流水样本】 ({csv_path.name})")
        with csv_path.open() as f:
            reader = list(csv.DictReader(f))
            total = len(reader)
            print(f"  总交易笔数: {total}")
            
            # 按市场分组，找出有交替模式的市场
            markets = {}
            for row in reader:
                m = row["market"]
                if m not in markets:
                    markets[m] = []
                markets[m].append({
                    "ts": row["datetime_utc"],
                    "side": row["side"],
                    "size": float(row["size"]),
                    "price": float(row["price"]),
                    "notional": float(row["notional"]),
                })
            
            # 找出 top 3 交易最频繁的市场
            top_markets = sorted(markets.items(), key=lambda x: len(x[1]), reverse=True)[:3]
            print("\n  最活跃的 3 个市场:")
            for m, trades in top_markets:
                print(f"\n  → {m} ({len(trades)} 笔)")
                # 检查买卖交替
                flips = 0
                last_side = None
                for t in trades:
                    if last_side and t["side"] != last_side:
                        flips += 1
                    last_side = t["side"]
                flip_ratio = flips / len(trades) if trades else 0
                print(f"    买卖交替: {flips}/{len(trades)} ({flip_ratio*100:.1f}%)")
                # 显示前 5 笔交易样本
                print("    样本交易:")
                for i, t in enumerate(trades[:5], 1):
                    print(f"      {i}. {t['ts']} | {t['side']:4} | size={t['size']:.4f} price={t['price']:.4f} notional={t['notional']:.2f}")
                if len(trades) > 5:
                    print(f"      ... 还有 {len(trades)-5} 笔")
            
            # 检查是否存在完全相同交易（对敲嫌疑）
            print("\n  潜在对敲检测 (相同 market+size+price 的买卖对):")
            key_counts = {}
            for m, m_trades in markets.items():
                for t in m_trades:
                    key = (m, round(t["size"], 2), round(t["price"], 4), t["side"])
                    # 我们需要找相反方向但相同 size/price 的
                    opp_key = (m, round(t["size"], 2), round(t["price"], 4), "BUY" if t["side"] == "SELL" else "SELL")
                    if opp_key in key_counts:
                        print(f"    ⚠️  发现对敲嫌疑: {m} size={t['size']:.2f} price={t['price']:.4f} （{t['side']} vs {key_counts[opp_key]['side']}）")
                    key_counts[key] = {"ts": t["ts"], "side": t["side"]}
            
            # 时间间隔分析
            print("\n  时间间隔分析:")
            times = [datetime.fromisoformat(t["datetime_utc"].replace("Z", "+00:00")) for t in reader]
            times.sort()
            if len(times) > 1:
                min_gap = min((times[i+1] - times[i]).total_seconds() for i in range(len(times)-1))
                max_gap = max((times[i+1] - times[i]).total_seconds() for i in range(len(times)-1))
                print(f"    最小间隔: {min_gap:.3f}s")
                print(f"    最大间隔: {max_gap/60:.1f} min")
                if min_gap < 0.1:
                    print(f"    ⚠️  存在毫秒级密集交易！")
    
    print("\n" + "="*100)
    print("【如何验证这些异常】")
    print("-"*100)
    print("""
1. 买卖交替频繁 (frequent_flip):
   - 现象：同一市场在短时间内 BUY/SELL 交替出现，交替率 >50%
   - 正常情况：一般在有明确趋势的持仓中方向一致，平仓后反向开仓不会如此频繁
   - 验证方法：
     a) 查看该市场的时间序列：如果同一价格区间内频繁切换方向，可能是刷单
     b) 计算净盈亏：如果买卖交替但 net position 接近 0，却产生大量手续费损失 → 刷单
     c) 检查交易时间：是否集中在几分钟内？如果是，可疑

2. 交易时间间隔极短 (ultra_frequent):
   - 现象：最小间隔 < 0.1 秒（甚至 0.0 秒，可能数据聚合问题）
   - 正常情况：人工交易至少秒级；机器人也可能有合理间隔
   - 验证方法：
     a) 导出精确时间戳，计算所有间隔的分布
     b) 如果大量交易间隔 < 10ms，基本确定是刷单机器人
     c) 检查这些交易是否集中在某些特定 market（如果是，针对性刷单）

3. 对敲检测 (potential_wash):
   - 现象：同一 market 出现相同 size + 相同 price + 相反 side 的交易
   - 正常情况：自成交（self-trade）在流动性不足时可能发生，但频率不应高
   - 验证方法：
     a) 检查这些交易的 txId：如果链上显示相同 sender/receiver（或相同地址对），则是自成交
     b) 计算净效果：自成交不改变净头寸，只消耗手续费
     c) 如果大量存在 → 刷单或操纵

4. txId 缺失:
   - 现象：API 未返回交易哈希
   - 影响：无法直接在 Etherscan 等平台验证
   - 应对：
     a) 通过 wallet address + timestamp + size 在 Polymarket 历史订单中搜索（如果有前端）
     b) 联系 Polymarket API 支持，要求提供完整数据
     c) 作为风险因素：数据完整性存疑，评分打折

5. 市场分散度过高:
   - 现象：涉及 500+ 市场（本候选 Rank 1: 605 市场，Rank 2: 470 市场）
   - 正常策略：专注少数领域（如体育、加密、政治）
   - 可疑点：如果 realized 高但覆盖面太广，可能是统计数据而非可复现策略
     """)
    
    print("\n【综合判断建议】")
    print("""
- 如果异常主要是"买卖交替频繁" + "时间间隔短" → 高风险（刷单）
- 如果异常集中在少数市场且 realized 高 → 可能是高频策略，需要小资金试运行
- 如果"对敲"明确存在 → 立即剔除（操纵行为）
- 综合考虑：realized PnL、DD%、异常程度、交易笔数、市场数
    """)
