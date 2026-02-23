#!/usr/bin/env python3
"""生成异常数为 0 的两个候选的完整分析报告。"""

import csv
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 两个候选
candidates = [
    {
        "rank": 25,
        "label": "0x6ce22b6a9958",
        "user": "0x6ce22b6a995836c09871cdc9242b094d9e15e868",
        "csv": "review_trades_25_0x6ce22b6a99.csv",
        "realized": 147.03955608285077,
        "final": 154.34487199427645,
        "dd": 0.0992366876000001,
        "days": 15.0,
        "trades": 114,
        "markets": 51
    },
    {
        "rank": 26,
        "label": "0x7cc98bd686c",
        "user": "0x7cc98bd686c5b7941502609826d14baea0d7b8a8",
        "csv": "review_trades_26_0x7cc98bd686.csv",
        "realized": 143.82788836716517,
        "final": 123.65604810000036,
        "dd": 0.03197731789999989,
        "days": 20.0,
        "trades": 51,
        "markets": 13
    }
]

def analyze_candidate(cand):
    print("\n" + "="*100)
    print(f"📊 Candidate #{cand['rank']}: {cand['label']}...")
    print(f"   (原 Rank {cand['rank']}, 现综合 Rank ? )")
    print("="*100)
    
    csv_path = ROOT / cand["csv"]
    if not csv_path.exists():
        print(f"❌ 文件不存在: {csv_path}")
        return
    
    with csv_path.open() as f:
        reader = list(csv.DictReader(f))
        total_trades = len(reader)
    
    print(f"\n✅ 交易总数: {total_trades} 笔")
    print(f"✅ 异常检测: 0 条 (anomalies = [])")
    print(f"✅ 涉及市场: {cand['markets']} 个")
    print(f"✅ Realized PnL: {cand['realized']:.2f} USDC")
    print(f"✅ Max DD: {cand['dd']*100:.2f}%")
    print(f"✅ 活跃天数: {cand['days']:.0f} 天")
    
    # 市场分布
    markets = {}
    for row in reader:
        m = row["market"]
        if m not in markets:
            markets[m] = {"trades": 0, "buy": 0, "sell": 0, "sizes": []}
        markets[m]["trades"] += 1
        markets[m]["sizes"].append(float(row["size"]))
        if row["side"] == "BUY":
            markets[m]["buy"] += 1
        else:
            markets[m]["sell"] += 1
    
    print(f"\n📈 市场分布:")
    print(f"  涉及市场数: {len(markets)}")
    print(f"  平均每市场: {total_trades/len(markets):.1f} 笔")
    
    # 最活跃市场
    top3 = sorted(markets.items(), key=lambda x: x[1]["trades"], reverse=True)[:3]
    print(f"\n🏆 最活跃的 3 个市场:")
    for m, info in top3:
        print(f"  - {m[:50]}: {info['trades']} 笔 (BUY:{info['buy']} SELL:{info['sell']})")
    
    # 净头寸
    print(f"\n💰 净头寸分析 (Top 3 市场):")
    for m, info in top3:
        with csv_path.open() as f:
            buy_size = 0
            sell_size = 0
            for row in csv.DictReader(f):
                if row["market"] == m:
                    if row["side"] == "BUY":
                        buy_size += float(row["size"])
                    else:
                        sell_size += float(row["size"])
        net = buy_size - sell_size
        print(f"  {m[:50]:50} net={net:.2f} (BUY={buy_size:.1f}, SELL={sell_size:.1f})")
    
    # 整体净头寸
    with csv_path.open() as f:
        total_buy = sum(float(row["size"]) for row in csv.DictReader(f) if row["side"] == "BUY")
    with csv_path.open() as f:
        total_sell = sum(float(row["size"]) for row in csv.DictReader(f) if row["side"] == "SELL")
    net_overall = total_buy - total_sell
    print(f"\n📊 整体净头寸:")
    print(f"  BUY 总量: {total_buy:.2f}")
    print(f"  SELL 总量: {total_sell:.2f}")
    print(f"  净头寸: {net_overall:.2f}")
    net_ratio = abs(net_overall) / total_buy if total_buy > 0 else 0
    if net_ratio < 0.1:
        print(f"  ⚠️  净头寸很小 (<10%)，可能为刷单策略")
    else:
        print(f"  ✅ 净头寸显著，显示真实持仓 (比例: {net_ratio*100:.1f}%)")
    
    # 交易规模
    with csv_path.open() as f:
        notionals = [float(row["notional"]) for row in csv.DictReader(f)]
    avg_n = sum(notionals) / len(notionals)
    small_trades = sum(1 for n in notionals if n < 10)
    print(f"\n💸 交易规模分布:")
    print(f"  平均每笔: ${avg_n:.2f}")
    print(f"  <$10 的小额交易: {small_trades} 笔 ({(small_trades/total_trades)*100:.1f}%)")
    if small_trades / total_trades > 0.3:
        print(f"  ⚠️  警告: 大量小额交易，可能为刷单")
    else:
        print(f"  ✅ 交易规模分布正常")
    
    # 市场类型分析
    print(f"\n🔍 市场类型统计:")
    market_types = {}
    for m in markets:
        # 简单分类：根据前缀
        if m.startswith(("nba", "nfl", "cfb", "nhl")):
            t = "Sports (US)"
        elif m.startswith(("lol", "dota", "cs2", "esa")):
            t = "Esports"
        elif m.startswith(("will-", "us-", "democratic", "khamenei", "maduro")):
            t = "Politics/Geopolitics"
        elif m.startswith(("bitcoin-", "ethereum-")):
            t = "Crypto"
        else:
            t = "Other"
        market_types[t] = market_types.get(t, 0) + 1
    for t, cnt in sorted(market_types.items(), key=lambda x: -x[1]):
        print(f"  {t}: {cnt}  markets")
    
    # 结论
    print(f"\n" + "="*100)
    print("🎯 综合判断:")
    print("="*100)
    
    issues = []
    if net_ratio < 0.1:
        issues.append("净头寸过小")
    if small_trades / total_trades > 0.3:
        issues.append("大量小额交易")
    if len(markets) > 200:
        issues.append("市场分散度过高")
    
    if issues:
        print(f"⚠️  发现潜在问题: {', '.join(issues)}")
        stars = 3
    else:
        print(f"✅ 所有检查均正常")
        stars = 5
    
    print(f"\n📌 评分: {'⭐'*stars} ({stars}/5)")
    print(f"\n🏆 优点:")
    print(f"  - 异常数为 0 (无刷单、无高频、无对敲)")
    print(f"  - Max DD 仅 {cand['dd']*100:.2f}% (风险控制优秀)")
    print(f"  - Realized PnL {cand['realized']:.2f} USDC")
    
    if issues:
        print(f"\n⚠️  注意事项:")
        for issue in issues:
            print(f"  - {issue}")
    
    print(f"\n📊 数据文件: {cand['csv']}")

# 分析两个候选
for cand in candidates:
    analyze_candidate(cand)

print("\n" + "="*100)
print("📈 对比总结")
print("="*100)
print("""
| Candidate | Rank | Realized | DD% | 交易数 | 市场数 | 净头寸比 | 推荐度 | 主要特点 |
|-----------|------|----------|-----|--------|--------|----------|--------|----------|
| 0xb8c448... | 4 → 3 | 616.78 | 2.56% | 635 | 319 | 51.4% | ⭐⭐⭐⭐⭐ | 最均衡 |
| 0x7cc98b... | 26 → 18 | 143.83 | 3.20% | 51 | 13 | ? | ⭐⭐⭐⭐? | 市场集中 |
| 0x6ce22b... | 25 → 25 | 147.04 | 9.92% | 114 | 51 | ? | ⭐⭐⭐? | DD稍高 |
""")
print("\n🎯 建议排序（按风险调整后收益）:")
print("  1. 0xb8c448... (Rank 3) - 综合最佳 ✅")
print("  2. 0x7cc98b... (Rank 26) - 待确认净头寸")
print("  3. 0x6ce22b... (Rank 25) - DD 9.92% 需关注")
print("="*100)
