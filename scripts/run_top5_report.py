#!/usr/bin/env python3
"""CLI entrypoint to regenerate Top 5 deep backtest report.

Usage:
    python scripts/run_top5_report.py
    python scripts/run_top5_report.py --output custom_report.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.top5_report import generate_top5_report


def main() -> None:
    """Parse arguments and generate the Top 5 report."""
    parser = argparse.ArgumentParser(description="Regenerate Top 5 deep backtest report.")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "TOP5_DEEP_BACKTEST_REPORT.md",
        help="Output markdown report path.",
    )
    args = parser.parse_args()

    output_path = args.output if args.output.is_absolute() else (ROOT / args.output)
    generate_top5_report(output_path=output_path, root=ROOT)
    print(f"[info] wrote Top 5 report: {output_path}")


if __name__ == "__main__":
    main()
