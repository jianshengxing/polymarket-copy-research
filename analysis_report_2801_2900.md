# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:29:12.728812+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2900 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 19 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 12 |

---

## Configuration

- Time window: 90 days
- Rank range: 2801 - 2900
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
| 1 | 0x6786ee962d54738152 | 54.0 | 999 | CUSTOM | 167.26 | 1.34 | 0.1% | 71.3438 |
| 2 | 0xcb59ea1babf3b26ea5 | 77.0 | 237 | CUSTOM | 445.13 | 119.94 | 12.0% | 3.6808 |
| 3 | 0x45cc78578b082e89f2 | 81.0 | 160 | CUSTOM | 43.06 | 12.64 | 1.3% | 3.1575 |
| 4 | 0x69ea0d77ef34f1acb0 | 87.0 | 187 | CUSTOM | 112.87 | 41.92 | 4.2% | 2.6301 |
| 5 | 0x0026ca70e996c6119f | 33.0 | 683 | CUSTOM | 56.83 | 49.68 | 5.0% | 1.1213 |
| 6 | 0x79e505336f5f5e2523 | 18.0 | 230 | CUSTOM | 164.48 | 170.09 | 17.0% | 0.9614 |
| 7 | 0x5adf695a088172a920 | 72.0 | 25 | CUSTOM | 1.58 | 0.86 | 0.1% | 0.8503 |
| 8 | 0x5c2956099d77137c3d | 21.0 | 36 | CUSTOM | 8.16 | 10.53 | 1.1% | 0.7074 |
| 9 | 0x3aa0ca620c005c7a03 | 32.0 | 779 | CUSTOM | 64.34 | 101.95 | 10.2% | 0.6249 |
| 10 | 0x5a79e83ccb6b3c58b4 | 31.0 | 627 | CUSTOM | 75.07 | 156.37 | 15.6% | 0.4770 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 12
- **Profitable**: 12 (100%)
- **Average PnL**: 96.27 USDC
- **Average Max DD**: 7.5%

### Top Candidate
- **Label**: 0x6786ee962d54738152f2c04f9008bafcb9740d36
- **Score**: 71.3438
- **Final PnL**: 167.26 USDC
- **Max Drawdown**: 1.34 USDC (0.1%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x6786ee962d54738152f2c04f9008bafcb9740d36**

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
