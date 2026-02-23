# High-PnL Copy-Trading Signals (PnL ≥ 300 USDC)

本文件汇总了在 701–3000 rank 区间内、回测 PnL 不低于 300 USDC 的所有信号的回测与分析结果。

## Trader 0x14f66f7e5ca69e756c (slice 1101-1200, PnL=17038.12 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 1101-1200 |
| Slice 内名次 | 1 |
| Days | 8.0 |
| Median 单笔仓位 (USDC) | 35 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 17038.12 |
| Max Drawdown (USDC) | 0.00 |
| Max DD% | 0.0% |
| Score (PnL / (1 + max_dd)) | 17038.1213 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0x14f66f7e5ca69e756c | 8.0 | 35 | CUSTOM | 17038.12 | 0.00 | 0.0% | 17038.1213 |
| 2 | 0x095dcfb123a4bc035e | 54.0 | 194 | CUSTOM | 3.50 | 0.48 | 0.0% | 2.3692 |
| 3 | 0x490e807c5a431752be | 88.0 | 102 | CUSTOM | 314.04 | 153.56 | 15.4% | 2.0318 |
| 4 | 0x6ce22b6a995836c098 | 16.0 | 713 | CUSTOM | 154.18 | 99.24 | 9.9% | 1.5381 |
| 5 | 0x4fa84c759429e1e976 | 57.0 | 613 | CUSTOM | 51.73 | 61.47 | 6.1% | 0.8280 |
| 6 | 0x0914c946a8e2843113 | 32.0 | 115 | CUSTOM | 150.83 | 191.61 | 19.2% | 0.7831 |
| 7 | 0xd362566464efa05a15 | 81.0 | 19 | CUSTOM | 5.39 | 6.96 | 0.7% | 0.6770 |
| 8 | 0x6828e04b468e17d92f | 87.0 | 129 | CUSTOM | 30.41 | 47.24 | 4.7% | 0.6304 |
| 9 | 0x1da35a47ce2aae3572 | 29.0 | 12 | CUSTOM | 23.97 | 40.98 | 4.1% | 0.5711 |
| 10 | 0x54b7db855206df0c7c | 21.0 | 30 | CUSTOM | 6.27 | 46.38 | 4.6% | 0.1324 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1200 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 19 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 12 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 1101 - 1200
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 12
- **Profitable**: 12 (100%)
- **Average PnL**: 1482.83 USDC
- **Average Max DD**: 7.1%

### Top Candidate
- **Label**: 0x14f66f7e5ca69e756cac1bfd4c7c8ac3a7fd15c4
- **Score**: 17038.1213
- **Final PnL**: 17038.12 USDC
- **Max Drawdown**: 0.00 USDC (0.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x14f66f7e5ca69e756cac1bfd4c7c8ac3a7fd15c4**

---

## Trader 0x95b8852c39a5924e29 (slice 2501-2600, PnL=1184.45 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 2501-2600 |
| Slice 内名次 | 1 |
| Days | 72.0 |
| Median 单笔仓位 (USDC) | 320 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 1184.45 |
| Max Drawdown (USDC) | 143.39 |
| Max DD% | 14.3% |
| Score (PnL / (1 + max_dd)) | 8.2032 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0x95b8852c39a5924e29 | 72.0 | 320 | CUSTOM | 1184.45 | 143.39 | 14.3% | 8.2032 |
| 2 | 0xb04a3c14f306a14848 | 21.0 | 118 | CUSTOM | 10.05 | 1.19 | 0.1% | 4.5876 |
| 3 | 0xbe89905ca9a689f512 | 68.0 | 265 | CUSTOM | 31.67 | 7.25 | 0.7% | 3.8377 |
| 4 | 0x38cc1d1f95d1203932 | 90.0 | 399 | CUSTOM | 11.56 | 2.19 | 0.2% | 3.6282 |
| 5 | 0xcf006e28309313be21 | 81.0 | 16 | CUSTOM | 27.46 | 139.85 | 14.0% | 0.1949 |
| 6 | 0x28b255ed9747765be4 | 16.0 | 150 | CUSTOM | 0.34 | 1.64 | 0.2% | 0.1304 |
| 7 | 0x1ae161110f1c318f93 | 18.0 | 11 | CUSTOM | 6.82 | 77.49 | 7.7% | 0.0869 |
| 8 | 0xd64e1a97d46f2ba860 | 8.0 | 112 | CUSTOM | 2.35 | 30.88 | 3.1% | 0.0738 |
| 9 | 0xe1b1710550fb8734c6 | 17.0 | 88 | CUSTOM | 0.05 | 0.00 | 0.0% | 0.0494 |
| 10 | 0x56362414456a4e5e5f | 7.0 | 46 | CUSTOM | 0.00 | 0.00 | 0.0% | 0.0000 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2600 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 21 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 11 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 2501 - 2600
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 11
- **Profitable**: 11 (100%)
- **Average PnL**: 115.89 USDC
- **Average Max DD**: 3.7%

### Top Candidate
- **Label**: 0x95b8852c39a5924e2986e1f49ecb9335cb1d47c9
- **Score**: 8.2032
- **Final PnL**: 1184.45 USDC
- **Max Drawdown**: 143.39 USDC (14.3%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x95b8852c39a5924e2986e1f49ecb9335cb1d47c9**

---

## Trader 0xec1ad39664a7ecb9f8 (slice 2201-2300, PnL=1178.58 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 2201-2300 |
| Slice 内名次 | 1 |
| Days | 11.0 |
| Median 单笔仓位 (USDC) | 30 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 1178.58 |
| Max Drawdown (USDC) | 7.97 |
| Max DD% | 0.8% |
| Score (PnL / (1 + max_dd)) | 131.3898 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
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
```

**该区间整体 Summary**:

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

**该区间使用的回测配置**:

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

**该区间整体 Interpretation 摘要**:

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

## Trader 0xed61f86bb5298d2f27 (slice 1901-2000, PnL=1114.39 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 1901-2000 |
| Slice 内名次 | 1 |
| Days | 66.0 |
| Median 单笔仓位 (USDC) | 48 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 1114.39 |
| Max Drawdown (USDC) | 34.02 |
| Max DD% | 3.4% |
| Score (PnL / (1 + max_dd)) | 31.8206 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0xed61f86bb5298d2f27 | 66.0 | 48 | CUSTOM | 1114.39 | 34.02 | 3.4% | 31.8206 |
| 2 | 0x1ae508085f4db4c941 | 13.0 | 933 | CUSTOM | 164.23 | 22.48 | 2.2% | 6.9936 |
| 3 | 0xd0cd69f841fa8c3518 | 55.0 | 14 | CUSTOM | 59.55 | 9.44 | 0.9% | 5.7058 |
| 4 | 0x94eb0ee9ff35f5b14f | 61.0 | 430 | CUSTOM | 18.63 | 4.40 | 0.4% | 3.4495 |
| 5 | 0x58f8f1138be2192696 | 82.0 | 257 | CUSTOM | 32.74 | 8.64 | 0.9% | 3.3965 |
| 6 | 0x7a496671c81b436111 | 8.0 | 31 | CUSTOM | 112.33 | 104.89 | 10.5% | 1.0608 |
| 7 | 0x5388bc8cb72eb19a3b | 27.0 | 153 | CUSTOM | 94.92 | 92.50 | 9.3% | 1.0152 |
| 8 | 0x6e8f80ca0cddb8d3f2 | 47.0 | 248 | CUSTOM | 2.53 | 1.55 | 0.2% | 0.9908 |
| 9 | 0xfe9658e910d956a3fe | 17.0 | 262 | CUSTOM | 7.57 | 7.27 | 0.7% | 0.9154 |
| 10 | 0xfd5294de1d526489fe | 7.0 | 30 | CUSTOM | 1.23 | 1.00 | 0.1% | 0.6162 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2000 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 25 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 15 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 1901 - 2000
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 15
- **Profitable**: 15 (100%)
- **Average PnL**: 113.73 USDC
- **Average Max DD**: 3.7%

### Top Candidate
- **Label**: 0xed61f86bb5298d2f27c21c433ce58d80b88a9aa3
- **Score**: 31.8206
- **Final PnL**: 1114.39 USDC
- **Max Drawdown**: 34.02 USDC (3.4%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xed61f86bb5298d2f27c21c433ce58d80b88a9aa3**

---

## Trader 0xd399ba186f89721f79 (slice 1801-1900, PnL=816.55 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 1801-1900 |
| Slice 内名次 | 1 |
| Days | 29.0 |
| Median 单笔仓位 (USDC) | 33 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 816.55 |
| Max Drawdown (USDC) | 228.64 |
| Max DD% | 22.9% |
| Score (PnL / (1 + max_dd)) | 3.5558 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0xd399ba186f89721f79 | 29.0 | 33 | CUSTOM | 816.55 | 228.64 | 22.9% | 3.5558 |
| 2 | 0xfe8c8c7f7b92011552 | 44.0 | 14 | CUSTOM | 12.66 | 5.95 | 0.6% | 1.8229 |
| 3 | 0x122cdd9db64fd8dc3e | 58.0 | 122 | CUSTOM | 9.94 | 8.40 | 0.8% | 1.0584 |
| 4 | 0x2615e0c5096bd078b2 | 57.0 | 120 | CUSTOM | 38.62 | 67.59 | 6.8% | 0.5630 |
| 5 | 0x11e829d2a19e7ade93 | 67.0 | 327 | CUSTOM | 102.64 | 289.50 | 29.0% | 0.3533 |
| 6 | 0xbdd474c1268840cf22 | 15.0 | 876 | CUSTOM | 39.38 | 151.67 | 15.2% | 0.2580 |
| 7 | 0x926df8dd0519e74086 | 72.0 | 500 | CUSTOM | 10.81 | 55.88 | 5.6% | 0.1901 |
| 8 | 0xd7eee5e918dc59fa32 | 69.0 | 127 | CUSTOM | 14.88 | 260.67 | 26.1% | 0.0569 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1900 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 19 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 8 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 1801 - 1900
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 8
- **Profitable**: 8 (100%)
- **Average PnL**: 130.69 USDC
- **Average Max DD**: 13.4%

### Top Candidate
- **Label**: 0xd399ba186f89721f79e0a72bfa6c9babd2e13f46
- **Score**: 3.5558
- **Final PnL**: 816.55 USDC
- **Max Drawdown**: 228.64 USDC (22.9%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xd399ba186f89721f79e0a72bfa6c9babd2e13f46**

---

## Trader 0xb8c4482802bbc92569 (slice 1301-1400, PnL=723.85 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 1301-1400 |
| Slice 内名次 | 1 |
| Days | 38.0 |
| Median 单笔仓位 (USDC) | 238 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 723.85 |
| Max Drawdown (USDC) | 25.57 |
| Max DD% | 2.6% |
| Score (PnL / (1 + max_dd)) | 27.2389 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0xb8c4482802bbc92569 | 38.0 | 238 | CUSTOM | 723.85 | 25.57 | 2.6% | 27.2389 |
| 2 | 0x8c90bff94b638a64c0 | 9.0 | 24 | CUSTOM | 2.59 | 0.40 | 0.0% | 1.8435 |
| 3 | 0x834191a479261b32e5 | 13.0 | 31 | CUSTOM | 6.41 | 2.90 | 0.3% | 1.6430 |
| 4 | 0x6e2c3937e6dd094a3a | 91.0 | 180 | CUSTOM | 2.34 | 1.48 | 0.1% | 0.9421 |
| 5 | 0x91784d82fbe4543459 | 73.0 | 134 | CUSTOM | 45.09 | 65.63 | 6.6% | 0.6767 |
| 6 | 0xdd9c961288a0320980 | 33.0 | 153 | CUSTOM | 156.91 | 269.81 | 27.0% | 0.5794 |
| 7 | 0x730a0ececde4c8fe58 | 28.0 | 13 | CUSTOM | 4.63 | 10.71 | 1.1% | 0.3952 |
| 8 | 0xfe175c90c415239297 | 23.0 | 25 | CUSTOM | 7.52 | 21.96 | 2.2% | 0.3275 |
| 9 | 0x64e93f87d8a0c1b2cd | 80.0 | 101 | CUSTOM | 50.20 | 246.47 | 24.6% | 0.2028 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1400 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 23 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 9 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 1301 - 1400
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 9
- **Profitable**: 9 (100%)
- **Average PnL**: 111.06 USDC
- **Average Max DD**: 7.2%

### Top Candidate
- **Label**: 0xb8c4482802bbc9256926cde54b3daa03ee8e7385
- **Score**: 27.2389
- **Final PnL**: 723.85 USDC
- **Max Drawdown**: 25.57 USDC (2.6%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xb8c4482802bbc9256926cde54b3daa03ee8e7385**

---

## Trader 0x683ab46bc8f3d5548d (slice 2101-2200, PnL=572.13 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 2101-2200 |
| Slice 内名次 | 2 |
| Days | 52.0 |
| Median 单笔仓位 (USDC) | 192 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 572.13 |
| Max Drawdown (USDC) | 79.49 |
| Max DD% | 7.9% |
| Score (PnL / (1 + max_dd)) | 7.1082 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0xcbeb30abf7ba56e928 | 34.0 | 109 | CUSTOM | 9.01 | 0.03 | 0.0% | 8.7581 |
| 2 | 0x683ab46bc8f3d5548d | 52.0 | 192 | CUSTOM | 572.13 | 79.49 | 7.9% | 7.1082 |
| 3 | 0xdaad6f960d507dba14 | 13.0 | 411 | CUSTOM | 101.94 | 14.27 | 1.4% | 6.6756 |
| 4 | 0x6f9a40590043df51d9 | 16.0 | 656 | CUSTOM | 59.91 | 51.93 | 5.2% | 1.1319 |
| 5 | 0xe40362b6d2c1eb1134 | 30.0 | 318 | CUSTOM | 7.91 | 6.03 | 0.6% | 1.1259 |
| 6 | 0x85d57ae07c1c0cae93 | 87.0 | 15 | CUSTOM | 60.46 | 58.93 | 5.9% | 1.0089 |
| 7 | 0xd6a8f78e03f156228f | 81.0 | 16 | CUSTOM | 25.26 | 109.42 | 10.9% | 0.2288 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2200 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 15 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 7 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 2101 - 2200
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 7
- **Profitable**: 7 (100%)
- **Average PnL**: 119.52 USDC
- **Average Max DD**: 4.6%

### Top Candidate
- **Label**: 0xcbeb30abf7ba56e9280aaf74c6f57a174a1ce6e0
- **Score**: 8.7581
- **Final PnL**: 9.01 USDC
- **Max Drawdown**: 0.03 USDC (0.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xcbeb30abf7ba56e9280aaf74c6f57a174a1ce6e0**

---

## Trader 0xcb59ea1babf3b26ea5 (slice 2801-2900, PnL=445.13 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 2801-2900 |
| Slice 内名次 | 2 |
| Days | 77.0 |
| Median 单笔仓位 (USDC) | 237 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 445.13 |
| Max Drawdown (USDC) | 119.94 |
| Max DD% | 12.0% |
| Score (PnL / (1 + max_dd)) | 3.6808 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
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
```

**该区间整体 Summary**:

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

**该区间使用的回测配置**:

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

**该区间整体 Interpretation 摘要**:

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

## Trader 0x89f36b420349ea3e89 (slice 1701-1800, PnL=386.92 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 1701-1800 |
| Slice 内名次 | 1 |
| Days | 8.0 |
| Median 单笔仓位 (USDC) | 24 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 386.92 |
| Max Drawdown (USDC) | 30.77 |
| Max DD% | 3.1% |
| Score (PnL / (1 + max_dd)) | 12.1770 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0x89f36b420349ea3e89 | 8.0 | 24 | CUSTOM | 386.92 | 30.77 | 3.1% | 12.1770 |
| 2 | 0xe103707480b4f1625b | 23.0 | 205 | CUSTOM | 149.49 | 108.23 | 10.8% | 1.3687 |
| 3 | 0xb6ce76828a51b382f7 | 24.0 | 111 | CUSTOM | 149.69 | 115.60 | 11.6% | 1.2838 |
| 4 | 0xce71bed9dd1418abc3 | 49.0 | 369 | CUSTOM | 43.02 | 53.53 | 5.4% | 0.7889 |
| 5 | 0x43440ab002eaac9fed | 78.0 | 70 | CUSTOM | 37.20 | 49.65 | 5.0% | 0.7345 |
| 6 | 0x1e524ff2123d380a69 | 81.0 | 16 | CUSTOM | 75.05 | 119.34 | 11.9% | 0.6237 |
| 7 | 0x94fb389d0f9d3686b3 | 46.0 | 24 | CUSTOM | 33.39 | 67.10 | 6.7% | 0.4903 |
| 8 | 0x39d3079f0f0725dcf3 | 6.0 | 781 | CUSTOM | 9.71 | 21.54 | 2.2% | 0.4309 |
| 9 | 0x766e6a0a9c36e603dd | 6.0 | 536 | CUSTOM | 0.91 | 1.93 | 0.2% | 0.3110 |
| 10 | 0x2d4c729299e6e261bd | 91.0 | 1000 | CUSTOM | 6.49 | 90.78 | 9.1% | 0.0707 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1800 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 21 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 11 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 1701 - 1800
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 11
- **Profitable**: 11 (100%)
- **Average PnL**: 81.08 USDC
- **Average Max DD**: 6.0%

### Top Candidate
- **Label**: 0x89f36b420349ea3e898108d09f1e39d1a78ddfff
- **Score**: 12.1770
- **Final PnL**: 386.92 USDC
- **Max Drawdown**: 30.77 USDC (3.1%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x89f36b420349ea3e898108d09f1e39d1a78ddfff**

---

## Trader 0x5ba61105b276b4e793 (slice 1201-1300, PnL=379.28 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 1201-1300 |
| Slice 内名次 | 1 |
| Days | 85.0 |
| Median 单笔仓位 (USDC) | 285 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 379.28 |
| Max Drawdown (USDC) | 2.80 |
| Max DD% | 0.3% |
| Score (PnL / (1 + max_dd)) | 99.8118 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0x5ba61105b276b4e793 | 85.0 | 285 | CUSTOM | 379.28 | 2.80 | 0.3% | 99.8118 |
| 2 | 0xcc8f0e3bd33b98eb19 | 31.0 | 662 | CUSTOM | 23.22 | 0.00 | 0.0% | 23.1971 |
| 3 | 0x9a7f417c09c2d14f7b | 14.0 | 661 | CUSTOM | 126.77 | 7.60 | 0.8% | 14.7338 |
| 4 | 0x62764005c3f58450d2 | 32.0 | 473 | CUSTOM | 97.72 | 6.12 | 0.6% | 13.7250 |
| 5 | 0x2dc19b37c4e3aa62a7 | 51.0 | 361 | CUSTOM | 10.22 | 0.48 | 0.0% | 6.9224 |
| 6 | 0x3eebc6525e6f9e3d87 | 62.0 | 719 | CUSTOM | 291.98 | 56.37 | 5.6% | 5.0893 |
| 7 | 0x41b7ebfa4948c4201d | 53.0 | 731 | CUSTOM | 30.84 | 10.15 | 1.0% | 2.7664 |
| 8 | 0x9a6e69c9b012030c66 | 58.0 | 150 | CUSTOM | 10.63 | 6.55 | 0.7% | 1.4085 |
| 9 | 0x3e73934b881659aa25 | 86.0 | 77 | CUSTOM | 18.02 | 20.31 | 2.0% | 0.8454 |
| 10 | 0x4c2da46b289847e3e8 | 78.0 | 77 | CUSTOM | 99.73 | 226.65 | 22.7% | 0.4381 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1300 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 25 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 13 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 1201 - 1300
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 13
- **Profitable**: 13 (100%)
- **Average PnL**: 86.31 USDC
- **Average Max DD**: 5.0%

### Top Candidate
- **Label**: 0x5ba61105b276b4e793d0b5a5d773b78186720f07
- **Score**: 99.8118
- **Final PnL**: 379.28 USDC
- **Max Drawdown**: 2.80 USDC (0.3%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x5ba61105b276b4e793d0b5a5d773b78186720f07**

---

## Trader 0x62cf46cd4c3af254dc (slice 2001-2100, PnL=355.23 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 2001-2100 |
| Slice 内名次 | 3 |
| Days | 56.0 |
| Median 单笔仓位 (USDC) | 85 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 355.23 |
| Max Drawdown (USDC) | 234.74 |
| Max DD% | 23.5% |
| Score (PnL / (1 + max_dd)) | 1.5069 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0x01b4f80f5f77d5b9c9 | 38.0 | 45 | CUSTOM | 130.62 | 3.76 | 0.4% | 27.4427 |
| 2 | 0x81525952f172646a41 | 72.0 | 179 | CUSTOM | 81.24 | 48.08 | 4.8% | 1.6553 |
| 3 | 0x62cf46cd4c3af254dc | 56.0 | 85 | CUSTOM | 355.23 | 234.74 | 23.5% | 1.5069 |
| 4 | 0x391dd6c65880963a94 | 78.0 | 16 | CUSTOM | 36.37 | 27.63 | 2.8% | 1.2705 |
| 5 | 0x00a9b09dbf30771405 | 33.0 | 53 | CUSTOM | 4.31 | 15.19 | 1.5% | 0.2659 |
| 6 | 0x2001e7d9686dfd8064 | 18.0 | 37 | CUSTOM | 23.24 | 97.36 | 9.7% | 0.2363 |
| 7 | 0xee292e8cbca9cf11b3 | 63.0 | 13 | CUSTOM | 0.39 | 0.73 | 0.1% | 0.2229 |
| 8 | 0xc10972c04ce8ad1ac5 | 8.0 | 267 | CUSTOM | 1.30 | 5.47 | 0.5% | 0.2000 |
| 9 | 0x8049e26d7b63fee905 | 16.0 | 133 | CUSTOM | 0.66 | 8.57 | 0.9% | 0.0685 |
| 10 | 0x6cdf7d0067868b6361 | 31.0 | 11 | CUSTOM | 0.02 | 0.01 | 0.0% | 0.0186 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2100 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 20 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 10 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 2001 - 2100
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 10
- **Profitable**: 10 (100%)
- **Average PnL**: 63.34 USDC
- **Average Max DD**: 4.4%

### Top Candidate
- **Label**: 0x01b4f80f5f77d5b9c9f6bb163ad0f64b1001372e
- **Score**: 27.4427
- **Final PnL**: 130.62 USDC
- **Max Drawdown**: 3.76 USDC (0.4%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x01b4f80f5f77d5b9c9f6bb163ad0f64b1001372e**

---

## Trader 0x490e807c5a431752be (slice 1101-1200, PnL=314.04 USDC)

**基本信息（来自 Top Copy-Trading Signals 表）**:

| 字段 | 值 |
|------|----|
| Leaderboard 区间 | 1101-1200 |
| Slice 内名次 | 3 |
| Days | 88.0 |
| Median 单笔仓位 (USDC) | 102 |
| Template | CUSTOM |
| 回测 PnL (USDC) | 314.04 |
| Max Drawdown (USDC) | 153.56 |
| Max DD% | 15.4% |
| Score (PnL / (1 + max_dd)) | 2.0318 |

**所在区间 Top Copy-Trading Signals 表片段**:

```markdown
| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0x14f66f7e5ca69e756c | 8.0 | 35 | CUSTOM | 17038.12 | 0.00 | 0.0% | 17038.1213 |
| 2 | 0x095dcfb123a4bc035e | 54.0 | 194 | CUSTOM | 3.50 | 0.48 | 0.0% | 2.3692 |
| 3 | 0x490e807c5a431752be | 88.0 | 102 | CUSTOM | 314.04 | 153.56 | 15.4% | 2.0318 |
| 4 | 0x6ce22b6a995836c098 | 16.0 | 713 | CUSTOM | 154.18 | 99.24 | 9.9% | 1.5381 |
| 5 | 0x4fa84c759429e1e976 | 57.0 | 613 | CUSTOM | 51.73 | 61.47 | 6.1% | 0.8280 |
| 6 | 0x0914c946a8e2843113 | 32.0 | 115 | CUSTOM | 150.83 | 191.61 | 19.2% | 0.7831 |
| 7 | 0xd362566464efa05a15 | 81.0 | 19 | CUSTOM | 5.39 | 6.96 | 0.7% | 0.6770 |
| 8 | 0x6828e04b468e17d92f | 87.0 | 129 | CUSTOM | 30.41 | 47.24 | 4.7% | 0.6304 |
| 9 | 0x1da35a47ce2aae3572 | 29.0 | 12 | CUSTOM | 23.97 | 40.98 | 4.1% | 0.5711 |
| 10 | 0x54b7db855206df0c7c | 21.0 | 30 | CUSTOM | 6.27 | 46.38 | 4.6% | 0.1324 |
```

**该区间整体 Summary**:

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1200 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 19 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 12 |

---

**该区间使用的回测配置**:

## Configuration

- Time window: 90 days
- Rank range: 1101 - 1200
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

**该区间整体 Interpretation 摘要**:

## Interpretation

### Summary Statistics
- **Total signals**: 12
- **Profitable**: 12 (100%)
- **Average PnL**: 1482.83 USDC
- **Average Max DD**: 7.1%

### Top Candidate
- **Label**: 0x14f66f7e5ca69e756cac1bfd4c7c8ac3a7fd15c4
- **Score**: 17038.1213
- **Final PnL**: 17038.12 USDC
- **Max Drawdown**: 0.00 USDC (0.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x14f66f7e5ca69e756cac1bfd4c7c8ac3a7fd15c4**

---
