#!/usr/bin/env python3
"""汇总所有区间的 top candidates（每个 slice 前3），生成 overall 排名。"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # Project root

# 收集所有 signals_ranked_<start>_<end>.csv 的 top 3
all_candidates = []

for csv_path in sorted(ROOT.glob("signals_ranked_*_*.csv")):
    if "_by_realized" in csv_path.name:
        continue
    try:
        with csv_path.open() as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            for i, row in enumerate(rows[:3]):  # top 3 per slice
                all_candidates.append({
                    "slice": csv_path.stem.replace("signals_ranked_", ""),
                    "rank_in_slice": i+1,
                    "label": row["label"],
                    "user": row["user"],
                    "days_active": float(row["days_active"]),
                    "median_size": float(row["median_size"]),
                    "final_pnl": float(row["final_pnl"]),
                    "max_dd_pct": float(row["max_dd_pct"]),
                    "score": float(row["score"]),
                })
    except Exception as e:
        print(f"[warn] 跳过 {csv_path.name}: {e}")
        continue

print(f"收集到 {len(all_candidates)} 条候选记录（23个区间 × 前3名）")

# 按 score 排序
all_candidates.sort(key=lambda r: -r["score"])

# 输出到 overall_top_candidates_detailed.csv
out_path = ROOT / "overall_top_candidates_detailed.csv"
fieldnames = ["slice", "rank_in_slice", "label", "user", "days_active", "median_size", "final_pnl", "max_dd_pct", "score"]
with out_path.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for r in all_candidates:
        writer.writerow(r)

print(f"已保存 detailed top candidates 到 {out_path}")

# 打印 top 20 摘要
print("\n" + "="*100)
print("OVERALL TOP 20 CANDIDATES (by score, across all slices)")
print("="*100)
print(f"{'Rank':<4} {'Slice':<12} {'#':<2} {'Label (truncated)':<38} {'Score':<10} {'PnL':<12} {'DD%':<8}")
print("-"*100)
for idx, r in enumerate(all_candidates[:20], 1):
    label_short = r["label"][:34] + "..." if len(r["label"]) > 37 else r["label"]
    print(f"{idx:<4} {r['slice']:<12} {r['rank_in_slice']:<2} {label_short:<38} {r['score']:<10.4f} {r['final_pnl']:<12.2f} {r['max_dd_pct']*100:<8.2f}%")

# 找出低回撤优质候选 (DD < 5% 且 score > 5)
print("\n" + "="*100)
print("LOW-DRAWDOWN QUALITY CANDIDATES (DD < 5% & score > 5)")
print("="*100)
low_dd = [r for r in all_candidates if r["max_dd_pct"] < 0.05 and r["score"] > 5]
low_dd.sort(key=lambda r: -r["score"])
print(f"Found {len(low_dd)} candidates")
print(f"{'Rank':<4} {'Slice':<12} {'#':<2} {'Label':<42} {'Score':<10} {'PnL':<12} {'DD%':<8}")
print("-"*100)
for idx, r in enumerate(low_dd, 1):
    print(f"{idx:<4} {r['slice']:<12} {r['rank_in_slice']:<2} {r['label']:<42} {r['score']:<10.4f} {r['final_pnl']:<12.2f} {r['max_dd_pct']*100:<8.2f}%")
