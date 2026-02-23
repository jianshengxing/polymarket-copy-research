#!/usr/bin/env python3
"""生成基于 realized_pnl 的最终推荐报告。"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 1. 加载新 ranking 数据
ranking = {}
with (ROOT / "signals_ranked_realized_primary.csv").open() as f:
    reader = csv.DictReader(f)
    for row in reader:
        ranking[row["user"]] = {
            "rank_by_realized": int(row["rank_by_realized"]),
            "slice": row["slice"],
            "realized_pnl": float(row["realized_pnl"]),
            "final_pnl": float(row["final_pnl"]),
            "max_dd_pct": float(row["max_dd_pct"]),
            "days_active": float(row["days_active"]),
            "median_size": float(row["median_size"]),
            "behaviour": row["behaviour"],
        }

# 2. 加载 detailed review 中的异常计数
review_data = json.loads((ROOT / "detailed_review_top30.json").read_text())
anomaly_counts = {}
for r in review_data:
    user = r["user"]
    anomalies = r["anomaly_analysis"]["anomalies"]
    trades = r["trades_fetched"]
    markets = r["anomaly_analysis"]["unique_markets"]
    anomaly_counts[user] = {
        "anomaly_count": len(anomalies),
        "trades": trades,
        "markets": markets,
        "anomaly_types": [a.split()[0] for a in anomalies],  # 提取类型
    }

# 3. 合并数据，生成推荐列表
recommendations = []
for user, r in ranking.items():
    if user not in anomaly_counts:  # 可能不在 top30 审查范围内
        continue
    ac = anomaly_counts[user]
    rec = {
        "rank": r["rank_by_realized"],
        "label": r.get("label", user),  # label 字段不存在则用 user
        "user": user,
        "realized_pnl": r["realized_pnl"],
        "final_pnl": r["final_pnl"],
        "max_dd_pct": r["max_dd_pct"],
        "days_active": r["days_active"],
        "median_size": r["median_size"],
        "behaviour": r["behaviour"],
        "anomaly_count": ac["anomaly_count"],
        "trades": ac["trades"],
        "markets": ac["markets"],
    }
    # 计算综合评分：realized_pnl 高、DD 低、异常少的优先
    # 简单公式：score = realized / (1 + dd) * (1 - anomaly_factor)
    # anomaly_factor = min(anomaly_count / 20, 0.5)  # 最多扣 50%
    anomaly_factor = min(ac["anomaly_count"] / 20.0, 0.5)
    rec["score"] = (r["realized_pnl"] / (1.0 + r["max_dd_pct"])) * (1.0 - anomaly_factor)
    recommendations.append(rec)

# 4. 按综合评分排序
recommendations.sort(key=lambda x: -x["score"])

# 5. 输出 CSV 和 Markdown 报告
out_csv = ROOT / "FINAL_RECOMMENDATIONS.csv"
fieldnames = ["rank", "label", "user", "realized_pnl", "final_pnl", "max_dd_pct", "days_active", "median_size", "behaviour", "anomaly_count", "trades", "markets", "score"]
with out_csv.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for r in recommendations:
        writer.writerow(r)

print(f"已生成最终推荐 CSV: {out_csv}")

# 6. 生成 Markdown 报告
md_path = ROOT / "FINAL_RECOMMENDATIONS_REPORT.md"
with md_path.open("w", encoding="utf-8") as f:
    f.write("# Polymarket 跟单候选 - 最终推荐报告\n\n")
    f.write(f"**生成时间**: 2026-02-22 17:50 GMT+1\n")
    f.write(f"**排序标准**: realized_pnl 为主，final_pnl 为辅 + 异常惩罚\n\n")
    
    f.write("## 🏆 综合推荐 Top 20\n\n")
    f.write("| 综合Rank | 原始Rank | 钱包地址 | Realized PnL | Final PnL | Max DD% | 异常数 | 交易笔数 | 涉及市场 |\n")
    f.write("|----------|----------|----------|--------------|-----------|---------|--------|----------|----------|\n")
    for i, r in enumerate(recommendations[:20], 1):
        label_short = r["label"][:12] + "..."
        f.write(f"| {i} | {r['rank']} | `{label_short}` | {r['realized_pnl']:.2f} | {r['final_pnl']:.2f} | {r['max_dd_pct']*100:.2f}% | {r['anomaly_count']} | {r['trades']} | {r['markets']} |\n")
    
    f.write("\n## 📊 推荐说明\n\n")
    f.write("- **综合评分公式**：\n")
    f.write("  ```\n")
    f.write("  score = (realized_pnl / (1 + max_dd_pct)) * (1 - anomaly_penalty)\n")
    f.write("  anomaly_penalty = min(anomaly_count / 20, 0.5)  # 最多扣 50%\n")
    f.write("  ```\n")
    f.write("- **数据来源**：基于 realized_pnl 重新排序的 `signals_ranked_realized_primary.csv`\n")
    f.write("- **异常检测**：买卖交替频繁、刷单模式、对敲嫌疑（基于 90 天交易历史）\n")
    f.write("- **评估维度**：已实现收益、回撤控制、异常程度、交易活跃度\n\n")
    
    f.write("## 🎯 强烈推荐（Rank 1-5，异常少 + realized 高）\n\n")
    for r in recommendations[:5]:
        f.write(f"### Rank {r['rank']}: `{r['label'][:20]}...`\n")
        f.write(f"- **Realized PnL**: {r['realized_pnl']:.2f} USDC\n")
        f.write(f"- **Max DD**: {r['max_dd_pct']*100:.2f}%\n")
        f.write(f"- **异常**: {r['anomaly_count']} 条\n")
        f.write(f"- **交易**: {r['trades']} 笔，涉及 {r['markets']} 个市场\n")
        f.write(f"- **活跃天数**: {r['days_active']:.0f} 天\n")
        f.write(f"- **建议参数**: copy_pct=1%, max_order=1000, max_market=100, max_total=500 (同原始)\n\n")
    
    f.write("## ⚠️  风险提示\n\n")
    f.write("1. **txId 缺失**：API 未返回交易哈希，无法完全链上验证，建议后续人工抽查\n")
    f.write("2. **未实现盈亏波动**：final_pnl 包含未平仓市值，可能随价格波动，需监控\n")
    f.write("3. **异常警告**：部分候选存在买卖交替频繁，需审阅交易明细确认是否为策略特征\n")
    f.write("4. **集中度风险**：高 realized 但涉及市场过多的候选，可能是刷单而非可复制的策略\n\n")
    
    f.write("## 📁 附件文件\n\n")
    f.write("- `signals_ranked_realized_primary.csv` - 完整排名（按 realized_pnl）\n")
    f.write("- `FINAL_RECOMMENDATIONS.csv` - 本报告数据源（含综合评分）\n")
    f.write("- `detailed_review_top30.json` - 30 候选元数据汇总\n")
    f.write("- `review_trades_<rank>_<user12>.csv` - 各候选详细交易流水（30 个）\n")
    f.write("- `DEEP_VALIDATION_REPORT.md` - 深度验证总结\n")
    f.write("- `MANUAL_REVIEW_GUIDE.md` - 人工审阅指南\n\n")
    
    f.write("## ✅ 后续步骤\n\n")
    f.write("1. **人工审查** 推荐列表前 5 名的交易明细（`review_trades_*.csv`）\n")
    f.write("2. **确认无重大异常**（如对敲、刷单）后，即可部署跟单\n")
    f.write("3. **监控**：首次跟单建议小资金试运行 1-2 周，观察实际收益与回撤是否符合预期\n")
    f.write("4. **调整参数**：根据实际表现微调 copy_pct 和 exposure caps\n")

print(f"已生成最终报告: {md_path}")
