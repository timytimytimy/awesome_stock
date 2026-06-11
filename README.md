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
