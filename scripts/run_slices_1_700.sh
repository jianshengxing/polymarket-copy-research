#!/bin/bash
# Run analysis for rank slices 1-700 (1-100, 101-200, ..., 601-700)

set -e
cd "$(dirname "$0")/.."

if [ -d ".venv" ]; then
  source .venv/bin/activate
fi

DAYS=90
COPY_PCT=1
MAX_ORDER=1000
MAX_MARKET=100
MAX_TOTAL=500
MIN_DAYS=5.0
MIN_MEDIAN=10
MAX_MEDIAN=1000
MAX_DD_PCT=0.30
MIN_COPIED_TRADES=10

# Ensure traders_top3000.json exists
if [ ! -f "src/traders_top3000.json" ]; then
  echo "Building traders_top3000.json from leaderboard..."
  python -m src.build_traders_top3000
fi

for START in 1 101 201 301 401 501 601; do
  END=$((START + 99))
  if [ $END -gt 700 ]; then END=700; fi

  echo ""
  echo "========================================"
  echo "Processing ranks $START - $END"
  echo "========================================"

  echo "  Building traders list for ranks $START-$END..."
  python -m src.build_traders_top3000 \
    --rank-start $START \
    --rank-end $END \
    --force \
    --out traders.json

  echo "  Running analysis and backtest..."
  python -m src.pipeline full-scan \
    --days $DAYS \
    --copy-pct $COPY_PCT \
    --max-order $MAX_ORDER \
    --max-market $MAX_MARKET \
    --max-total $MAX_TOTAL \
    --min-days $MIN_DAYS \
    --min-median $MIN_MEDIAN \
    --max-median $MAX_MEDIAN \
    --max-dd-pct $MAX_DD_PCT \
    --min-copied-trades $MIN_COPIED_TRADES

  if [ -f "src/analysis_report.md" ]; then
    mv "src/analysis_report.md" "analysis_report_${START}_${END}.md"
  fi
  if [ -f "src/signals_ranked.csv" ]; then
    mv "src/signals_ranked.csv" "signals_ranked_${START}_${END}.csv"
  fi
  if [ -f "src/signals_ranked_by_realized.csv" ]; then
    mv "src/signals_ranked_by_realized.csv" "signals_ranked_by_realized_${START}_${END}.csv"
  fi

  echo ""
  echo "✓ Completed slice $START-$END"
  echo "  - analysis_report_${START}_${END}.md"
  echo "  - signals_ranked_${START}_${END}.csv"
  echo "  - signals_ranked_by_realized_${START}_${END}.csv"

  sleep 3

done

echo ""
echo "All slices 1-700 completed!"