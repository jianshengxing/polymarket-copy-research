# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:09:40.242326+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2300 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 24 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 10 |

---

## Configuration

- Time window: 90 days
- Rank range: 2201 - 2300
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
| 1 | 0xec1ad39664a7ecb9f8 | 11.0 | 30 | CUSTOM | 1178.58 | 7.97 | 0.8% | 131.3898 |
| 2 | 0xf7f0b0b1e9c0fe02cc | 75.0 | 49 | CUSTOM | 35.49 | 2.83 | 0.3% | 9.2582 |
| 3 | 0x87909a89ee551c8616 | 63.0 | 104 | CUSTOM | 276.61 | 60.02 | 6.0% | 4.5330 |
| 4 | 0xe79547fad69ab28a48 | 51.0 | 229 | CUSTOM | 204.05 | 98.27 | 9.8% | 2.0555 |
| 5 | 0x2778680e7c3e30508c | 26.0 | 75 | CUSTOM | 66.64 | 34.54 | 3.5% | 1.8749 |
| 6 | 0xd7ad2823643b9ebb13 | 35.0 | 20 | CUSTOM | 29.73 | 21.61 | 2.2% | 1.3152 |
| 7 | 0x25257a6a89dba93dd0 | 84.0 | 150 | CUSTOM | 104.12 | 113.69 | 11.4% | 0.9078 |
| 8 | 0xd25b8718f61fb64a75 | 82.0 | 105 | CUSTOM | 4.64 | 4.34 | 0.4% | 0.8688 |
| 9 | 0x9e8077593bf0a6fd63 | 86.0 | 100 | CUSTOM | 12.15 | 17.50 | 1.7% | 0.6568 |
| 10 | 0x83935deedd570251c7 | 60.0 | 134 | CUSTOM | 23.65 | 79.77 | 8.0% | 0.2928 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 10
- **Profitable**: 10 (100%)
- **Average PnL**: 193.57 USDC
- **Average Max DD**: 4.4%

### Top Candidate
- **Label**: 0xec1ad39664a7ecb9f8eb95ceac220a269a373501
- **Score**: 131.3898
- **Final PnL**: 1178.58 USDC
- **Max Drawdown**: 7.97 USDC (0.8%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xec1ad39664a7ecb9f8eb95ceac220a269a373501**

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
