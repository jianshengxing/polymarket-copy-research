# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:49:44.569679+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1700 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 25 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 11 |

---

## Configuration

- Time window: 90 days
- Rank range: 1601 - 1700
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
| 1 | 0x16ce1f954bfae560af | 74.0 | 17 | CUSTOM | 276.72 | 50.34 | 5.0% | 5.3900 |
| 2 | 0xadaeb85821f6dad7ca | 13.0 | 529 | CUSTOM | 4.72 | 0.13 | 0.0% | 4.1822 |
| 3 | 0x793c61ad8897050e82 | 84.0 | 14 | CUSTOM | 49.05 | 13.37 | 1.3% | 3.4136 |
| 4 | 0x382caa87e714afb16c | 60.0 | 117 | CUSTOM | 44.90 | 13.41 | 1.3% | 3.1152 |
| 5 | 0x233687fe4fbb772c26 | 51.0 | 100 | CUSTOM | 133.32 | 103.05 | 10.3% | 1.2813 |
| 6 | 0x24ded84d901a743cfe | 79.0 | 379 | CUSTOM | 2.22 | 2.48 | 0.2% | 0.6382 |
| 7 | 0x0a3502758e5df134ce | 54.0 | 666 | CUSTOM | 162.73 | 274.64 | 27.5% | 0.5904 |
| 8 | 0x1c29705c62a6435b5d | 5.0 | 18 | CUSTOM | 11.11 | 37.43 | 3.7% | 0.2892 |
| 9 | 0x668c0a0197c36a808b | 5.0 | 15 | CUSTOM | 1.62 | 22.39 | 2.2% | 0.0693 |
| 10 | 0xe4cfbb89c05d342928 | 7.0 | 25 | CUSTOM | 5.30 | 79.75 | 8.0% | 0.0656 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 11
- **Profitable**: 11 (100%)
- **Average PnL**: 63.46 USDC
- **Average Max DD**: 7.7%

### Top Candidate
- **Label**: 0x16ce1f954bfae560af862712fad9dd261f4ceba1
- **Score**: 5.3900
- **Final PnL**: 276.72 USDC
- **Max Drawdown**: 50.34 USDC (5.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x16ce1f954bfae560af862712fad9dd261f4ceba1**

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
