#!/usr/bin/env python3
"""展示深度验证报告，重点突出异常和 realized vs final PnL 差异。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
report_path = ROOT / "validation_report_top10.json"

if not report_path.exists():
    print("验证报告不存在，请先运行 deep_validation_top10.py")
    exit(1)

data = json.loads(report_path.read_text())

print("="*100)
print("TOP 10 CANDIDATES 深度验证报告")
print("="*100)

for idx, cand in enumerate(data, 1):
    print(f"\n[{idx}] {cand['label']} ({cand['user']})")
    print("-"*80)
    
    signals = cand.get("signals_data", {})
    trades = cand.get("trades_fetched", 0)
    positions = cand.get("positions", {})
    analysis = cand.get("trade_analysis", {})
    
    print(f"交易历史: {trades} 笔")
    print(f"涉及市场: {analysis.get('unique_markets', 'N/A')} 个")
    print(f"平均交易规模: {analysis.get('avg_notional', 0):.2f} USDC")
    print(f"当前未平仓: {positions.get('count', 0)} 个，价值 {positions.get('total_current_value', 0):.2f} USDC")
    print(f"未平仓浮动PnL: {positions.get('total_cash_pnl', 0):.2f} USDC")
    
    if signals:
        print(f"\nSignals 记录 (slice: {signals.get('slice')}):")
        print(f"  MTM PnL: {signals.get('final_pnl', 0):.2f} USDC")
        print(f"  Realized PnL: {signals.get('realized_pnl', 0):.2f} USDC")
        diff = signals.get('final_pnl', 0) - signals.get('realized_pnl', 0)
        print(f"  差额 (未实现): {diff:.2f} USDC")
        print(f"  Max DD: {signals.get('max_drawdown', 0):.2f} USDC")
        print(f"  Score: {signals.get('score', 0):.4f}")
    
    anomalies = analysis.get('anomalies', [])
    if anomalies:
        print("\n⚠️  异常检测:")
        for a in anomalies[:5]:  # 只显示前5个
            print(f"  - {a}")
        if len(anomalies) > 5:
            print(f"  ... 还有 {len(anomalies)-5} 条")
    else:
        print("\n✅ 未发现明显异常")
    
    mtm_check = cand.get('mark_to_market_check', 'UNKNOWN')
    print(f"\nMark-to-Market 检查: {mtm_check}")

print("\n" + "="*100)
print("关键发现总结:")
print("="*100)

# 汇总
high_unrealized = []
for cand in data:
    signals = cand.get("signals_data", {})
    if signals:
        diff = signals.get('final_pnl', 0) - signals.get('realized_pnl', 0)
        if abs(diff) > 50:  # 未实现部分 > 50 USDC
            high_unrealized.append({
                "label": cand['label'][:20] + "...",
                "diff": diff,
                "final": signals.get('final_pnl', 0),
                "realized": signals.get('realized_pnl', 0),
            })

if high_unrealized:
    print("\n高未实现PnL候选 (final - realized > 50 USDC):")
    for h in sorted(high_unrealized, key=lambda x: -abs(x['diff'])):
        print(f"  {h['label']}: final={h['final']:.2f}, realized={h['realized']:.2f}, diff={h['diff']:.2f}")

anomalies_count = sum(1 for c in data if c.get('trade_analysis', {}).get('anomalies'))
print(f"\n存在异常警告的候选数: {anomalies_count}/{len(data)}")

# 关于排名计算方式的说明
print("\n📊 排名计算方式说明:")
print("  当前 signals_ranked.csv 使用 score = final_pnl / (1 + max_drawdown)")
print("  final_pnl = equity - starting_capital (包含未平仓的 MTM)")
print("  另有 signals_ranked_by_realized.csv 使用 realized_pnl 计算 score")
print("\n如果用户要求按已实现收益排名，请确认是否需要切换主排名文件。")
