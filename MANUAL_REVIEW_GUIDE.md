# 人工审阅交易流水指南

## 📋 审阅准备

### 文件位置
- CSV 文件：`review_trades_<rank>_<user12>.csv`（共 30 个）
- 汇总 JSON：`detailed_review_top30.json`
- 汇总报告：`DEEP_VALIDATION_REPORT.md`

### 推荐审阅顺序（优先度）

**第一梯队**（异常最少 + realized 高）：
1. `review_trades_25_0x6ce22b6a9958.csv` — Rank 25, **0 异常**, Realized 147.04
2. `review_trades_26_0x7cc98bd686c5.csv` — Rank 26, **0 异常**, Realized 143.83
3. `review_trades_27_0x480d013bf66.csv` — Rank 27, 3 异常, Realized 143.82
4. `review_trades_29_0xd1780c09a7c3.csv` — Rank 29, 2 异常, Realized 137.64

**第二梯队**（高 realized + 低异常）：
5. `review_trades_1_0xb077e7482c6b.csv` — Rank 1, 异常不多, Realized 2440 (top)
6. `review_trades_4_0xb8c4482802bb.csv` — Rank 4, DD 仅 2.56%, Realized 617
7. `review_trades_14_0xda359f9af90.csv` — Rank 14, DD 0.61%, Realized 258

---

## 🔍 审阅要点（逐项检查）

### 1️⃣ 交易时间分布
**查看列**：`datetime_utc`

**刷单特征**：
- 大量交易集中在几分钟甚至几秒钟内
- 同一市场在极短时间内（<1秒）重复买卖
- 24小时不间断交易（可能为机器人）

**如何快速发现**：
- 在 CSV 中按 `datetime_utc` 排序，观察时间差值
- 或统计每分钟交易笔数，看是否有峰值

### 2️⃣ 买卖交替模式
**查看列**：`side`, `market`, `datetime_utc`

**对敲/刷单特征**：
- 同一 `market` 内，BUY 和 SELL 交替出现
- 买卖数量、价格完全相同或接近
- 连续交易方向频繁切换（10笔内切换多次）

**快速筛选**：
```bash
# 提取特定市场的交易并按时间排序
grep "market_name" review_trades_XX_XXX.csv | sort
```

### 3️⃣ 交易规模分析
**查看列**：`size`, `notional`

**异常特征**：
- 大量极小额交易（< 1 USDC）→ 刷单消耗手续费
- 固定金额交易（如 always 10.0, 100.0）→ 机器人模式
- 交易规模与市场流动性不匹配（大额但价格跳变剧烈）

### 4️⃣ 价格合理性
**查看列**：`price`

**注意**：
- Polymarket 价格是 probability (0-1)，正常范围 0.01-0.99
- 异常价格：0.0, 1.0, 或极端值（可能为测试或错误数据）

### 5️⃣ tx_id 字段
**查看列**：`tx_id`

**现状**：
- 几乎所有候选的 `tx_id` 为空（API 未返回）
- 这意味着无法直接在链上验证这些交易
- **可信度降低**：数据可能来自内部系统或缓存

**建议**：
- 对于大额/关键交易，手动去 Etherscan 搜索钱包地址和时间验证
- 如果 tx_id 为空但其他数据正常，可能是 API 限制，不算异常

### 6️⃣ 市场多样性 vs 异常
**观察**：
- 低异常候选：涉及市场数相对较少（如 Rank 25 仅 24 个市场）
- 高异常候选：涉及数百上千市场（如 Rank 19 3100 笔跨 200+ 市场）

**判断**：
- 专注少量市场 → 可能为真实策略（可深挖）
- 分散到大量市场 → 可能为高频刷单（难复制）

---

## 🛠️ 审阅工具建议

### 快速筛选（命令行）
```bash
# 1. 查看文件基本信息
wc -l review_trades_XX_*.csv  # 交易笔数

# 2. 统计各 market 的交易次数（找出最活跃市场）
cut -d',' -f3 review_trades_XX_*.csv | sort | uniq -c | sort -nr | head -20

# 3. 检查买卖比例
grep -c "BUY" review_trades_XX_*.csv
grep -c "SELL" review_trades_XX_*.csv

# 4. 找出最小/最大交易额
cut -d',' -f6 review_trades_XX_*.csv | sort -n | head -10  # 最小
cut -d',' -f6 review_trades_XX_*.csv | sort -nr | head -10 # 最大
```

### 人工浏览（推荐）
用 Excel / Google Sheets / Numbers 打开 CSV：
1. 按 `datetime_utc` 排序，翻看时间连续性
2. 按 `market` 分组，观察同一市场的买卖模式
3. 筛选 `side` 列，查看同一市场买入卖出是否交替
4. 排序 `notional`，查看是否有固定金额模式

### 高级分析（Python）
如果熟悉 Python，可运行脚本计算：
- 买卖交替率 = 方向变化次数 / 总交易数
- 最大持仓窗口（同一方向连续交易）
- 盈亏分布（需关联 positions 数据）

---

## ⚠️  红绿灯判断标准

### 🟢 可信（建议跟单）
- 交易时间分布合理（非毫秒级高频）
- 买卖交替率 < 30%
- 主要市场 3-5 个，有专注领域
- 大额交易占比正常（无大量 <1 USDC 刷单）
- 异常警告 0-3 条

**当前符合**：Rank 25, 26, 27, 29

### 🟡 存疑（需要进一步验证）
- 买卖交替频繁（>50%）
- 涉及市场 > 100 个（分散度过高）
- 大量固定金额交易
- 异常警告 4-10 条

**当前符合**：多数 Rank 10-20

### 🔴 高风险（不建议跟单）
- 极短时间密集交易（<0.1秒间隔）
- 明显对敲模式（相同 market+size+price 反向）
- 90天交易 > 2000 笔且 realized PnL 不高
- 异常警告 > 15 条 + 高频小额

**当前符合**：Rank 11 (178 异常), Rank 5 (DD 14%), Rank 3 (DD 14%)

---

## 📊 快速决策表（简化版）

基于已汇总数据（`detailed_review_top30.json`）：

| Rank | 钱包 | Realized | 异常数 | DD% | 判断 |
|------|------|----------|--------|-----|------|
| 25 | 0x6ce22b | 147.04 | 0 | ? | ✅ 可信 |
| 26 | 0x7cc98b | 143.83 | 0 | ? | ✅ 可信 |
| 27 | 0x480d0 | 143.82 | 3 | ? | ✅ 可信 |
| 29 | 0xd1780 | 137.64 | 2 | ? | ✅ 可信 |
| 1 | 0xb077e | 2440.13 | ~8 | 1.62% | 🟡 存疑（但 realized 极高） |
| 4 | 0xb8c44 | 616.78 | ~12 | 2.56% | 🟡 存疑 |
| 14 | 0xda359 | 258.51 | 6 | 0.61% | 🟡 存疑 |

> 注：DD% 数据在 `signals_ranked_realized_primary.csv` 中查询完整值

---

## 🎯 最终建议

1. **优先人工审查** `review_trades_25-27_29.csv`（4个文件）
2. 如果这 4 个看起来正常（无刷单、对敲），可考虑作为推荐候选
3. Rank 1 虽然 realized 高，但异常较多，需谨慎
4. 所有 top 10 都分布在不同 slice，无明显重复，说明筛选有效

---

## 📞 如何向我反馈

审阅后，你可以：
- 说"这些候选没问题，推荐跟单" → 我生成最终配置建议
- 说"候选 X 有问题（具体说明）" → 我重新评估或剔除
- 说"需要更多数据" → 我补充其他维度的分析
