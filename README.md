# Serenity A-share Chokepoint Skill

研究分析，不构成投资建议。

A Codex skill and Level 3 harness for A-share 6-24 month forward-looking stock research using a scheme-first, public-evidence-first, multi-agent debate workflow.

## What this contains

- `SKILL.md` - main Codex skill entry and hard boundaries.
- `references/` - methodology, report templates, scoring model, data-source hierarchy, and multi-agent design.
- `references/agent-prompts/` - agent roles from orchestration to compliance audit.
- `schemas/` - handoff and artifact schemas.
- `harness/` - local runtime for DAG-gated multi-agent execution, validation, hooks, report rendering, and tests.
- `examples/` - example dry run notes.

## Key principles

- Start from named downstream product/system schemes, not ticker concepts.
- Use public evidence before prior knowledge.
- Derive 1st/2nd/3rd/4th-order chokepoints from product/BOM architecture.
- Apply product matrix, BOM value capture, customer evidence tiers, substitution hedge, and confidence caps consistently across the whole stock pool.
- Output research priority/watchlist artifacts only; no buy/sell/hold advice, target prices, position sizing, or trade execution.

## How to use in Codex

Paste this prompt into Codex:

```text
/goal 使用 serenity-a-share-chokepoint，请完整跑一次“预测未来6-24个月热点方向，筛选A股二三四阶 chokepoint 研究候选”的流程，要求 scheme-first、public-evidence-first、multi-agent debate、dependency DAG、全股票池一致重筛，输出 Markdown/HTML/CSV 报告并自测到通过。只输出研究优先级，不构成投资建议。如果发现 skill、harness、报告模板或校验规则不足以保证上述流程，请先修改 skill/harness，再重新运行，并说明修改点。
```

## Run tests

```bash
PYTHONPATH=/path/to/serenity-a-share-chokepoint \
python3 -m unittest discover -s /path/to/serenity-a-share-chokepoint/harness/tests -v
```

## Start a new hotspot screen

```bash
SERENITY_RUNS_ROOT=/tmp/serenity-runs \
/path/to/serenity-a-share-chokepoint/harness/scripts/start_hotspot_stock_screen.sh
```
