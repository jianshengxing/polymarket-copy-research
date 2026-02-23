#!/usr/bin/env python3
"""Polymarket copy-trading research pipeline CLI (v0).

Unifies the existing scripts into a single entry point:

  python pipeline.py describe --user 0xee50...
  python pipeline.py backtest-copy --user 0xee50... --copy-pct 5 --max-order 50 --max-market 75 --max-total 150
  python pipeline.py rank-sustained

This is a thin wrapper around:
- analyze_traders.py       → behaviour & risk summary
- copy_backtest.py         → strategy-level P&L + max drawdown
- trader_summary.csv       → precomputed per-trader stats

Future extensions:
- integrate wallet-level P&L API (if available)
- add combo backtests (baseline + multiple signals)
- add category / theme-level analysis
"""

import argparse
import csv
import json
import subprocess
import time
from pathlib import Path
from typing import List

from src.config import (
    DEFAULT_DAYS,
    MAX_DRAWDOWN_PCT,
    MIN_COPIED_TRADES,
    append_skip_record,
    skip_filename,
)

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent


def run_analyze_traders(source: str | None = None) -> None:
    script = ROOT / "analyze_traders.py"
    if not script.exists():
        raise SystemExit("analyze_traders.py not found in repo")

    traders_path = ROOT / "traders.json"
    backup_path = ROOT / "traders.json.bak"
    source_path = ROOT / (source or "traders.json")

    if source and not source_path.exists():
        raise SystemExit(f"source traders file not found: {source_path}")

    swapped = False
    try:
        if source and source_path != traders_path:
            if traders_path.exists():
                backup_path.write_text(traders_path.read_text(), encoding="utf-8")
            traders_path.write_text(source_path.read_text(), encoding="utf-8")
            swapped = True

        proc = subprocess.run(
            [
                "python3",
                "-m",
                "src.analyze_traders",
                "--source",
                source or "traders.json",
            ],
            cwd=PROJECT_ROOT,
        )
        if proc.returncode != 0:
            raise SystemExit(proc.returncode)
    finally:
        if swapped:
            if backup_path.exists():
                traders_path.write_text(backup_path.read_text(), encoding="utf-8")
                backup_path.unlink(missing_ok=True)

    summary = ROOT / "trader_summary.csv"
    if summary.exists():
        print(f"\n[info] trader summary updated: {summary}")


def cmd_describe(args: argparse.Namespace) -> None:
    summary = ROOT / "trader_summary.csv"
    if not summary.exists():
        print("[info] trader_summary.csv missing, running analyze_traders.py first...")
        run_analyze_traders(source=args.source)

    user = args.user.lower()
    found = False
    with summary.open() as f:
        reader = csv.DictReader(f)
        for row in reader:
            label = (row.get("label") or row.get("user") or "").strip()
            addr = (row.get("user") or row.get("address") or "").strip()
            if not addr:
                continue
            if addr.lower() == user or label.lower() == user:
                found = True
                print(f"\n=== Describe {label} ({addr}) ===")
                for k, v in row.items():
                    print(f"  {k}: {v}")
                break

    if not found:
        print(f"[warn] user {args.user} not found in trader_summary.csv")
        print("[hint] run: python pipeline.py refresh-summary")


def cmd_refresh_summary(args: argparse.Namespace) -> None:
    run_analyze_traders(source=args.source)


def cmd_backtest_copy(args: argparse.Namespace) -> None:
    cmd: List[str] = [
        "python3",
        "-m",
        "src.copy_backtest",
        "--user",
        args.user,
        "--days",
        str(args.days),
        "--copy-pct",
        str(args.copy_pct),
        "--max-order",
        str(args.max_order),
        "--max-market",
        str(args.max_market),
        "--max-total",
        str(args.max_total),
    ]
    subprocess.run(cmd, cwd=PROJECT_ROOT)


def cmd_rank_sustained(args: argparse.Namespace) -> None:
    summary = ROOT / "trader_summary.csv"
    if not summary.exists():
        print("[info] trader_summary.csv missing, running analyze_traders.py first...")
        run_analyze_traders()

    skip_path = ROOT / skip_filename()
    candidates = []
    with summary.open() as f:
        reader = csv.DictReader(f)
        for row in reader:
            behaviour = (
                row.get("behaviour_type") or row.get("behaviour") or ""
            ).strip()
            try:
                days_active = float(
                    row.get("days_active") or row.get("days_active_90d") or 0
                )
                median_size = float(row.get("median_usdc_size") or 0)
            except Exception:
                continue
            label = (row.get("label") or row.get("user") or "").strip()
            user = (row.get("user") or row.get("address") or "").strip()
            if not user:
                continue
            if behaviour not in {"sustained", "burst_hf"}:
                continue
            if days_active < args.min_days:
                continue
            if not (args.min_median <= median_size <= args.max_median):
                continue
            candidates.append((label, user, days_active, median_size, behaviour))

    print(
        f"Found candidate traders (sustained + burst_hf, size-filtered): {len(candidates)}"
    )
    for c in candidates[:10]:
        print("  ", c)

    def choose_template(ms: float) -> dict:
        if ms < 20:
            return {
                "id": "C",
                "copy_pct": 10.0,
                "max_order": 25.0,
                "max_market": 75.0,
                "max_total": 150.0,
            }
        if ms <= 200:
            return {
                "id": "A",
                "copy_pct": 5.0,
                "max_order": 50.0,
                "max_market": 75.0,
                "max_total": 150.0,
            }
        return {
            "id": "B",
            "copy_pct": 3.0,
            "max_order": 100.0,
            "max_market": 200.0,
            "max_total": 300.0,
        }

    results = []
    skipped_count = 0
    total_candidates = len(candidates)
    start_time = time.time()

    use_custom_params = all(
        [
            args.copy_pct is not None,
            args.max_order is not None,
            args.max_market is not None,
            args.max_total is not None,
        ]
    )

    print(f"\n[info] Backtesting {total_candidates} candidates...")
    if use_custom_params:
        print(
            f"[info] Using custom params: copy_pct={args.copy_pct}% max_order={args.max_order} max_market={args.max_market} max_total={args.max_total}"
        )

    for idx, (label, user, days_active, median_size, behaviour) in enumerate(
        candidates, 1
    ):
        if use_custom_params:
            tmpl = {
                "id": "CUSTOM",
                "copy_pct": args.copy_pct,
                "max_order": args.max_order,
                "max_market": args.max_market,
                "max_total": args.max_total,
            }
        else:
            tmpl = choose_template(median_size)

        elapsed = time.time() - start_time
        rate = idx / elapsed if elapsed > 0 else 0
        eta = (total_candidates - idx) / rate if rate > 0 else 0
        progress = f"[{idx}/{total_candidates}] ({idx / total_candidates * 100:.0f}%) ETA: {eta / 60:.1f}m"
        print(
            f"\n{progress} Backtesting {label} ({user}) template={tmpl['id']} median={median_size:.0f}"
        )
        cmd = [
            "python3",
            "-m",
            "src.copy_backtest",
            "--user",
            user,
            "--days",
            str(args.days),
            "--copy-pct",
            str(tmpl["copy_pct"]),
            "--max-order",
            str(tmpl["max_order"]),
            "--max-market",
            str(tmpl["max_market"]),
            "--max-total",
            str(tmpl["max_total"]),
            "--max-dd-pct",
            str(args.max_dd_pct),
            "--min-copied-trades",
            str(args.min_copied_trades),
            "--json-output",
        ]
        proc = subprocess.run(cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)

        try:
            res = json.loads(proc.stdout)
        except json.JSONDecodeError:
            print(f"  [warn] failed to parse JSON output")
            continue

        if res.get("skip", False):
            append_skip_record(
                skip_path,
                {
                    "user": user,
                    "label": label,
                    "stage": "stage2",
                    "reason": "; ".join(res.get("skip_reasons", [])),
                    "days": args.days,
                    "open_pnl": 0.0,
                    "trade_count": 0,
                    "copied_trades": res.get("copied_trades", 0),
                    "max_dd": res.get("max_drawdown", 0.0),
                    "max_dd_pct": res.get("max_dd_pct", 0.0),
                    "final_pnl": res.get("final_pnl", 0.0),
                },
            )
            skipped_count += 1
            print(f"  [SKIP] {', '.join(res.get('skip_reasons', []))}")
            continue

        final_pnl = res.get("final_pnl", 0)
        realized_pnl = res.get("realized_pnl", 0)
        max_dd = res.get("max_drawdown", 0)
        score_mtm = final_pnl / (1.0 + max_dd) if max_dd is not None else 0.0
        score_realized = realized_pnl / (1.0 + max_dd) if max_dd is not None else 0.0
        results.append(
            {
                "label": label,
                "user": user,
                "days_active": days_active,
                "median_size": median_size,
                "behaviour": behaviour,
                "template": tmpl["id"],
                "copy_pct": tmpl["copy_pct"],
                "max_order": tmpl["max_order"],
                "max_market": tmpl["max_market"],
                "max_total": tmpl["max_total"],
                "final_pnl": final_pnl,
                "realized_pnl": realized_pnl,
                "max_drawdown": max_dd,
                "max_dd_pct": res.get("max_dd_pct", 0.0),
                "score": score_mtm,
                "score_realized": score_realized,
            }
        )

    if not results:
        print(
            f"[info] no candidates produced valid backtest results (skipped: {skipped_count})"
        )
        return

    elapsed = time.time() - start_time
    print(
        f"\n[done] Backtested {len(results)}/{total_candidates} candidates in {elapsed / 60:.1f} minutes (skipped: {skipped_count})"
    )

    results.sort(key=lambda r: (-r["score"], -r["final_pnl"]))

    out_path = ROOT / "sustained_candidates_ranked.csv"
    fieldnames = [
        "label",
        "user",
        "days_active",
        "median_size",
        "behaviour",
        "template",
        "copy_pct",
        "max_order",
        "max_market",
        "max_total",
        "final_pnl",
        "realized_pnl",
        "max_drawdown",
        "max_dd_pct",
        "score",
        "score_realized",
    ]
    with out_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in results:
            w.writerow(r)

    signals_path = ROOT / "signals_ranked.csv"
    with signals_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in results:
            w.writerow(r)

    # Additional file sorted by realized PnL score
    results_by_realized = sorted(
        results, key=lambda r: (-r["score_realized"], -r["realized_pnl"])
    )
    realized_path = ROOT / "signals_ranked_by_realized.csv"
    with realized_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in results_by_realized:
            w.writerow(r)

    print(f"\nTop ranked signal candidates (by score): skipped={skipped_count}")
    for r in results[: args.top_n]:
        print(r)

    print("\nSaved ranked candidates to", out_path, "and", signals_path)

    print("\n" + "=" * 60)
    print("INTERPRETATION OF RESULTS")
    print("=" * 60)

    if not results:
        print("[warn] No valid backtest results to interpret")
        return

    top = results[0]
    avg_pnl = sum(r["final_pnl"] for r in results) / len(results)
    avg_dd_pct = sum(r["max_dd_pct"] for r in results) / len(results)
    profitable = sum(1 for r in results if r["final_pnl"] > 0)
    low_dd = sum(1 for r in results if r["max_dd_pct"] < args.max_dd_pct)

    print(f"\n[summary]")
    print(f"  Total backtested: {len(results)}")
    print(f"  Profitable: {profitable} ({profitable / len(results) * 100:.0f}%)")
    print(
        f"  Low drawdown (<{args.max_dd_pct:.0%}): {low_dd} ({low_dd / len(results) * 100:.0f}%)"
    )
    print(f"  Average PnL: {avg_pnl:.2f} USDC")
    print(f"  Average Max DD: {avg_dd_pct:.1%}")

    print(f"\n[top candidate]")
    print(f"  Label: {top['label']}")
    print(f"  Score: {top['score']:.4f}")
    print(f"  Final PnL: {top['final_pnl']:.2f} USDC")
    print(f"  Max Drawdown: {top['max_drawdown']:.2f} USDC ({top['max_dd_pct']:.1%})")
    print(f"  Template: {top['template']} (copy_pct={top['copy_pct']}%)")

    print(f"\n[recommendations]")
    if profitable / len(results) < 0.5:
        print("  ⚠️  Less than 50% profitable - consider stricter filtering")
    if avg_dd_pct > args.max_dd_pct * 0.8:
        print(f"  ⚠️  Average drawdown near threshold - reduce position sizes")
    if top["score"] < 0:
        print("  ⚠️  Top score is negative - strategy may not be viable")
    else:
        print(f"  ✓ Top candidate shows positive expected returns")
        print(f"  ✓ Recommended for copy-trading: {top['label']}")

    print("\n" + "=" * 60)


def cmd_full_scan(args: argparse.Namespace) -> None:
    print("[step 1] refreshing trader summary via analyze_traders.py...")
    run_analyze_traders(source=args.source)
    print("[step 2] ranking sustained mid-size candidates...")
    cmd_rank_sustained(args)


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Polymarket copy-trading research pipeline"
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_desc = sub.add_parser("describe", help="Show behaviour + risk summary for a user")
    p_desc.add_argument("--user", required=True, help="Label or proxy address")
    p_desc.add_argument(
        "--source", default=None, help="Traders JSON source (e.g. traders_top3000.json)"
    )
    p_desc.set_defaults(func=cmd_describe)

    p_ref = sub.add_parser("refresh-summary", help="Re-run analyze_traders.py")
    p_ref.add_argument(
        "--source", default=None, help="Traders JSON source (e.g. traders_top3000.json)"
    )
    p_ref.set_defaults(func=cmd_refresh_summary)

    p_bt = sub.add_parser("backtest-copy", help="Run copy_backtest.py for a user")
    p_bt.add_argument("--user", required=True)
    p_bt.add_argument("--days", type=int, default=DEFAULT_DAYS)
    p_bt.add_argument("--copy-pct", type=float, default=5.0)
    p_bt.add_argument("--max-order", type=float, default=50.0)
    p_bt.add_argument("--max-market", type=float, default=75.0)
    p_bt.add_argument("--max-total", type=float, default=150.0)
    p_bt.set_defaults(func=cmd_backtest_copy)

    p_rank = sub.add_parser("rank-sustained", help="Rank sustained mid-size candidates")
    p_rank.add_argument("--days", type=int, default=DEFAULT_DAYS)
    p_rank.add_argument(
        "--copy-pct",
        type=float,
        default=None,
        help="Copy percentage (None = auto template)",
    )
    p_rank.add_argument(
        "--max-order", type=float, default=None, help="Max USDC per order (None = auto)"
    )
    p_rank.add_argument(
        "--max-market",
        type=float,
        default=None,
        help="Max USDC per market (None = auto)",
    )
    p_rank.add_argument(
        "--max-total", type=float, default=None, help="Max total USDC (None = auto)"
    )
    p_rank.add_argument("--max-dd-pct", type=float, default=MAX_DRAWDOWN_PCT)
    p_rank.add_argument("--min-copied-trades", type=int, default=MIN_COPIED_TRADES)
    p_rank.add_argument("--min-days", type=float, default=10.0)
    p_rank.add_argument("--min-median", type=float, default=10.0)
    p_rank.add_argument("--max-median", type=float, default=200.0)
    p_rank.add_argument("--top-n", type=int, default=10)
    p_rank.add_argument(
        "--source", default=None, help="Traders JSON source (e.g. traders_top3000.json)"
    )
    p_rank.set_defaults(func=cmd_rank_sustained)

    p_full = sub.add_parser(
        "full-scan", help="Refresh summary and rank sustained candidates in one go"
    )
    p_full.add_argument("--days", type=int, default=DEFAULT_DAYS)
    p_full.add_argument(
        "--copy-pct",
        type=float,
        default=None,
        help="Copy percentage (None = auto template)",
    )
    p_full.add_argument(
        "--max-order", type=float, default=None, help="Max USDC per order (None = auto)"
    )
    p_full.add_argument(
        "--max-market",
        type=float,
        default=None,
        help="Max USDC per market (None = auto)",
    )
    p_full.add_argument(
        "--max-total", type=float, default=None, help="Max total USDC (None = auto)"
    )
    p_full.add_argument("--max-dd-pct", type=float, default=MAX_DRAWDOWN_PCT)
    p_full.add_argument("--min-copied-trades", type=int, default=MIN_COPIED_TRADES)
    p_full.add_argument("--min-days", type=float, default=10.0)
    p_full.add_argument("--min-median", type=float, default=10.0)
    p_full.add_argument("--max-median", type=float, default=200.0)
    p_full.add_argument("--top-n", type=int, default=10)
    p_full.add_argument(
        "--source", default=None, help="Traders JSON source (e.g. traders_top3000.json)"
    )
    p_full.set_defaults(func=cmd_full_scan)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
