#!/usr/bin/env python3
"""生成跟单配置文件（基于候选 0xb8c448... - Rank 3）。"""

from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

config = {
    "wallet": "0xb8c4482802bbc9256926cde54b3daa03ee8e7385",
    "copy_pct": 1.0,  # 复制该候选的 1% 仓位
    "max_order": 1000.0,  # USDC，单笔订单上限
    "max_market": 100,  # 最多跟踪多少个市场（原候选有319，需限制）
    "max_total": 500.0,  # USDC，总 exposure 上限
    "stop_loss_pct": 10.0,  # 可选：整体止损线
    "take_profit_pct": None,  # 可选：止盈线（根据策略定）
    "min_realized_pnl": 0.0,  # 最小 realized PnL 阈值，低于此值暂停复制
    "max_dd_allowed": 5.0,  # 允许的最大回撤（%），超过则暂停
    "monitoring": {
        "check_frequency_hours": 6,  # 每6小时检查一次策略状态
        "daily_report": True,  # 每日生成表现报告
        "alert_on_dd_spike": True,  # 回撤突增时报警
    },
    "filters": {
        "include_markets": [],  # 空表示全选，或指定市场类型如 ["nba", "cfb"]
        "exclude_markets": [],  # 排除特定市场
        "min_market_liquidity": 10000,  # 最小流动性（USDC），防止低流动性市场
        "max_position_size_pct": 5.0,  # 单个市场占总跟单资金的比例上限（%）
    },
    "safety": {
        "enable_blacklist": True,  # 启用黑名单（如果候选被举报）
        "max_concurrent_trades": 20,  # 同时持仓市场上限
        "require_tx_id": False,  # tx_id 缺失但仍跟单（已知风险）
        "chain_verification": "after_24h"  # 24小时后抽查链上记录
    },
    "metadata": {
        "source": "Polymarket Copy Research - Final Recommendations",
        "candidate_rank_original": 4,
        "candidate_rank_final": 3,
        "anomaly_count": 0,
        "max_dd_historical": 2.56,  # %
        "realized_pnl_historical": 616.78,  # USDC (37天)
        "notes": "首选候选，异常数为0，风险控制优秀。注意市场分散度高，已限制max_market=100。"
    }
}

# 生成 YAML 配置（纯文本，不使用 yaml 库）
yaml_content = f"""wallet: {config['wallet']}
copy_pct: {config['copy_pct']}
max_order: {config['max_order']}
max_market: {config['max_market']}
max_total: {config['max_total']}
stop_loss_pct: {config['stop_loss_pct']}
take_profit_pct: {config['take_profit_pct']}
min_realized_pnl: {config['min_realized_pnl']}
max_dd_allowed: {config['max_dd_allowed']}

monitoring:
  check_frequency_hours: {config['monitoring']['check_frequency_hours']}
  daily_report: {str(config['monitoring']['daily_report']).lower()}
  alert_on_dd_spike: {str(config['monitoring']['alert_on_dd_spike']).lower()}

filters:
  include_markets: {config['filters']['include_markets']}
  exclude_markets: {config['filters']['exclude_markets']}
  min_market_liquidity: {config['filters']['min_market_liquidity']}
  max_position_size_pct: {config['filters']['max_position_size_pct']}

safety:
  enable_blacklist: {str(config['safety']['enable_blacklist']).lower()}
  max_concurrent_trades: {config['safety']['max_concurrent_trades']}
  require_tx_id: {str(config['safety']['require_tx_id']).lower()}
  chain_verification: {config['safety']['chain_verification']}

metadata:
  source: {config['metadata']['source']}
  candidate_rank_original: {config['metadata']['candidate_rank_original']}
  candidate_rank_final: {config['metadata']['candidate_rank_final']}
  anomaly_count: {config['metadata']['anomaly_count']}
  max_dd_historical: {config['metadata']['max_dd_historical']}
  realized_pnl_historical: {config['metadata']['realized_pnl_historical']}
  notes: {config['metadata']['notes']}
"""

config_path = ROOT / "copy_config_0xb8c448.yaml"
with config_path.open("w") as f:
    f.write(yaml_content)

print(f"✅ 已生成跟单配置: {config_path}")

# 同时生成一个简化的 JSON 版本（供程序读取）
import json
json_path = ROOT / "copy_config_0xb8c448.json"
with json_path.open("w") as f:
    json.dump(config, f, indent=2)
print(f"✅ 已生成 JSON 配置: {json_path}")

# 生成部署说明文档
doc_path = ROOT / "DEPLOYMENT_INSTRUCTIONS.md"
with doc_path.open("w", encoding="utf-8") as f:
    f.write("# 跟单配置部署指南\n\n")
    f.write(f"**候选**: 0xb8c4482802bbc9256926cde54b3daa03ee8e7385 (Rank 3)\n")
    f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    
    f.write("## 📋 配置参数说明\n\n")
    f.write("| 参数 | 值 | 说明 |\n")
    f.write("|------|----|------|\n")
    f.write("| `wallet` | `0xb8c448...` | 目标钱包地址 |\n")
    f.write("| `copy_pct` | `1%` | 复制该候选的 1% 仓位\n")
    f.write("| `max_order` | `1000 USDC` | 单笔订单上限 |\n")
    f.write("| `max_market` | `100` | 最多跟踪 100 个市场（原候选 319，需限制） |\n")
    f.write("| `max_total` | `500 USDC` | 总暴露上限 |\n")
    f.write("| `stop_loss_pct` | `10%` | 整体回撤超过 10% 暂停 |\n")
    f.write("| `max_dd_allowed` | `5%` | 允许的最大回撤，超过则告警 |\n")
    
    f.write("\n## 🚀 部署步骤\n\n")
    f.write("1. **确认配置文件**：检查 `copy_config_0xb8c448.yaml` 参数\n")
    f.write("2. **加载配置**：将 YAML 文件导入跟单机器人系统\n")
    f.write("3. **设置监控**：配置 Slack/Telegram 报警（如有）\n")
    f.write("4. **小资金启动**：建议初始资金 $100-200，测试 1 周\n")
    f.write("5. **每日检查**：查看 `daily_report`，对比 PnL 与历史数据\n\n")
    
    f.write("## ⚠️  风险提示\n\n")
    f.write("- **tx_id 缺失**：无法完全链上验证，部署后随机抽查大额交易\n")
    f.write("- **市场分散**：原候选涉及 319 市场，已限制 max_market=100，可能错过部分收益\n")
    f.write("- **历史局限性**：37 天数据可能不足以覆盖所有市场条件\n")
    f.write("- **流动性风险**：某些小众市场跟单时可能无法成交\n\n")
    
    f.write("## 📈 监控指标\n\n")
    f.write("每日检查：\n")
    f.write("- `realized_pnl` vs 历史日均 ($16.67/天)\n")
    f.write("- `max_dd` 是否超过 5%（历史为 2.56%）\n")
    f.write("- 活跃市场数是否 < 100\n")
    f.write("- 有无异常交易（买卖交替、高频）\n\n")
    
    f.write("## 🛑 停止条件\n\n")
    f.write("出现以下情况立即停止跟单：\n")
    f.write("- 回撤超过 10%\n")
    f.write("- 连续 3 天 realized_pnl < $5\n")
    f.write("- 检测到异常模式（买卖交替率 >50%）\n")
    f.write("- 目标钱包有异常行为（如大量小额刷单）\n")
    
    f.write(f"\n**完整分析**: 参考 `RANK3_FULL_ANALYSIS.md` 和 `ZERO_ANOMALIES_COMPARISON.md`\n")

print(f"✅ 已生成部署说明: {doc_path}")

print("\n" + "="*100)
print("📦 跟单配置包已就绪")
print("="*100)
print("包含文件:")
print("  - copy_config_0xb8c448.yaml   (YAML 格式配置)")
print("  - copy_config_0xb8c448.json   (JSON 格式配置)")
print("  - DEPLOYMENT_INSTRUCTIONS.md  (部署指南)")
print("\n🎯 下一步: 将 YAML 文件导入你的跟单机器人系统")
print("="*100)
