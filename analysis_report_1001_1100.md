# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:27:52.575837+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1100 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 20 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 10 |

---

## Configuration

- Time window: 90 days
- Rank range: 1001 - 1100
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
| 1 | 0xb2a3bf58e527714ffa | 87.0 | 876 | CUSTOM | 62.94 | 0.67 | 0.1% | 37.6710 |
| 2 | 0x6c16abad96d6989efe | 82.0 | 84 | CUSTOM | 87.13 | 15.85 | 1.6% | 5.1723 |
| 3 | 0x203bb6ae036de0256e | 32.0 | 14 | CUSTOM | 14.67 | 4.18 | 0.4% | 2.8296 |
| 4 | 0xe4fc1041edb5c205e4 | 67.0 | 198 | CUSTOM | 60.26 | 34.74 | 3.5% | 1.6860 |
| 5 | 0x51729bf1b339d1c552 | 5.0 | 57 | CUSTOM | 162.52 | 186.93 | 18.7% | 0.8648 |
| 6 | 0x8d13c7a6b01bf8612a | 38.0 | 50 | CUSTOM | 0.95 | 0.28 | 0.0% | 0.7459 |
| 7 | 0x3c918a8ef8c379304f | 73.0 | 200 | CUSTOM | 23.49 | 113.28 | 11.3% | 0.2056 |
| 8 | 0x75177693e4ecdd01a3 | 21.0 | 185 | CUSTOM | 29.80 | 169.45 | 16.9% | 0.1748 |
| 9 | 0x439b4cac193239c576 | 68.0 | 780 | CUSTOM | 2.76 | 16.45 | 1.6% | 0.1583 |
| 10 | 0x134a63b764ac7b0083 | 56.0 | 136 | CUSTOM | 2.95 | 44.50 | 4.4% | 0.0648 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 10
- **Profitable**: 10 (100%)
- **Average PnL**: 44.75 USDC
- **Average Max DD**: 5.9%

### Top Candidate
- **Label**: 0xb2a3bf58e527714ffa8e4de52218186cd658e321
- **Score**: 37.6710
- **Final PnL**: 62.94 USDC
- **Max Drawdown**: 0.67 USDC (0.1%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xb2a3bf58e527714ffa8e4de52218186cd658e321**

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
