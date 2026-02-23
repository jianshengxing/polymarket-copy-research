#!/bin/bash
set -e

VENV=".venv/bin/python"
MISSING_STARTS=(1501 1601 2301 2401 2601 2701 2901)

for START in "${MISSING_STARTS[@]}"; do
  END=$((START + 99))
  if [ $END -gt 3000 ]; then END=3000; fi
  echo "============================================================"
  echo "Processing ranks $START - $END"
  echo "============================================================"
  
  # Build traders for this slice
  echo "[1/2] Building traders list..."
  $VENV -m src.build_traders_top3000 --rank-start $START --rank-end $END --force --out traders.json
  
  # Run full scan
  echo "[2/2] Running pipeline full-scan..."
  $VENV -m src.pipeline full-scan --days 90 --copy-pct 1 --max-order 1000 --max-market 100 --max-total 500 --min-days 5 --min-median 10 --max-median 1000 --max-dd-pct 0.30 --min-copied-trades 10 --top-n 20
  
  # Archive per-slice outputs
  echo "[3/3] Archiving results..."
  if [ -f src/signals_ranked.csv ]; then
    cp src/signals_ranked.csv "signals_ranked_${START}_${END}.csv"
    echo "  - signals_ranked_${START}_${END}.csv"
  fi
  if [ -f src/signals_ranked_by_realized.csv ]; then
    cp src/signals_ranked_by_realized.csv "signals_ranked_by_realized_${START}_${END}.csv"
    echo "  - signals_ranked_by_realized_${START}_${END}.csv"
  fi
  if [ -f src/analysis_report.md ]; then
    cp src/analysis_report.md "analysis_report_${START}_${END}.md"
    echo "  - analysis_report_${START}_${END}.md"
  fi
  echo "✓ Completed slice $START-$END"
done

echo "============================================================"
echo "All missing slices finished!"
echo "============================================================"
