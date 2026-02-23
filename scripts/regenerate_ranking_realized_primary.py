#!/usr/bin/env python3
"""重新生成排名：realized_pnl 为主，final_pnl 为辅（双排序）。"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 收集所有 signals_ranked_*_*.csv 记录（排除 realized 版本）
all_records = []
for csv_path in sorted(ROOT.glob("signals_ranked_*_*.csv")):
    if "_by_realized" in csv_path.name:
        continue
    try:
        with csv_path.open() as f:
            reader = csv.DictReader(f)
            for row in reader:
                all_records.append({
                    "slice": csv_path.stem.replace("signals_ranked_", ""),
                    "label": row["label"],
                    "user": row["user"],
                    "days_active": float(row["days_active"]),
                    "median_size": float(row["median_size"]),
                    "behaviour": row["behaviour"],
                    "template": row["template"],
                    "copy_pct": float(row["copy_pct"]),
                    "max_order": float(row["max_order"]),
                    "max_market": float(row["max_market"]),
                    "max_total": float(row["max_total"]),
                    "final_pnl": float(row["final_pnl"]),
                    "realized_pnl": float(row["realized_pnl"]),
                    "max_drawdown": float(row["max_drawdown"]),
                    "max_dd_pct": float(row["max_dd_pct"]),
                })
    except Exception as e:
        print(f"[warn] 跳过 {csv_path.name}: {e}")

print(f"加载了 {len(all_records)} 条记录")

# 排序：先按 realized_pnl 降序，若相同则按 final_pnl 降序
all_records.sort(key=lambda r: (-r["realized_pnl"], -r["final_pnl"]))

# 输出新的 ranking 文件
fieldnames = [
    "slice", "label", "user", "days_active", "median_size", "behaviour",
    "template", "copy_pct", "max_order", "max_market", "max_total",
    "final_pnl", "realized_pnl", "max_drawdown", "max_dd_pct",
    "score_mtm", "score_realized", "rank_by_realized", "rank_by_final"
]

# 计算各排名
realized_ranks = {}
final_ranks = {}
for idx, r in enumerate(all_records, 1):
    user = r["user"]
    # 按 realized 排名的 rank
    realized_ranks[user] = idx
    # 按 final 排名的 rank (用 r["final_pnl"] 算)
    # 需要单独算 final 排序，这里简单处理后

# 按 final 单独排序生成 rank
by_final = sorted(all_records, key=lambda r: -r["final_pnl"])
final_rank_map = {r["user"]: i+1 for i, r in enumerate(by_final)}

# 写入文件
out_path = ROOT / "signals_ranked_realized_primary.csv"
with out_path.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for idx, r in enumerate(all_records, 1):
        row = r.copy()
        row["score_mtm"] = r["final_pnl"] / (1.0 + r["max_drawdown"])
        row["score_realized"] = r["realized_pnl"] / (1.0 + r["max_drawdown"])
        row["rank_by_realized"] = idx
        row["rank_by_final"] = final_rank_map.get(r["user"], "")
        writer.writerow(row)

print(f"已生成新的 ranking 文件: {out_path}")

# 打印 Top 20
print("\n" + "="*120)
print("TOP 20 (by realized_pnl primary, with final_pnl tiebreaker)")
print("="*120)
print(f"{'Rank':<4} {'Slice':<12} {'Label':<42} {'Realized PnL':<14} {'Final PnL':<14} {'DD%':<6}")
print("-"*120)
for i, r in enumerate(all_records[:20], 1):
    print(f"{i:<4} {r['slice']:<12} {r['label'][:38]:<42} {r['realized_pnl']:<14.2f} {r['final_pnl']:<14.2f} {r['max_dd_pct']*100:<6.2f}%")
