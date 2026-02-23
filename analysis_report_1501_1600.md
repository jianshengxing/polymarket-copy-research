# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:45:55.004427+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1600 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 18 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 7 |

---

## Configuration

- Time window: 90 days
- Rank range: 1501 - 1600
- Min trades required: 20
- Min days active: 5.0
- Median size range: 10.0 - 1000.0 USDC
- Max open PnL threshold: -5000.0
- Max drawdown threshold: 30%
- Min copied trades: 10

### Backtest Parameters (Custom)
- Copy percentage: 1.0%
- Max order size: 1000.0 USDC
- Max market exposure: 100.0 USDC
- Max total exposure: 500.0 USDC

---

## Top Copy-Trading Signals

Ranked by PnL / (1 + max_drawdown) score:

| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0x480d013bf6665fb174 | 35.0 | 100 | CUSTOM | 153.40 | 4.35 | 0.4% | 28.6603 |
| 2 | 0x361361da1313e39607 | 81.0 | 135 | CUSTOM | 259.59 | 81.94 | 8.2% | 3.1299 |
| 3 | 0x13ce9e717dcd64b262 | 21.0 | 196 | CUSTOM | 241.34 | 117.34 | 11.7% | 2.0393 |
| 4 | 0xa0bac72021f5d8fb95 | 17.0 | 284 | CUSTOM | 262.24 | 228.78 | 22.9% | 1.1412 |
| 5 | 0x3f610edaf25db2fe29 | 69.0 | 435 | CUSTOM | 265.58 | 260.97 | 26.1% | 1.0138 |
| 6 | 0xb4253ed325dcf080cb | 45.0 | 15 | CUSTOM | 108.59 | 274.71 | 27.5% | 0.3938 |
| 7 | 0x04011eeb35d62f9cc0 | 6.0 | 137 | CUSTOM | 0.94 | 13.00 | 1.3% | 0.0669 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 7
- **Profitable**: 7 (100%)
- **Average PnL**: 184.52 USDC
- **Average Max DD**: 14.0%

### Top Candidate
- **Label**: 0x480d013bf6665fb174fb7ec6ea677cfc8140f219
- **Score**: 28.6603
- **Final PnL**: 153.40 USDC
- **Max Drawdown**: 4.35 USDC (0.4%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x480d013bf6665fb174fb7ec6ea677cfc8140f219**

---

## Output Files

- `trader_summary.csv` - Per-trader behavior analysis
- `traders_candidates.json` - Filtered candidate traders
- `skipped_traders.csv` - Traders skipped due to bad metrics
- `signals_ranked.csv` - Ranked backtest results with PnL/drawdown
- `analysis_report.md` - This report

---

## Next Steps

1. Review top signals in `signals_ranked.csv`
2. Check skipped traders in `skipped_traders.csv` if filtering seems too strict
3. For specific traders, run custom backtests with different parameters:
   ```bash
   python -m src.copy_backtest --user 0xADDRESS --days 30 --copy-pct 10 --max-order 100
   ```
