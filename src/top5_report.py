#!/usr/bin/env python3
"""Generate Top 5 deep backtest report from existing project outputs.

Usage:
    from pathlib import Path
    from src.top5_report import generate_top5_report

    generate_top5_report(Path("TOP5_DEEP_BACKTEST_REPORT.md"))
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _to_float(value: str, default: float = 0.0) -> float:
    """Convert string value to float with a fallback default."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_int(value: str, default: int = 0) -> int:
    """Convert string value to int with a fallback default."""
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def _load_rankings(path: Path) -> dict[str, dict[str, Any]]:
    """Load realized ranking metadata keyed by user address."""
    rankings: dict[str, dict[str, Any]] = {}
    with path.open(newline="", encoding="utf-8") as file_obj:
        for row in csv.DictReader(file_obj):
            user = row.get("user", "").strip()
            if not user:
                continue
            rankings[user] = {
                "rank_by_realized": _to_int(row.get("rank_by_realized", "")),
                "realized_pnl": _to_float(row.get("realized_pnl", "")),
                "final_pnl": _to_float(row.get("final_pnl", "")),
                "max_dd_pct": _to_float(row.get("max_dd_pct", "")),
                "days_active": _to_float(row.get("days_active", "")),
                "median_size": _to_float(row.get("median_size", "")),
                "behaviour": row.get("behaviour", ""),
            }
    return rankings


def _load_recommendations(path: Path) -> list[dict[str, Any]]:
    """Load combined recommendation rows."""
    recommendations: list[dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as file_obj:
        for row in csv.DictReader(file_obj):
            user = row.get("user", "").strip()
            if not user:
                continue
            recommendations.append(
                {
                    "rank": _to_int(row.get("rank", "")),
                    "label": row.get("label", user),
                    "user": user,
                    "realized_pnl": _to_float(row.get("realized_pnl", "")),
                    "final_pnl": _to_float(row.get("final_pnl", "")),
                    "max_dd_pct": _to_float(row.get("max_dd_pct", "")),
                    "days_active": _to_float(row.get("days_active", "")),
                    "median_size": _to_float(row.get("median_size", "")),
                    "behaviour": row.get("behaviour", ""),
                    "anomaly_count": _to_int(row.get("anomaly_count", "")),
                    "trades": _to_int(row.get("trades", "")),
                    "markets": _to_int(row.get("markets", "")),
                    "score": _to_float(row.get("score", "")),
                }
            )
    recommendations.sort(key=lambda item: item["score"], reverse=True)
    return recommendations


def _load_anomaly_types(path: Path) -> dict[str, list[str]]:
    """Load anomaly type tags per user from existing detailed review json."""
    if not path.exists():
        return {}

    output: dict[str, list[str]] = {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        return output

    for row in data:
        user = str(row.get("user", "")).strip()
        if not user:
            continue
        anomalies = (
            row.get("anomaly_analysis", {})
            .get("anomalies", [])
        )
        if not isinstance(anomalies, list):
            output[user] = []
            continue
        output[user] = [str(item).split()[0] for item in anomalies]
    return output


def generate_top5_report(output_path: Path, root: Path | None = None) -> None:
    """Generate Top 5 deep backtest report markdown from existing data files."""
    base = root or Path(__file__).resolve().parent.parent
    rankings_path = base / "signals_ranked_realized_primary.csv"
    recommendations_path = base / "FINAL_RECOMMENDATIONS.csv"
    anomaly_path = base / "detailed_review_top30.json"

    rankings = _load_rankings(rankings_path)
    recommendations = _load_recommendations(recommendations_path)
    anomaly_types = _load_anomaly_types(anomaly_path)

    top5 = recommendations[:5]
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file_obj:
        file_obj.write("# Top 5 Polymarket Candidate Deep Backtest Report\n\n")
        file_obj.write(f"**Generated At**: {generated_at}\n")
        file_obj.write("**Method**: realized_pnl primary ranking + drawdown and anomaly penalty\n\n")

        file_obj.write("## Top 5 Candidates\n\n")
        file_obj.write(
            "| Composite Rank | Realized Rank | User | Realized PnL | Final PnL | Max DD% | "
            "Anomalies | Trades | Markets |\n"
        )
        file_obj.write(
            "|----------------|---------------|------|--------------|-----------|---------|-----------|--------|---------|\n"
        )
        for idx, rec in enumerate(top5, 1):
            realized_rank = rec["rank"] or rankings.get(rec["user"], {}).get("rank_by_realized", 0)
            file_obj.write(
                f"| {idx} | {realized_rank} | `{rec['user']}` | "
                f"{rec['realized_pnl']:.2f} | {rec['final_pnl']:.2f} | "
                f"{rec['max_dd_pct'] * 100:.2f}% | {rec['anomaly_count']} | "
                f"{rec['trades']} | {rec['markets']} |\n"
            )

        file_obj.write("\n## Candidate Notes\n\n")
        for rec in top5:
            anomalies = anomaly_types.get(rec["user"], [])
            file_obj.write(f"### Rank {rec['rank']}: `{rec['user']}`\n")
            file_obj.write(f"- Realized PnL: {rec['realized_pnl']:.2f} USDC\n")
            file_obj.write(f"- Final PnL: {rec['final_pnl']:.2f} USDC\n")
            file_obj.write(f"- Max DD: {rec['max_dd_pct'] * 100:.2f}%\n")
            file_obj.write(f"- Trades/Markets: {rec['trades']} / {rec['markets']}\n")
            file_obj.write(f"- Active days: {rec['days_active']:.0f}\n")
            file_obj.write(
                f"- Anomaly count: {rec['anomaly_count']} (tags: {len(anomalies)} from detailed review)\n"
            )
            file_obj.write(
                "- Suggested copy settings: copy_pct=1%, max_order=1000, max_market=100, max_total=500\n\n"
            )

        file_obj.write("## Risk Notes\n\n")
        file_obj.write("1. txId fields are missing from API responses, so on-chain validation remains partial.\n")
        file_obj.write("2. Final PnL includes unrealized components and can move with market prices.\n")
        file_obj.write("3. Some candidates show alternating buy/sell patterns and need trade-level review.\n")
        file_obj.write("4. High market count may indicate behavior less suitable for direct copy-trading.\n\n")

        file_obj.write("## Data Sources\n\n")
        file_obj.write("- `signals_ranked_realized_primary.csv`\n")
        file_obj.write("- `FINAL_RECOMMENDATIONS.csv`\n")
        file_obj.write("- `detailed_review_top30.json`\n")
