#!/usr/bin/env python3
"""Automated full analysis pipeline for Polymarket copy-trading research.

Usage:
    python -m src.auto_analyze
    python -m src.auto_analyze --days 30 --max-dd-pct 0.3
    python -m src.auto_analyze --rank-start 50 --rank-end 200
    python -m src.auto_analyze --copy-pct 5 --max-order 50
    python -m src.auto_analyze --skip-fetch  # Use existing snapshots
"""

import argparse
import csv
import json
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import (
    DEFAULT_DAYS,
    MAX_DRAWDOWN_PCT,
    MAX_OPEN_PNL,
    MIN_COPIED_TRADES,
    MIN_TRADES_STAGE1,
    STARTING_CAPITAL,
)

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent


@dataclass
class AnalysisConfig:
    max_leaderboard: int = 300
    max_winners: int = 200
    rank_start: int = 1
    rank_end: int | None = None
    days: int = DEFAULT_DAYS
    min_days_active: float = 5.0
    min_median_size: float = 10.0
    max_median_size: float = 1000.0
    min_open_pnl: float = MAX_OPEN_PNL
    min_trades: int = MIN_TRADES_STAGE1
    max_dd_pct: float = MAX_DRAWDOWN_PCT
    min_copied_trades: int = MIN_COPIED_TRADES
    top_candidates: int = 100
    backtest_top_n: int = 20
    copy_pct: float | None = None
    max_order: float | None = None
    max_market: float | None = None
    max_total: float | None = None
    skip_fetch: bool = False
    skip_backtest: bool = False


@dataclass
class AnalysisResult:
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    leaderboard_count: int = 0
    winners_count: int = 0
    traders_count: int = 0
    analyzed_count: int = 0
    candidates_count: int = 0
    skipped_count: int = 0
    backtested_count: int = 0
    top_signals: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def run_module(
    module: str, args: list[str] | None = None, description: str = ""
) -> subprocess.CompletedProcess:
    """Run a Python module and return the result."""
    cmd = [sys.executable, "-m", module] + (args or [])
    print(f"\n[step] {description or module}")
    print(f"       $ {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)
    if result.stdout:
        for line in result.stdout.strip().split("\n"):
            print(f"       {line}")
    if result.returncode != 0 and result.stderr:
        print(f"[error] {result.stderr}")
    return result


def fetch_leaderboard(cfg: AnalysisConfig, result: AnalysisResult) -> None:
    """Step 1: Fetch leaderboard snapshot."""
    proc = run_module(
        "src.fetch_leaderboard",
        ["--max-rank", str(cfg.max_leaderboard)],
        f"Fetching top {cfg.max_leaderboard} leaderboard entries",
    )
    if proc.returncode == 0:
        snaps = sorted(ROOT.glob("leaderboard_snapshot_*.csv"))
        if snaps:
            with snaps[-1].open() as f:
                result.leaderboard_count = sum(1 for _ in f) - 1
    else:
        result.errors.append(f"fetch_leaderboard failed: {proc.stderr}")


def fetch_winners(cfg: AnalysisConfig, result: AnalysisResult) -> None:
    """Step 2: Fetch biggest winners snapshot."""
    proc = run_module(
        "src.fetch_biggest_winners",
        ["--max-rank", str(cfg.max_winners)],
        f"Fetching top {cfg.max_winners} biggest winners",
    )
    if proc.returncode == 0:
        snaps = sorted(ROOT.glob("biggest_winners_snapshot_*.csv"))
        if snaps:
            with snaps[-1].open() as f:
                result.winners_count = sum(1 for _ in f) - 1
    else:
        result.errors.append(f"fetch_biggest_winners failed: {proc.stderr}")


def build_traders(cfg: AnalysisConfig, result: AnalysisResult) -> None:
    build_args = []
    if cfg.rank_start:
        build_args.extend(["--rank-start", str(cfg.rank_start)])
    if cfg.rank_end:
        build_args.extend(["--rank-end", str(cfg.rank_end)])
    if cfg.rank_start != 1 or cfg.rank_end is not None:
        build_args.append("--force")

    rank_desc = f"ranks {cfg.rank_start}-{cfg.rank_end or 'end'}"
    proc = run_module(
        "src.build_traders_top3000",
        build_args,
        f"Building trader list from leaderboard ({rank_desc})",
    )
    if proc.returncode == 0:
        traders_path = ROOT / "traders_top3000.json"
        if traders_path.exists():
            traders = json.loads(traders_path.read_text())
            result.traders_count = len(traders)
    else:
        result.errors.append(f"build_traders_top3000 failed: {proc.stderr}")


def analyze_traders(cfg: AnalysisConfig, result: AnalysisResult) -> None:
    traders_path = ROOT / "traders_top3000.json"
    if not traders_path.exists():
        result.errors.append("traders_top3000.json not found, skipping analysis")
        return

    proc = run_module(
        "src.analyze_traders",
        ["--source", "traders_top3000.json", "--days", str(cfg.days)],
        f"Analyzing {result.traders_count} traders ({cfg.days}d window)",
    )
    if proc.returncode == 0:
        summary_path = ROOT / "trader_summary.csv"
        if summary_path.exists():
            with summary_path.open() as f:
                result.analyzed_count = sum(1 for _ in f) - 1
    else:
        result.errors.append(f"analyze_traders failed: {proc.stderr}")


def filter_candidates(cfg: AnalysisConfig, result: AnalysisResult) -> None:
    proc = run_module(
        "src.filter_candidates",
        [
            "--summary",
            "trader_summary.csv",
            "--out",
            "traders_candidates.json",
            "--days",
            str(cfg.days),
            "--top-n",
            str(cfg.top_candidates),
            "--min-days",
            str(cfg.min_days_active),
            "--min-median",
            str(cfg.min_median_size),
            "--max-median",
            str(cfg.max_median_size),
            "--min-open-pnl",
            str(cfg.min_open_pnl),
        ],
        f"Filtering candidates (days={cfg.days}, min_trades={cfg.min_trades})",
    )
    if proc.returncode == 0:
        candidates_path = ROOT / "traders_candidates.json"
        if candidates_path.exists():
            candidates = json.loads(candidates_path.read_text())
            result.candidates_count = len(candidates)
    else:
        result.errors.append(f"filter_candidates failed: {proc.stderr}")


def run_backtests(cfg: AnalysisConfig, result: AnalysisResult) -> None:
    if cfg.skip_backtest:
        print("\n[skip] Backtests disabled")
        return

    backtest_args = [
        "full-scan",
        "--source",
        "traders_candidates.json",
        "--days",
        str(cfg.days),
        "--top-n",
        str(cfg.backtest_top_n),
        "--min-days",
        str(cfg.min_days_active),
        "--min-median",
        str(cfg.min_median_size),
        "--max-median",
        str(cfg.max_median_size),
        "--max-dd-pct",
        str(cfg.max_dd_pct),
        "--min-copied-trades",
        str(cfg.min_copied_trades),
    ]

    if cfg.copy_pct is not None:
        backtest_args.extend(["--copy-pct", str(cfg.copy_pct)])
    if cfg.max_order is not None:
        backtest_args.extend(["--max-order", str(cfg.max_order)])
    if cfg.max_market is not None:
        backtest_args.extend(["--max-market", str(cfg.max_market)])
    if cfg.max_total is not None:
        backtest_args.extend(["--max-total", str(cfg.max_total)])

    custom_desc = ""
    if cfg.copy_pct is not None:
        custom_desc = f" copy_pct={cfg.copy_pct}%"
    if cfg.max_order is not None:
        custom_desc += f" max_order={cfg.max_order}"

    proc = run_module(
        "src.pipeline",
        backtest_args,
        f"Running full-scan backtest (days={cfg.days}, max_dd_pct={cfg.max_dd_pct}{custom_desc})",
    )
    if proc.returncode == 0:
        signals_path = ROOT / "signals_ranked.csv"
        if signals_path.exists():
            with signals_path.open() as f:
                reader = csv.DictReader(f)
                result.top_signals = list(reader)[: cfg.backtest_top_n]
                result.backtested_count = len(result.top_signals)
    else:
        result.errors.append(f"pipeline full-scan failed: {proc.stderr}")


def generate_report(result: AnalysisResult, cfg: AnalysisConfig) -> str:
    lines = [
        "# Polymarket Copy-Trading Analysis Report",
        "",
        f"**Generated**: {result.timestamp}",
        "",
        "---",
        "",
        "## Summary",
        "",
        "| Stage | Count |",
        "|-------|-------|",
        f"| Leaderboard fetched | {result.leaderboard_count} |",
        f"| Biggest winners fetched | {result.winners_count} |",
        f"| Traders built | {result.traders_count} |",
        f"| Traders analyzed | {result.analyzed_count} |",
        f"| Candidates filtered | {result.candidates_count} |",
        f"| Skipped (bad metrics) | {result.skipped_count} |",
        f"| Backtested signals | {result.backtested_count} |",
        "",
        "---",
        "",
        "## Configuration",
        "",
        f"- Time window: {cfg.days} days",
        f"- Rank range: {cfg.rank_start} - {cfg.rank_end or 'end'}",
        f"- Min trades required: {cfg.min_trades}",
        f"- Min days active: {cfg.min_days_active}",
        f"- Median size range: {cfg.min_median_size} - {cfg.max_median_size} USDC",
        f"- Max open PnL threshold: {cfg.min_open_pnl}",
        f"- Max drawdown threshold: {cfg.max_dd_pct:.0%}",
        f"- Min copied trades: {cfg.min_copied_trades}",
        "",
    ]

    if cfg.copy_pct is not None:
        lines.extend(
            [
                "### Backtest Parameters (Custom)",
                f"- Copy percentage: {cfg.copy_pct}%",
                f"- Max order size: {cfg.max_order} USDC",
                f"- Max market exposure: {cfg.max_market} USDC",
                f"- Max total exposure: {cfg.max_total} USDC",
                "",
            ]
        )

    lines.extend(
        [
            "---",
            "",
        ]
    )

    if result.top_signals:
        lines.extend(
            [
                "## Top Copy-Trading Signals",
                "",
                "Ranked by PnL / (1 + max_drawdown) score:",
                "",
                "| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |",
                "|------|-------|------|--------|----------|-----|--------|-----|-------|",
            ]
        )
        for i, sig in enumerate(result.top_signals[:10], 1):
            lines.append(
                f"| {i} | {sig.get('label', 'N/A')[:20]} | "
                f"{sig.get('days_active', 'N/A')} | "
                f"{float(sig.get('median_size', 0)):.0f} | "
                f"{sig.get('template', 'N/A')} | "
                f"{float(sig.get('final_pnl', 0)):.2f} | "
                f"{float(sig.get('max_drawdown', 0)):.2f} | "
                f"{float(sig.get('max_dd_pct', 0)):.1%} | "
                f"{float(sig.get('score', 0)):.4f} |"
            )
        lines.append("")
        lines.append("---")
        lines.append("")

        top = result.top_signals[0]
        avg_pnl = sum(float(s.get("final_pnl", 0)) for s in result.top_signals) / len(
            result.top_signals
        )
        avg_dd = sum(float(s.get("max_dd_pct", 0)) for s in result.top_signals) / len(
            result.top_signals
        )
        profitable = sum(
            1 for s in result.top_signals if float(s.get("final_pnl", 0)) > 0
        )

        lines.extend(
            [
                "## Interpretation",
                "",
                "### Summary Statistics",
                f"- **Total signals**: {len(result.top_signals)}",
                f"- **Profitable**: {profitable} ({profitable / len(result.top_signals) * 100:.0f}%)",
                f"- **Average PnL**: {avg_pnl:.2f} USDC",
                f"- **Average Max DD**: {avg_dd:.1%}",
                "",
                "### Top Candidate",
                f"- **Label**: {top.get('label', 'N/A')}",
                f"- **Score**: {float(top.get('score', 0)):.4f}",
                f"- **Final PnL**: {float(top.get('final_pnl', 0)):.2f} USDC",
                f"- **Max Drawdown**: {float(top.get('max_drawdown', 0)):.2f} USDC ({float(top.get('max_dd_pct', 0)):.1%})",
                f"- **Copy Settings**: {top.get('copy_pct', 'N/A')}% copy, max_order={top.get('max_order', 'N/A')}",
                "",
                "### Recommendations",
            ]
        )

        if profitable / len(result.top_signals) < 0.5:
            lines.append("- ⚠️ Less than 50% profitable - consider stricter filtering")
        if avg_dd > cfg.max_dd_pct * 0.8:
            lines.append(
                f"- ⚠️ Average drawdown near threshold ({cfg.max_dd_pct:.0%}) - reduce position sizes"
            )
        if float(top.get("score", 0)) < 0:
            lines.append(
                "- ⚠️ Top score is negative - strategy may not be viable with these parameters"
            )
        else:
            lines.append(f"- ✓ Top candidate shows positive expected returns")
            lines.append(
                f"- ✓ Recommended for copy-trading: **{top.get('label', 'N/A')}**"
            )

        lines.append("")
        lines.append("---")
        lines.append("")

    if result.errors:
        lines.extend(
            [
                "## Errors",
                "",
            ]
        )
        for err in result.errors:
            lines.append(f"- {err}")
        lines.append("")
        lines.append("---")
        lines.append("")

    lines.extend(
        [
            "## Output Files",
            "",
            "- `trader_summary.csv` - Per-trader behavior analysis",
            "- `traders_candidates.json` - Filtered candidate traders",
            "- `skipped_traders.csv` - Traders skipped due to bad metrics",
            "- `signals_ranked.csv` - Ranked backtest results with PnL/drawdown",
            "- `analysis_report.md` - This report",
            "",
            "---",
            "",
            "## Next Steps",
            "",
            "1. Review top signals in `signals_ranked.csv`",
            "2. Check skipped traders in `skipped_traders.csv` if filtering seems too strict",
            "3. For specific traders, run custom backtests with different parameters:",
            "   ```bash",
            "   python -m src.copy_backtest --user 0xADDRESS --days 30 --copy-pct 10 --max-order 100",
            "   ```",
            "",
        ]
    )

    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Automated Polymarket analysis pipeline")
    ap.add_argument(
        "--days", type=int, default=DEFAULT_DAYS, help="Time window in days"
    )
    ap.add_argument(
        "--max-leaderboard",
        type=int,
        default=300,
        help="Max leaderboard entries to fetch",
    )
    ap.add_argument(
        "--max-winners", type=int, default=200, help="Max winners entries to fetch"
    )
    ap.add_argument(
        "--rank-start",
        type=int,
        default=1,
        help="Start rank (inclusive) for trader selection",
    )
    ap.add_argument(
        "--rank-end",
        type=int,
        default=None,
        help="End rank (inclusive) for trader selection",
    )
    ap.add_argument(
        "--min-days", type=float, default=5.0, help="Minimum days active filter"
    )
    ap.add_argument(
        "--min-median", type=float, default=10.0, help="Minimum median trade size"
    )
    ap.add_argument(
        "--max-median", type=float, default=1000.0, help="Maximum median trade size"
    )
    ap.add_argument(
        "--min-open-pnl", type=float, default=MAX_OPEN_PNL, help="Min open PnL filter"
    )
    ap.add_argument(
        "--min-trades",
        type=int,
        default=MIN_TRADES_STAGE1,
        help="Min trades for Stage 1",
    )
    ap.add_argument(
        "--max-dd-pct",
        type=float,
        default=MAX_DRAWDOWN_PCT,
        help="Max drawdown percentage",
    )
    ap.add_argument(
        "--min-copied-trades",
        type=int,
        default=MIN_COPIED_TRADES,
        help="Min copied trades",
    )
    ap.add_argument(
        "--top-candidates", type=int, default=100, help="Top candidates to filter"
    )
    ap.add_argument(
        "--backtest-top-n", type=int, default=20, help="Top N signals to backtest"
    )
    ap.add_argument(
        "--copy-pct", type=float, default=None, help="Copy percentage (e.g., 5 for 5%%)"
    )
    ap.add_argument(
        "--max-order", type=float, default=None, help="Max USDC per copied order"
    )
    ap.add_argument(
        "--max-market", type=float, default=None, help="Max USDC exposure per market"
    )
    ap.add_argument(
        "--max-total", type=float, default=None, help="Max total USDC exposure"
    )
    ap.add_argument("--skip-fetch", action="store_true", help="Skip fetching snapshots")
    ap.add_argument("--skip-backtest", action="store_true", help="Skip backtest step")
    args = ap.parse_args()

    cfg = AnalysisConfig(
        days=args.days,
        max_leaderboard=max(args.max_leaderboard, args.rank_end)
        if args.rank_end
        else args.max_leaderboard,
        max_winners=args.max_winners,
        rank_start=args.rank_start,
        rank_end=args.rank_end,
        min_days_active=args.min_days,
        min_median_size=args.min_median,
        max_median_size=args.max_median,
        min_open_pnl=args.min_open_pnl,
        min_trades=args.min_trades,
        max_dd_pct=args.max_dd_pct,
        min_copied_trades=args.min_copied_trades,
        top_candidates=args.top_candidates,
        backtest_top_n=args.backtest_top_n,
        copy_pct=args.copy_pct,
        max_order=args.max_order,
        max_market=args.max_market,
        max_total=args.max_total,
        skip_fetch=args.skip_fetch,
        skip_backtest=args.skip_backtest,
    )

    result = AnalysisResult()

    print("=" * 60)
    print("POLYMARKET COPY-TRADING AUTOMATED ANALYSIS")
    print("=" * 60)

    if not cfg.skip_fetch:
        fetch_leaderboard(cfg, result)
        fetch_winners(cfg, result)
    else:
        print("\n[skip] Fetching snapshots (--skip-fetch)")

    build_traders(cfg, result)
    analyze_traders(cfg, result)
    filter_candidates(cfg, result)
    run_backtests(cfg, result)

    report = generate_report(result, cfg)
    report_path = PROJECT_ROOT / "analysis_report.md"
    report_path.write_text(report, encoding="utf-8")

    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"\n[output] Report: {report_path}")
    print(f"[output] Backtest results: {ROOT / 'signals_ranked.csv'}")
    print(f"[output] Skipped traders: {ROOT / 'skipped_traders.csv'}")

    if result.errors:
        print(f"\n[warn] {len(result.errors)} error(s) occurred:")
        for err in result.errors:
            print(f"  - {err}")

    if result.top_signals:
        print(f"\n[results] {len(result.top_signals)} traders backtested and ranked")
        print("\nTop 5 (score = PnL / (1 + max_drawdown)):")
        for i, sig in enumerate(result.top_signals[:5], 1):
            pnl = float(sig.get("final_pnl", 0))
            dd_pct = float(sig.get("max_dd_pct", 0))
            score = float(sig.get("score", 0))
            print(
                f"  {i}. {sig.get('label', 'N/A')[:25]:<25} PnL={pnl:>8.2f}  DD={dd_pct:>6.1%}  Score={score:.4f}"
            )


if __name__ == "__main__":
    main()
