#!/usr/bin/env python3
"""Polymarket copy-trading research pipeline CLI (v0).

Unifies the existing scripts into a single entry point:

  python pipeline.py describe --user 0xee50...
  python pipeline.py backtest-copy --user 0xee50... --copy-pct 5 --max-order 50 --max-market 75 --max-total 150
  python pipeline.py rank-sustained

This is a thin wrapper around:
- analyze_traders.py       → behaviour & risk summary
- copy_backtest.py         → strategy-level P&L + max drawdown
- trader_summary_90d.csv   → precomputed per-trader stats

Future extensions:
- integrate wallet-level P&L API (if available)
- add combo backtests (baseline + multiple signals)
- add category / theme-level analysis
"""

import argparse
import csv
import subprocess
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parent


def run_analyze_traders(source: str | None = None) -> None:
    """Run analyze_traders.py and show the path to the summary CSV.

    If `source` is provided (e.g. "traders_top3000.json"), temporarily
    swap traders.json to point at that file for the duration of the run.
    """
    script = ROOT / "analyze_traders.py"
    if not script.exists():
        raise SystemExit("analyze_traders.py not found in repo")

    traders_path = ROOT / "traders.json"
    backup_path = ROOT / "traders.json.bak"
    source_path = ROOT / (source or "traders.json")

    if source and not source_path.exists():
        raise SystemExit(f"source traders file not found: {source_path}")

    # Swap traders.json if a custom source is requested
    swapped = False
    try:
        if source and source_path != traders_path:
            if traders_path.exists():
                backup_path.write_text(traders_path.read_text(), encoding="utf-8")
            traders_path.write_text(source_path.read_text(), encoding="utf-8")
            swapped = True

        proc = subprocess.run(["python", str(script)], cwd=ROOT)
        if proc.returncode != 0:
            raise SystemExit(proc.returncode)
    finally:
        # Restore original traders.json if we swapped
        if swapped:
            if backup_path.exists():
                traders_path.write_text(backup_path.read_text(), encoding="utf-8")
                backup_path.unlink(missing_ok=True)

    summary = ROOT / "trader_summary_90d.csv"
    if summary.exists():
        print(f"\n[info] trader summary updated: {summary}")


def cmd_describe(args: argparse.Namespace) -> None:
    """Show behaviour + risk summary for a single user from CSV.

    This assumes analyze_traders.py has been run recently.
    """
    summary = ROOT / "trader_summary_90d.csv"
    if not summary.exists():
        print("[info] trader_summary_90d.csv missing, running analyze_traders.py first...")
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
        print(f"[warn] user {args.user} not found in trader_summary_90d.csv")
        print("[hint] run: python pipeline.py refresh-summary")


def cmd_refresh_summary(args: argparse.Namespace) -> None:
    """Re-run analyze_traders.py to update trader_summary_90d.csv."""
    run_analyze_traders(source=args.source)


def cmd_backtest_copy(args: argparse.Namespace) -> None:
    """Run copy_backtest.py with the given parameters."""
    script = ROOT / "copy_backtest.py"
    if not script.exists():
        raise SystemExit("copy_backtest.py not found in repo")
    cmd: List[str] = [
        "python",
        str(script),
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
    subprocess.run(cmd, cwd=ROOT)


def cmd_rank_sustained(args: argparse.Namespace) -> None:
    """Rank sustained mid-size traders by copy-backtest P&L and drawdown.

    Filters trader_summary_90d.csv by:
    - behaviour_type == 'sustained'
    - days_active_90d >= min_days
    - median_usdc_size in [min_median, max_median]

    Then runs copy_backtest.py on each candidate with the supplied
    copy/backtest parameters, writes ranked CSV, and prints top N.
    """
    summary = ROOT / "trader_summary_90d.csv"
    if not summary.exists():
        print("[info] trader_summary_90d.csv missing, running analyze_traders.py first...")
        run_analyze_traders()

    candidates = []
    with summary.open() as f:
        reader = csv.DictReader(f)
        for row in reader:
            behaviour = (row.get("behaviour_type") or row.get("behaviour") or "").strip()
            try:
                days_active = float(row.get("days_active_90d") or 0)
                median_size = float(row.get("median_usdc_size") or 0)
            except Exception:
                continue
            label = (row.get("label") or row.get("user") or "").strip()
            user = (row.get("user") or row.get("address") or "").strip()
            if not user:
                continue
            # allow both sustained and burst_hf into initial candidate pool
            if behaviour not in {"sustained", "burst_hf"}:
                continue
            if days_active < args.min_days:
                continue
            if not (args.min_median <= median_size <= args.max_median):
                continue
            candidates.append((label, user, days_active, median_size, behaviour))

    print(f"Found candidate traders (sustained + burst_hf, size-filtered): {len(candidates)}")
    for c in candidates[:10]:
        print("  ", c)

    script = ROOT / "copy_backtest.py"
    if not script.exists():
        raise SystemExit("copy_backtest.py not found in repo")

    # Template selection based on median_size
    def choose_template(ms: float) -> dict:
        # Template IDs: A (afEe-like), B (mid-size), C (small high-frequency)
        if ms < 20:
            # C: small orders
            return {"id": "C", "copy_pct": 10.0, "max_order": 25.0, "max_market": 75.0, "max_total": 150.0}
        if ms <= 200:
            # A: afEe-like
            return {"id": "A", "copy_pct": 5.0, "max_order": 50.0, "max_market": 75.0, "max_total": 150.0}
        # B: larger median sizes
        return {"id": "B", "copy_pct": 3.0, "max_order": 100.0, "max_market": 200.0, "max_total": 300.0}

    results = []
    for label, user, days_active, median_size, behaviour in candidates:
        tmpl = choose_template(median_size)
        print(f"\n>>> Backtesting {label} ({user}) with template {tmpl['id']} (median_size={median_size:.2f})")
        cmd = [
            "python",
            str(script),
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
        ]
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        out = proc.stdout
        final_pnl = None
        max_dd = None
        for line in out.splitlines():
            if "final PnL" in line:
                try:
                    final_pnl = float(line.split(":")[-1].split()[0])
                except Exception:
                    pass
            if "max drawdown" in line:
                try:
                    max_dd = float(line.split(":")[-1].split()[0])
                except Exception:
                    pass
        if final_pnl is not None and max_dd is not None:
            score = final_pnl / (1.0 + max_dd) if max_dd is not None else 0.0
            results.append({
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
                "max_drawdown": max_dd,
                "score": score,
            })

    if not results:
        print("[info] no candidates produced valid backtest results")
        return

    # Wider signal list: don't pre-filter by PnL/DD here, ranking will surface best tradeoffs
    results.sort(key=lambda r: (-r["score"], -r["final_pnl"]))

    # Write sustained_candidates_ranked.csv for backward compatibility
    out_path = ROOT / "sustained_candidates_ranked.csv"
    with out_path.open("w", newline="") as f:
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
            "max_drawdown",
            "score",
        ]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in results:
            w.writerow(r)

    # Also write a dedicated signals_ranked.csv with the same content
    signals_path = ROOT / "signals_ranked.csv"
    with signals_path.open("w", newline="") as f:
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
            "max_drawdown",
            "score",
        ]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in results:
            w.writerow(r)

    print("\nTop ranked signal candidates (by score):")
    for r in results[: args.top_n]:
        print(r)

    print("\nSaved ranked candidates to", out_path, "and", signals_path)


def cmd_full_scan(args: argparse.Namespace) -> None:
    """End-to-end flow: refresh summary + rank sustained candidates.

    Equivalent to:
      1) pipeline.py refresh-summary
      2) pipeline.py rank-sustained [...]
    """
    print("[step 1] refreshing trader summary via analyze_traders.py...")
    run_analyze_traders(source=args.source)
    print("[step 2] ranking sustained mid-size candidates...")
    cmd_rank_sustained(args)


def main() -> None:
    ap = argparse.ArgumentParser(description="Polymarket copy-trading research pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_desc = sub.add_parser("describe", help="Show behaviour + risk summary for a user")
    p_desc.add_argument("--user", required=True, help="Label or proxy address")
    p_desc.add_argument("--source", default=None, help="Traders JSON source (e.g. traders_top3000.json)")
    p_desc.set_defaults(func=cmd_describe)

    p_ref = sub.add_parser("refresh-summary", help="Re-run analyze_traders.py")
    p_ref.add_argument("--source", default=None, help="Traders JSON source (e.g. traders_top3000.json)")
    p_ref.set_defaults(func=cmd_refresh_summary)

    p_bt = sub.add_parser("backtest-copy", help="Run copy_backtest.py for a user")
    p_bt.add_argument("--user", required=True)
    p_bt.add_argument("--days", type=int, default=90)
    p_bt.add_argument("--copy-pct", type=float, default=5.0)
    p_bt.add_argument("--max-order", type=float, default=50.0)
    p_bt.add_argument("--max-market", type=float, default=75.0)
    p_bt.add_argument("--max-total", type=float, default=150.0)
    p_bt.set_defaults(func=cmd_backtest_copy)

    p_rank = sub.add_parser("rank-sustained", help="Rank sustained mid-size candidates")
    p_rank.add_argument("--days", type=int, default=90)
    p_rank.add_argument("--copy-pct", type=float, default=5.0)
    p_rank.add_argument("--max-order", type=float, default=50.0)
    p_rank.add_argument("--max-market", type=float, default=75.0)
    p_rank.add_argument("--max-total", type=float, default=150.0)
    p_rank.add_argument("--min-days", type=float, default=10.0)
    p_rank.add_argument("--min-median", type=float, default=10.0)
    p_rank.add_argument("--max-median", type=float, default=200.0)
    p_rank.add_argument("--top-n", type=int, default=10)
    p_rank.add_argument("--source", default=None, help="Traders JSON source (e.g. traders_top3000.json)")
    p_rank.set_defaults(func=cmd_rank_sustained)

    p_full = sub.add_parser("full-scan", help="Refresh summary and rank sustained candidates in one go")
    p_full.add_argument("--days", type=int, default=90)
    p_full.add_argument("--copy-pct", type=float, default=5.0)
    p_full.add_argument("--max-order", type=float, default=50.0)
    p_full.add_argument("--max-market", type=float, default=75.0)
    p_full.add_argument("--max-total", type=float, default=150.0)
    p_full.add_argument("--min-days", type=float, default=10.0)
    p_full.add_argument("--min-median", type=float, default=10.0)
    p_full.add_argument("--max-median", type=float, default=200.0)
    p_full.add_argument("--top-n", type=int, default=10)
    p_full.add_argument("--source", default=None, help="Traders JSON source (e.g. traders_top3000.json)")
    p_full.set_defaults(func=cmd_full_scan)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
