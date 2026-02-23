#!/usr/bin/env python3
"""Run remaining rank slices from 1501 to 3000 (100-rank increments)."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()

# Parameters (matching previous runs)
DAYS = 90
COPY_PCT = 1
MAX_ORDER = 1000
MAX_MARKET = 100
MAX_TOTAL = 500
MIN_DAYS = 5.0
MIN_MEDIAN = 10
MAX_MEDIAN = 1000
MAX_DD_PCT = 0.30
MIN_COPIED_TRADES = 10

# Slices to run (already completed: 701-1500)
# Start from 1501
for START in range(1501, 3001, 100):
    END = START + 99
    if END > 3000:
        END = 3000

    print(f"\n{'='*60}")
    print(f"Processing ranks {START} - {END}")
    print('='*60)

    # 1) Build traders for this slice
    print(f"[1/3] Building traders list...")
    result = subprocess.run([
        sys.executable, "-m", "src.build_traders_top3000",
        "--rank-start", str(START),
        "--rank-end", str(END),
        "--force",
        "--out", "traders.json"
    ], cwd=ROOT, capture_output=False)
    if result.returncode != 0:
        print(f"[ERROR] build_traders failed for {START}-{END}, skipping")
        continue

    # 2) Run full-scan (analyze + backtest)
    print(f"[2/3] Running analysis and backtest...")
    result = subprocess.run([
        sys.executable, "-m", "src.pipeline", "full-scan",
        "--days", str(DAYS),
        "--copy-pct", str(COPY_PCT),
        "--max-order", str(MAX_ORDER),
        "--max-market", str(MAX_MARKET),
        "--max-total", str(MAX_TOTAL),
        "--min-days", str(MIN_DAYS),
        "--min-median", str(MIN_MEDIAN),
        "--max-median", str(MAX_MEDIAN),
        "--max-dd-pct", str(MAX_DD_PCT),
        "--min-copied-trades", str(MIN_COPIED_TRADES),
        "--top-n", "20"
    ], cwd=ROOT, capture_output=False)
    if result.returncode != 0:
        print(f"[ERROR] full-scan failed for {START}-{END}")
        continue

    # 3) Move outputs to keep per-slice records
    print(f"[3/3] Archiving results...")
    report_src = ROOT / "src" / "analysis_report.md"
    signals_src = ROOT / "src" / "signals_ranked.csv"
    realized_src = ROOT / "src" / "signals_ranked_by_realized.csv"

    if report_src.exists():
        subprocess.run(["mv", str(report_src), str(ROOT / f"analysis_report_{START}_{END}.md")], check=False)
    if signals_src.exists():
        subprocess.run(["mv", str(signals_src), str(ROOT / f"signals_ranked_{START}_{END}.csv")], check=False)
    if realized_src.exists():
        subprocess.run(["mv", str(realized_src), str(ROOT / f"signals_ranked_by_realized_{START}_{END}.csv")], check=False)

    print(f"✓ Completed slice {START}-{END}")
    print(f"  - analysis_report_{START}_{END}.md")
    print(f"  - signals_ranked_{START}_{END}.csv")
    if realized_src.exists():
        print(f"  - signals_ranked_by_realized_{START}_{END}.csv")

print("\n" + "="*60)
print("All remaining slices finished!")
print("="*60)
