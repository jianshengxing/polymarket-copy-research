# Refactor: Configurable Time Range + Skip Bad Traders

## TL;DR

> **Quick Summary**: Add configurable time range (days parameter) and skip logic for traders with bad metrics. Record skipped traders for audit.
>
> **Deliverables**:
> - `--days` parameter throughout the pipeline
> - Generic column names with `window_days` column
> - Two-stage skip logic with `skipped_traders.csv`
> - Updated `auto_analyze.py` with all new parameters
>
> **Estimated Effort**: Medium
> **Parallel Execution**: YES - 3 waves
> **Critical Path**: Config → analyze_traders → filter_candidates → auto_analyze

---

## Context

### Original Request
1. Choose the time range to analyze (7d, 30d, 90d, 180d, 365d)
2. Skip traders with bad metrics and record them

### Interview Summary
**Key Discussions**:
- Time ranges: Flexible --days parameter (any positive int), document presets as recommended
- Skip criteria: Two-stage approach
  - Stage 1 (pre-backtest): Open PnL < -5000 USDC, total trades < 20
  - Stage 2 (post-backtest): Max drawdown > 30% of capital, negative PnL, copied trades < 10
- Skip timing: Quick backtest then skip
- Column names: Generic columns (days_active, trades) + window_days column
- Drawdown: % of starting capital (max_dd / 1000)

### Metis Review
**Identified Gaps** (addressed):
- Column schema: Use generic columns with window_days to minimize refactoring
- Drawdown unit: Must be consistent - use % of starting capital
- Skip file: Include stage, reasons, observed metrics
- API failures: Log as skip reason "api_error"
- Default behavior: Must remain 90 days when --days not specified

---

## Work Objectives

### Core Objective
Refactor the pipeline to support configurable time ranges and skip traders with bad risk metrics.

### Concrete Deliverables
- `src/auto_analyze.py` - Add --days, --max-dd-pct, --min-trades, --min-copied-trades, --max-open-pnl params
- `src/analyze_traders.py` - Accept --days, --source, produce generic columns + window_days
- `src/filter_candidates.py` - Add Stage 1 skip logic, write to skipped_traders.csv
- `src/copy_backtest.py` - Add skip thresholds, return metrics in machine-readable format
- `src/pipeline.py` - Pass --days through, handle skip logic
- `skipped_traders.csv` - Record of skipped traders with stage, reason, metrics

### Definition of Done
- [ ] `python -m src.auto_analyze --days 30` produces `trader_summary.csv` with window_days=30
- [ ] `skipped_traders.csv` exists after run with appropriate skip records
- [ ] Default behavior (no --days) remains 90 days
- [ ] All tests pass: `python -m src.auto_analyze --help` shows new params

### Must Have
- Configurable --days parameter (default 90)
- Two-stage skip logic with recording
- Generic column names in output
- Backward compatible with existing workflows

### Must NOT Have (Guardrails)
- DO NOT change backtest economics beyond skip metrics
- DO NOT refactor experimental scripts (backtest_aceplus1_*, run_slices.py, etc.)
- DO NOT add new dependencies
- DO NOT break existing pipeline commands

---

## Verification Strategy (MANDATORY)

### Test Decision
- **Infrastructure exists**: NO
- **Automated tests**: NO (manual verification)
- **Framework**: None

### QA Policy
Every task includes agent-executed QA scenarios with evidence capture.

---

## Execution Strategy

### Parallel Execution Waves

```
Wave 0 (Configuration - must run first):
└── Task 0: Create OpenCode project configuration [quick]

Wave 1 (Start Immediately - configuration + core module):
├── Task 1: Create config module with shared constants [quick]
├── Task 2: Update analyze_traders.py for configurable days [deep]
└── Task 3: Update copy_backtest.py with skip thresholds [deep]

Wave 2 (After Wave 1 - filtering + pipeline):
├── Task 4: Update filter_candidates.py with Stage 1 skip logic [deep]
├── Task 5: Update pipeline.py with skip handling [deep]
└── Task 6: Create skipped_traders.csv schema and writer [quick]

Wave 3 (After Wave 2 - integration):
├── Task 7: Update auto_analyze.py with all parameters [deep]
├── Task 8: Update AGENTS.md documentation [quick]
└── Task 9: Integration test and verification [unspecified-high]

Critical Path: Task 0 → Task 1 → Task 2 → Task 4 → Task 5 → Task 7 → Task 9
Parallel Speedup: ~40% faster than sequential
Max Concurrent: 3
```

---

### Dependency Matrix

| Task | Blocked By | Blocks |
|------|------------|--------|
| 0 | — | 1-9 |
| 1 | 0 | 2, 3, 4, 5, 6, 7 |
| 2 | 0, 1 | 4, 5, 7 |
| 3 | 0, 1 | 5, 7 |
| 4 | 0, 1, 2 | 7 |
| 5 | 0, 1, 3 | 7 |
| 6 | 0, 1 | 7 |
| 7 | 0-6 | 8, 9 |
| 8 | 0, 7 | 9 |
| 9 | 0-8 | Final |

### Agent Dispatch Summary

- **Wave 0**: 1 task — T0 → `quick`
- **Wave 1**: 3 tasks — T1 → `quick`, T2 → `deep`, T3 → `deep`
- **Wave 2**: 3 tasks — T4 → `deep`, T5 → `deep`, T6 → `quick`
- **Wave 3**: 3 tasks — T7 → `deep`, T8 → `quick`, T9 → `unspecified-high`

---

## TODOs

- [x] 0. Create OpenCode project configuration (REQUIRED FIRST)
- [x] 1. Create shared config module with thresholds and constants
- [x] 2. Update analyze_traders.py for configurable days
- [x] 3. Update copy_backtest.py with skip thresholds
- [x] 4. Update filter_candidates.py with Stage 1 skip logic
- [x] 5. Update pipeline.py with skip handling
- [x] 6. Create skipped_traders.csv schema and writer
- [x] 7. Update auto_analyze.py with all parameters
- [x] 8. Update AGENTS.md documentation
- [x] 9. Integration test and verification

- [ ] F1. **Plan Compliance Audit** — `oracle`
  Verify all Must Have items implemented, all Must NOT Have avoided.

- [ ] F2. **Code Quality Review** — `unspecified-high`
  Check for consistent error handling, no hardcoded values, proper logging.

- [ ] F3. **Integration QA** — `unspecified-high`
  Run full pipeline with --days 30, verify outputs.

---

## Commit Strategy

- **1**: `refactor(config): add shared config module with thresholds`
- **2+3**: `refactor(core): add configurable days to analyze_traders and copy_backtest`
- **4+5+6**: `refactor(pipeline): add skip logic and skipped_traders output`
- **7**: `refactor(cli): update auto_analyze with all new parameters`
- **8**: `docs: update AGENTS.md with new parameters`
- **9**: `test: verify refactored pipeline`

---

## Success Criteria

### Verification Commands
```bash
# Verify help shows new parameters
python -m src.auto_analyze --help | grep -E "(--days|--max-dd-pct|--min-trades)"

# Verify default behavior (90 days)
python -m src.auto_analyze --skip-fetch --skip-backtest
head -1 src/trader_summary.csv | grep "window_days"

# Verify custom days
python -m src.auto_analyze --days 30 --skip-fetch --skip-backtest
grep "window_days" src/trader_summary.csv
```

### Final Checklist
- [ ] All "Must Have" present
- [ ] All "Must NOT Have" absent
- [ ] Default behavior preserved
- [ ] Skip logic working with recording
