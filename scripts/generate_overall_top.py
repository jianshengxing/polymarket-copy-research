#!/usr/bin/env python3
"""汇总所有区间的 top candidates，生成 overall top 20 榜单。"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # Project root, not scripts dir

# 收集所有 signals_ranked_<start>_<end>.csv 的 top 1
all_top_candidates = []

for csv_path in sorted(ROOT.glob("signals_ranked_*_*.csv")):
    # 跳过 realized 版本
    if "_by_realized" in csv_path.name:
        continue
    try:
        with csv_path.open() as f:
            reader = csv.DictReader(f)
            header = next(reader)
            # 取分数最高的第一条记录
            first = next(reader)
            # 将字符串转换为适当类型
            record = {
                "label": first["label"],
                "user": first["user"],
                "days_active": float(first["days_active"]),
                "median_size": float(first["median_size"]),
                "final_pnl": float(first["final_pnl"]),
                "max_drawdown": float(first["max_drawdown"]),
                "max_dd_pct": float(first["max_dd_pct"]),
                "score": float(first["score"]),
                "slice": csv_path.stem.replace("signals_ranked_", ""),
            }
            all_top_candidates.append(record)
    except Exception as e:
        print(f"[warn] 跳过 {csv_path.name}: {e}")
        continue

print(f"收集到 {len(all_top_candidates)} 个区间的 top candidates")

# 按 score 排序，取 top 20
all_top_candidates.sort(key=lambda r: -r["score"])

# 输出到 overall_top_candidates.csv
out_path = ROOT / "overall_top_candidates.csv"
fieldnames = ["slice", "label", "user", "days_active", "median_size", "final_pnl", "max_drawdown", "max_dd_pct", "score"]
with out_path.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for r in all_top_candidates:
        writer.writerow({k: r[k] for k in fieldnames})

print(f"已保存 overall top {len(all_top_candidates)} 到 {out_path}")

# 打印 top 20 摘要
print("\n" + "="*80)
print("OVERALL TOP CANDIDATES (by score)")
print("="*80)
print(f"{'Rank':<4} {'Slice':<12} {'Label':<42} {'Score':<10} {'PnL':<12} {'DD%':<8}")
print("-"*80)
for idx, r in enumerate(all_top_candidates[:20], 1):
    print(f"{idx:<4} {r['slice']:<12} {r['label']:<42} {r['score']:<10.4f} {r['final_pnl']:<12.2f} {r['max_dd_pct']*100:<8.2f}%")
