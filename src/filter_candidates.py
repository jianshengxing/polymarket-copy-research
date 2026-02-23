#!/usr/bin/env python3
"""Filter trader summary to generate candidate set with Stage 1 skip logic.

Logic:
- Read from trader_summary.csv
- Filter conditions (configurable):
  - behaviour_type in {sustained, burst_hf}
  - days_active >= min_days
  - min_median <= median_usdc_size <= max_median
  - open_cashPnl_sum >= min_open_pnl
- Stage 1 skip conditions:
  - open_cashPnl_sum < MAX_OPEN_PNL (-5000)
  - trades < MIN_TRADES_STAGE1 (20)
- Score by behaviour and rank
- Output traders_candidates.json

Usage:
  python -m src.filter_candidates --summary trader_summary.csv --out traders_candidates.json
"""

import argparse
import csv
import json
from pathlib import Path

from src.config import (
    MAX_OPEN_PNL,
    MIN_TRADES_STAGE1,
    append_skip_record,
    skip_filename,
)

ROOT = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default="trader_summary.csv")
    ap.add_argument("--out", default="traders_candidates.json")
    ap.add_argument("--days", type=int, default=None, help="Days window for context")
    ap.add_argument("--top-n", type=int, default=150)
    ap.add_argument("--min-days", type=float, default=5.0)
    ap.add_argument("--min-median", type=float, default=10.0)
    ap.add_argument("--max-median", type=float, default=1000.0)
    ap.add_argument("--min-open-pnl", type=float, default=-200000.0)
    ap.add_argument("--skip-file", default=None, help="Path to skipped_traders.csv")
    args = ap.parse_args()

    summary_path = ROOT / args.summary
    if not summary_path.exists():
        raise SystemExit(f"summary file not found: {summary_path}")

    skip_path = ROOT / (args.skip_file or skip_filename())
    candidates = []
    skipped_count = 0

    with summary_path.open() as f:
        reader = csv.DictReader(f)
        for row in reader:
            behaviour = (
                row.get("behaviour_type") or row.get("behaviour") or ""
            ).strip()
            if behaviour not in {"sustained", "burst_hf"}:
                continue
            try:
                days_active = float(
                    row.get("days_active") or row.get("days_active_90d") or 0
                )
                median_size = float(row.get("median_usdc_size") or 0)
                open_pnl = float(row.get("open_cashPnl_sum") or 0)
                trades = int(row.get("trades") or row.get("trades_90d") or 0)
            except Exception:
                continue

            label = (row.get("label") or row.get("user") or "").strip()
            user = (row.get("user") or row.get("address") or "").strip()
            if not user:
                continue

            skip_reasons = []
            if open_pnl < MAX_OPEN_PNL:
                skip_reasons.append(f"open_pnl={open_pnl:.2f} < {MAX_OPEN_PNL}")
            if trades < MIN_TRADES_STAGE1:
                skip_reasons.append(f"trades={trades} < {MIN_TRADES_STAGE1}")

            if skip_reasons:
                append_skip_record(
                    skip_path,
                    {
                        "user": user,
                        "label": label,
                        "stage": "stage1",
                        "reason": "; ".join(skip_reasons),
                        "days": args.days or 0,
                        "open_pnl": open_pnl,
                        "trade_count": trades,
                        "copied_trades": 0,
                        "max_dd": 0.0,
                        "max_dd_pct": 0.0,
                        "final_pnl": 0.0,
                    },
                )
                skipped_count += 1
                continue

            if days_active < args.min_days:
                continue
            if not (args.min_median <= median_size <= args.max_median):
                continue
            if open_pnl < args.min_open_pnl:
                continue

            candidates.append(
                {
                    "label": label or user,
                    "address": user,
                    "behaviour": behaviour,
                    "days_active": days_active,
                    "median_size": median_size,
                    "open_pnl": open_pnl,
                }
            )

    if not candidates:
        print(f"[info] no candidates after behaviour filter; skipped: {skipped_count}")
        return

    max_days = max(c["days_active"] for c in candidates) or 1.0
    min_open = min(c["open_pnl"] for c in candidates)
    max_open = max(c["open_pnl"] for c in candidates)
    open_range = max_open - min_open or 1.0

    for c in candidates:
        days_norm = c["days_active"] / max_days
        open_norm = (c["open_pnl"] - min_open) / open_range
        c["behaviour_score"] = 0.7 * days_norm + 0.3 * open_norm

    candidates.sort(key=lambda c: -c["behaviour_score"])
    top = candidates[: args.top_n]

    out_path = ROOT / args.out
    out_path.write_text(
        json.dumps(
            [{"label": c["label"], "address": c["address"]} for c in top], indent=2
        ),
        encoding="utf-8",
    )

    print(
        f"[info] candidates: {len(candidates)}, skipped: {skipped_count}; wrote top {len(top)} to {out_path}"
    )


if __name__ == "__main__":
    main()
