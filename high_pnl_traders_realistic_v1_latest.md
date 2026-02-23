# High-PnL Traders – Baseline vs Realistic v1 回测对比（基于最新 signals_ranked_*）

本报告基于重新跑过的各 rank 区间 `signals_ranked_{start}_{end}.csv` 中 `final_pnl >= 300` 的信号，使用 90 天窗口、1% copy、max_order=1000、max_market=100、max_total=500，对每个地址分别在 Baseline 与 Realistic v1 模式下做回测，并给出对比。

## 0x14f66f7e5ca69e756cac1bfd4c7c8ac3a7fd15c4  （Leaderboard 区间 1101-1200，signals_ranked PnL=17038.12）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 86 | 86 |
| final_pnl (USDC) | 17038.12 | 16992.15 |
| max_drawdown (USDC) | 0.0 | 0.15 |
| max_dd_pct | 0.00% | 0.01% |
| gas_cost_usd | - | 0.2236 |
| skipped_cap | 4 | 4 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-0.27%

---

## 0xec1ad39664a7ecb9f8eb95ceac220a269a373501  （Leaderboard 区间 2201-2300，signals_ranked PnL=1178.58）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 78 | 78 |
| final_pnl (USDC) | 1178.58 | 1175.31 |
| max_drawdown (USDC) | 7.97 | 7.94 |
| max_dd_pct | 0.80% | 0.79% |
| gas_cost_usd | - | 0.2028 |
| skipped_cap | 0 | 0 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-0.28%

---

## 0x95b8852c39a5924e2986e1f49ecb9335cb1d47c9  （Leaderboard 区间 2501-2600，signals_ranked PnL=1165.57）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 776 | 776 |
| final_pnl (USDC) | 1165.57 | 1140.92 |
| max_drawdown (USDC) | 143.39 | 143.02 |
| max_dd_pct | 14.34% | 14.30% |
| gas_cost_usd | - | 2.0176 |
| skipped_cap | 9 | 9 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-2.11%

---

## 0xed61f86bb5298d2f27c21c433ce58d80b88a9aa3  （Leaderboard 区间 1901-2000，signals_ranked PnL=1142.19）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 2860 | 2860 |
| final_pnl (USDC) | 1142.41 | 1118.55 |
| max_drawdown (USDC) | 34.02 | 34.39 |
| max_dd_pct | 3.40% | 3.44% |
| gas_cost_usd | - | 7.436 |
| skipped_cap | 0 | 0 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-2.09%

---

## 0xd399ba186f89721f79e0a72bfa6c9babd2e13f46  （Leaderboard 区间 1801-1900，signals_ranked PnL=816.55）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 182 | 182 |
| final_pnl (USDC) | 816.55 | 811.48 |
| max_drawdown (USDC) | 228.64 | 227.42 |
| max_dd_pct | 22.86% | 22.74% |
| gas_cost_usd | - | 0.4732 |
| skipped_cap | 0 | 0 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-0.62%

---

## 0xb8c4482802bbc9256926cde54b3daa03ee8e7385  （Leaderboard 区间 1301-1400，signals_ranked PnL=720.58）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 613 | 613 |
| final_pnl (USDC) | 720.58 | 707.31 |
| max_drawdown (USDC) | 25.57 | 25.54 |
| max_dd_pct | 2.56% | 2.55% |
| gas_cost_usd | - | 1.5938 |
| skipped_cap | 0 | 0 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-1.84%

---

## 0x683ab46bc8f3d5548d63bf9210d5ab4e2fb2274e  （Leaderboard 区间 2101-2200，signals_ranked PnL=572.13）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 838 | 838 |
| final_pnl (USDC) | 572.13 | 560.66 |
| max_drawdown (USDC) | 79.49 | 79.96 |
| max_dd_pct | 7.95% | 8.00% |
| gas_cost_usd | - | 2.1788 |
| skipped_cap | 84 | 84 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-2.00%

---

## 0xcb59ea1babf3b26ea50088057e427ab0ed8f0a22  （Leaderboard 区间 2801-2900，signals_ranked PnL=445.13）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 130 | 130 |
| final_pnl (USDC) | 445.13 | 440.89 |
| max_drawdown (USDC) | 119.94 | 119.51 |
| max_dd_pct | 11.99% | 11.95% |
| gas_cost_usd | - | 0.338 |
| skipped_cap | 291 | 291 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-0.95%

---

## 0x89f36b420349ea3e898108d09f1e39d1a78ddfff  （Leaderboard 区间 1701-1800，signals_ranked PnL=386.92）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 3000 | 3000 |
| final_pnl (USDC) | 386.92 | 382.24 |
| max_drawdown (USDC) | 30.77 | 30.73 |
| max_dd_pct | 3.08% | 3.07% |
| gas_cost_usd | - | 7.8 |
| skipped_cap | 0 | 0 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-1.21%

---

## 0x62cf46cd4c3af254dccfc37a7f93de265b4b5826  （Leaderboard 区间 2001-2100，signals_ranked PnL=355.23）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 210 | 210 |
| final_pnl (USDC) | 355.23 | 352.5 |
| max_drawdown (USDC) | 234.74 | 234.08 |
| max_dd_pct | 23.47% | 23.41% |
| gas_cost_usd | - | 0.546 |
| skipped_cap | 344 | 344 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-0.77%

---

## 0x490e807c5a431752bee1a5b48cbfbcb4a45773ad  （Leaderboard 区间 1101-1200，signals_ranked PnL=310.91）

### 回测指标对比

| 指标 | Baseline | Realistic v1 |
|------|----------|--------------|
| copied_trades | 281 | 281 |
| final_pnl (USDC) | 310.91 | 308.13 |
| max_drawdown (USDC) | 153.56 | 153.1 |
| max_dd_pct | 15.36% | 15.31% |
| gas_cost_usd | - | 0.7306 |
| skipped_cap | 1477 | 1477 |
| skipped_liquidity | - | 0 |

**Pnl 压缩比（(Realistic - Baseline) / Baseline）**：-0.89%

---
