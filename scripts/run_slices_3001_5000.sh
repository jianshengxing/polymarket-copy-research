#!/bin/bash
# Batch run analysis for all 100-rank slices from 3001-5000
# Uses existing snapshots and custom backtest parameters

set -e  # Exit on any error

cd "$(dirname "$0")/.."

# Activate virtualenv
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Parameters (matching previous runs)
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

# Ensure traders_top3000.json exists (build if missing)
if [ ! -f "src/traders_top3000.json" ]; then
    echo "Building traders_top3000.json from leaderboard..."
    python -m src.build_traders_top3000
fi

# Slice ranges: 3001-3100, 3101-3200, ..., 4901-5000
for START in {3001..4900..100}; do
    END=$((START + 99))
    if [ $END -gt 5000 ]; then END=5000; fi

    echo ""
    echo "========================================"
    echo "Processing ranks $START - $END"
    echo "========================================"

    # 1) Build trader subset for this slice (output to traders.json in project root)
    echo "  Building traders list for ranks $START-$END..."
    python -m src.build_traders_top3000 \
        --rank-start $START \
        --rank-end $END \
        --force \
        --out traders.json

    # 2) Run analysis + backtest for this slice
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

    # Rename outputs to keep per-slice files (they are in src/ directory)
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

    # Optional: short pause to be gentle on API
    sleep 3
done

echo ""
echo "All slices completed!"
echo "Check individual analysis_report_* files and signals_ranked_*.csv"
