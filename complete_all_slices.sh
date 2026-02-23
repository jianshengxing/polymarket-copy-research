#!/bin/bash
set -e

VENV=".venv/bin/python"

# All rank slices from 701 to 3000 in steps of 100 (excluding already completed)
COMPLETED=$(ls signals_ranked_*.csv 2>/dev/null | sed -n 's/signals_ranked_\(.*\)\.csv/\1/p' | sort -V)
echo "Completed slices: $COMPLETED"

# Generate all expected slices
ALL_SLICES=()
for START in $(seq 701 100 3000); do
  END=$((START + 99))
  [ $END -gt 3000 ] && END=3000
  SLICE="${START}_${END}"
  ALL_SLICES+=("$SLICE")
done

# Find missing
MISSING=()
for SLICE in "${ALL_SLICES[@]}"; do
  if ! echo "$COMPLETED" | grep -q "^$SLICE$"; then
    MISSING+=("$SLICE")
  fi
done

echo "Missing slices: ${MISSING[@]}"
echo "Total to process: ${#MISSING[@]}"

for SLICE in "${MISSING[@]}"; do
  START=${SLICE%_*}
  END=${SLICE#*_}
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
  if [ -f src/analysis_report.md ]; then
    cp src/analysis_report.md "analysis_report_${START}_${END}.md"
    echo "  - analysis_report_${START}_${END}.md"
  fi
  if [ -f src/skipped_traders.csv ]; then
    cp src/skipped_traders.csv "skipped_traders_${START}_${END}.csv"
    echo "  - skipped_traders_${START}_${END}.csv"
  fi
  echo "✓ Completed slice $START-$END"
done

echo "============================================================"
echo "All missing slices finished!"
echo "============================================================"
