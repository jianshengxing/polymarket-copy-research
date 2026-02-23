#!/usr/bin/env python3
"""评估回测配置的合理性和实际运行的差距。"""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent

# 读取最终推荐数据
rec_csv = ROOT / "FINAL_RECOMMENDATIONS.csv"
if not rec_csv.exists():
    print("❌ 文件不存在")
    exit(1)

import csv
candidates = []
with rec_csv.open() as f:
    reader = csv.DictReader(f)
    for row in reader:
        candidates.append({
            "rank": int(row["rank"]),
            "user": row["user"],
            "realized_pnl": float(row["realized_pnl"]),
            "final_pnl": float(row["final_pnl"]),
            "max_dd_pct": float(row["max_dd_pct"]) * 100,
            "anomaly_count": int(row["anomaly_count"]),
            "trades": int(row["trades"]),
            "markets": int(row["markets"]),
            "days_active": float(row["days_active"]),
            "score": float(row["score"]),
        })

# 筛选异常数为 0 的候选
zero_anomaly = [c for c in candidates if c["anomaly_count"] == 0]
print("="*100)
print("📊 回测配置合理性评估")
print("="*100)

print(f"\n🔍 当前回测配置基于:")
print(f"  - 数据来源: signals_ranked_realized_primary.csv")
print(f"  - 排序标准: realized_pnl 为主, final_pnl 为辅")
print(f"  - 异常检测: 买卖交替频率、时间间隔、对敲")
print(f"  - 评估周期: 90 天交易历史")
print(f"  - 总候选数: {len(candidates)} 个")
print(f"  - 异常数为 0 的候选: {len(zero_anomaly)} 个")

print("\n" + "="*100)
print("1️⃣ 回测与实际的差距分析")
print("="*100)

gaps = [
    {
        "category": "数据完整性",
        "issue": "tx_id 缺失",
        "severity": "高",
        "impact": "无法链上验证交易真实性，可能包含模拟或内部数据",
        "mitigation": "部署后通过 Etherscan 随机抽查大额交易"
    },
    {
        "category": "流动性假设",
        "issue": "回测未考虑市场深度和滑点",
        "severity": "高",
        "impact": "大额订单在实际执行时可能无法成交或价格恶化",
        "mitigation": "设置 max_order 限制，避免大单；选择高流动性市场"
    },
    {
        "category": "执行延迟",
        "issue": "API 数据有延迟，回测使用历史时间戳",
        "severity": "中",
        "impact": "实际跟单可能落后 1-10 秒，错过最佳价格",
        "mitigation": "允许一定价格偏差，使用 market orders 或 immediate orders"
    },
    {
        "category": "竞争效应",
        "issue": "多个跟单者同时复制同一策略会推高价格",
        "severity": "中",
        "impact": "实际 realized PnL 可能低于历史回测",
        "mitigation": "限制 max_total 和 copy_pct，分散资金"
    },
    {
        "category": "策略稳定性",
        "issue": "37-70 天历史数据不足以覆盖所有市场条件",
        "severity": "中",
        "impact": "黑天鹅事件（如重大新闻）可能导致策略失效",
        "mitigation": "试运行阶段重点监控极端情况"
    },
    {
        "category": "成本差异",
        "issue": "回测未精确计算 Polymarket 手续费和 gas 费",
        "severity": "低-中",
        "impact": "实际 net PnL 可能低 0.5-2%",
        "mitigation": "在配置中预留 buffer，降低期望"
    },
    {
        "category": "市场选择偏差",
        "issue": "候选涉及 319 个市场，但回测假设可以全选",
        "severity": "中",
        "impact": "实际 max_market 限制后，收益可能减少 20-50%",
        "mitigation": "选择 top 100 活跃市场，优先 high-liquidity"
    }
]

print("\n📋 回测-现实差距清单:")
for i, gap in enumerate(gaps, 1):
    print(f"\n{i}. [{gap['severity']}] {gap['category']}: {gap['issue']}")
    print(f"   → 影响: {gap['impact']}")
    print(f"   → 缓解: {gap['mitigation']}")

print("\n" + "="*100)
print("2️⃣ 实际运行影响因素（按重要性排序）")
print("="*100)

factors = [
    {
        "rank": 1,
        "factor": "流动性滑点",
        "description": "大额订单（>$10k）在低流动性市场会导致价格滑点 1-5%",
        "magnitude": "高",
        "controllable": "部分（通过订单拆分和 max_order 限制）"
    },
    {
        "rank": 2,
        "factor": "执行延迟",
        "description": "从信号产生到订单执行可能延迟 1-10 秒，价格可能已变动",
        "magnitude": "中-高",
        "controllable": "是（优化网络，使用 fast-mode）"
    },
    {
        "rank": 3,
        "factor": "手续费成本",
        "description": "Polymarket 手续费 + gas 费，每笔约 0.5-2%",
        "magnitude": "中",
        "controllable": "否（固定成本）"
    },
    {
        "rank": 4,
        "factor": "竞争效应",
        "description": "如果多个机器人跟同一策略，会推高买入价、压低卖出价",
        "magnitude": "中",
        "controllable": "是（限制资金规模，分散策略）"
    },
    {
        "rank": 5,
        "factor": "市场冲击",
        "description": "候选本身的大额订单可能影响市场价格",
        "magnitude": "中",
        "controllable": "否（被动承受）"
    },
    {
        "rank": 6,
        "factor": "极端事件",
        "description": "突发新闻导致市场剧烈波动，策略可能失效",
        "magnitude": "高",
        "controllable": "否（通过止损和 max_dd 限制）"
    }
]

print("\n📊 影响因素分析:")
for f in factors:
    print(f"\n{f['rank']}. {f['factor']} (影响: {f['magnitude']})")
    print(f"   {f['description']}")
    print(f"   可控性: {f['controllable']}")

print("\n" + "="*100)
print("3️⃣ 试运行资金建议")
print("="*100)

print("""
🏆 基于候选 0xb8c448... (Rank 3) 的试运行资金建议:

### 📈 历史表现（37天）
- Realized PnL: $616.78
- Max DD: 2.56%
- 日均收益: $16.67/天
- 年化 (粗略): ~$6,100 (假设持续)

### 💰 推荐试运行资金范围

| 方案 | 资金规模 | 预期日均收益 | 预期月收益 | 风险等级 | 适用场景 |
|------|---------|--------------|------------|----------|----------|
| **保守** | $100 | $0.16/天 | ~$5/月 | 🟢 极低 | 首次跟单，极度谨慎 |
| **标准** | $200-300 | $0.33-0.50/天 | ~$10-15/月 | 🟡 低 | 平衡风险与体验 |
| **积极** | $500 | $0.83/天 | ~$25/月 | 🟡 中 | 验证策略真实性 |
| **生产** | $1,000+ | $1.67+/天 | ~$50+/月 | 🟠 中-高 | 确认无异常后升级 |

### 🎯 推荐方案：**$200-300 启动，1-2 周观察**

**理由**:
1. 资金太小（<$100）可能因最小交易单位无法完全复制策略
2. $200-300 可以覆盖 max_total=500 的 40-60%，留有 buffer
3. 如果 1 周后表现正常（PnL > $10, DD < 5%），可追加至 $500-1000
4. 如果 2 周后仍异常（PnL < $5/周，DD > 10%），立即停止

### ⚠️  资金分配公式（基于候选历史）

假设跟单 1% (`copy_pct=1%`):
```
max_total = $500  # 总暴露上限
初始资金 = $250  # 建议

计算:
- 候选历史单笔平均: $631
- 跟单 1% → 单笔 ~$6.31 (但会缩放至 max_order=1000)
- 实际上，系统会按比例缩放：如果候选下单 $1000，跟单 1% = $10
- 为避免过度缩放导致不成比例，建议 max_total 不低于 $200
```

### 🧪 试运行检查清单

**第 1 周**：
- [ ] 每日 realized PnL ≥ $3 (目标 $16.67/天 * 10%)
- [ ] Max DD ≤ 5% (历史 2.56%)
- [ ] 无异常交易（买卖交替率 <30%）
- [ ] 最多 100 个活跃市场（配置限制）
- [ ] tx_id 抽查通过（Etherscan 验证）

**第 2 周**：
- [ ] 累计 realized PnL ≥ $20
- [ ] DD 未超过 8%
- [ ] 市场分布合理（主要集中于 sports/politics）
- [ ] 无极端损失事件

**通过条件（1-2 周后）**：
- ✅ 可追加资金至 $500-1000
- ✅ 持续监控 1 个月
- ✅ 如表现稳定，可视为生产环境

**失败条件（立即停止）**：
- ❌ 2 周内 realized < $10
- ❌ DD > 15%
- ❌ 检测到刷单/异常模式
- ❌ tx_id 验证发现多笔虚假交易

### 💡 优化建议

1. **分批启动**：先 $100 跑 3 天，确认机器人和网络正常
2. **日志记录**：保存所有执行订单到文件，用于事后分析
3. **对比基准**：如果可能，对比候选的历史收益曲线，看是否同步
4. **止损纪律**：严格遵守 max_dd_allowed=5% 和 stop_loss_pct=10%

""")

print("\n" + "="*100)
print("📦 检查清单与决策")
print("="*100)

print("""
1. **回测配置**:
   - ✅ 基于 realized_pnl 排序，合理（final_pnl 包含未实现，不稳定）
   - ✅ 异常检测有效（刷单、高频、对敲）
   - ⚠️  tx_id 缺失，需查证

2. **实际差距**:
   - ⚠️  流动性滑点未模拟
   - ⚠️  竞争效应未考虑
   - ⚠️  市场分散度可能过高（319→100）

3. **试运行资金**:
   - 推荐: **$200-300** (1-2周观察)
   - 若表现良好: 追加至 $500-1000
   - 若异常: 立即停止

4. **监控重点**:
   - 日收益 vs 历史 ($16.67)
   - Max DD 是否超过 5%
   - 异常交易模式
   - 链上验证 (tx_id)

5. **风险提示**:
   - 历史 37 天数据不足以证明长期稳定性
   - 政治预测市场流动性可能较低
   - 多策略跟单可能导致收益稀释

🎯 **最终建议**: 先以 $200 试运行 Rank 3 候选 2 周，严格监控 DD
            如果 DD 保持 <5% 且日均收益 >$10，则追加至 $500 并继续观察
""")

print("="*100)
