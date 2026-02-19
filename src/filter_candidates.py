#!/usr/bin/env python3
"""从 trader_summary_90d.csv 中做“行为粗筛”，生成候选 trader 集合。

逻辑：
- 从 trader_summary_90d.csv 读取所有 trader 行为画像
- 粗筛条件（可调）：
  - behaviour_type in {sustained, burst_hf}
  - days_active_90d >= min_days
  - min_median <= median_usdc_size <= max_median
  - open_cashPnl_sum 不极端恶化（例如 > min_open_pnl）
- 按一个简单的行为评分排序：
  score_behaviour = w1 * days_active_90d_norm - w2 * neg_open_pnl_norm
- 取前 N 个写入 traders_candidates.json：
  [ {"label": ..., "address": ...}, ... ]

后续可用：
  python pipeline.py full-scan --source traders_candidates.json ...
来对这批候选跑模板回测 + 信号打分。
"""

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default="trader_summary_90d.csv")
    ap.add_argument("--out", default="traders_candidates.json")
    ap.add_argument("--top-n", type=int, default=150)
    ap.add_argument("--min-days", type=float, default=5.0)
    ap.add_argument("--min-median", type=float, default=10.0)
    ap.add_argument("--max-median", type=float, default=1000.0)
    ap.add_argument("--min-open-pnl", type=float, default=-200000.0, help="排除 open_cashPnl_sum 低于此值的极端深亏账号")
    args = ap.parse_args()

    summary_path = ROOT / args.summary
    if not summary_path.exists():
        raise SystemExit(f"summary file not found: {summary_path}")

    candidates = []
    with summary_path.open() as f:
        reader = csv.DictReader(f)
        for row in reader:
            behaviour = (row.get("behaviour_type") or row.get("behaviour") or "").strip()
            if behaviour not in {"sustained", "burst_hf"}:
                continue
            try:
                days_active = float(row.get("days_active_90d") or 0)
                median_size = float(row.get("median_usdc_size") or 0)
                open_pnl = float(row.get("open_cashPnl_sum") or 0)
            except Exception:
                continue
            if days_active < args.min_days:
                continue
            if not (args.min_median <= median_size <= args.max_median):
                continue
            if open_pnl < args.min_open_pnl:
                # 极端深亏过滤掉
                continue
            label = (row.get("label") or row.get("user") or "").strip()
            user = (row.get("user") or row.get("address") or "").strip()
            if not user:
                continue
            candidates.append({
                "label": label or user,
                "address": user,
                "behaviour": behaviour,
                "days_active": days_active,
                "median_size": median_size,
                "open_pnl": open_pnl,
            })

    if not candidates:
        print("[info] no candidates after behaviour filter")
        return

    # 简单归一化 + 行为评分：偏向 days_active 高、open_pnl 不太负
    max_days = max(c["days_active"] for c in candidates) or 1.0
    min_open = min(c["open_pnl"] for c in candidates)
    max_open = max(c["open_pnl"] for c in candidates)
    open_range = max_open - min_open or 1.0

    for c in candidates:
        days_norm = c["days_active"] / max_days
        # open_pnl 越大（越不亏/更盈）越好
        open_norm = (c["open_pnl"] - min_open) / open_range
        # 行为评分：0.7 * 活跃度 + 0.3 * open_pnl 状态
        c["behaviour_score"] = 0.7 * days_norm + 0.3 * open_norm

    candidates.sort(key=lambda c: -c["behaviour_score"])
    top = candidates[: args.top_n]

    out_path = ROOT / args.out
    out_path.write_text(json.dumps([{"label": c["label"], "address": c["address"]} for c in top], indent=2), encoding="utf-8")

    print(f"[info] behaviour-filtered candidates: {len(candidates)}; wrote top {len(top)} to {out_path}")


if __name__ == "__main__":
    main()
