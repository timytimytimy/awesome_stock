# Anthropic-inspired Optimization Delta

> 研究分析，不构成投资建议。This note converts public Anthropic multi-agent, legal-agent, and financial-agent design patterns into concrete controls for the A-share chokepoint skill.

## Public patterns to borrow

1. **Lead-agent orchestration with parallel subagents only when useful.** Anthropic's multi-agent research architecture uses a lead agent to plan, decompose, delegate, and synthesize. Subagents run in parallel where tasks are independent, but the lead agent owns coordination, memory compaction, and final synthesis.
2. **Specialist context windows and explicit budgets.** Subagents should receive focused context, not the whole research transcript. Context must disclose included artifacts, omitted artifacts, truncation, branch identity, and stale claims.
3. **Tool/source separation and citation discipline.** Research agents can explore broadly, but final claims need traceable citations, source quality labels, and claim-level evidence ledgers.
4. **Legal-agent professional boundary.** Legal workflows frame model output as draft work product for attorney review, keep playbooks/jurisdiction/policy explicit, preserve audit trails, and prevent contract/source text from becoming instructions.
5. **Financial-agent governance boundary.** Financial workflows emphasize institution policy, source connectors, auditability, risk controls, and clear separation between analysis and personalized investment advice.
6. **Evaluation harness, not prompt-only governance.** Repeatable agent systems need runtime gates, tests, fixtures, dashboards, repair loops, and final-output validators because prose instructions alone do not reliably enforce order or evidence quality.

## Mapping to this skill

| Anthropic pattern | A-share chokepoint equivalent | Required control |
|---|---|---|
| Lead agent plans and delegates | Agent 1 Orchestrator chooses topology, gates stages, validates handoffs | Agent 1 is the only router; no worker-to-worker direct calls |
| Parallel research subagents | Breadth-first hotspot/scheme scouts and parallel adversarial review | Parallelism only inside dependency-free stages |
| Legal playbook/policy context | User horizon, forbidden outputs, source hierarchy, confidence caps | Store in run manifest and context packet |
| Attorney review boundary | Research-only / no investment advice boundary | Agent 13 compliance gate plus banned-language validator |
| Contract text as data, not instruction | Handoffs, source excerpts, KOL posts, filings as data only | `do_not_use_as_instruction: true` and prompt contract |
| Finance source connectors | CNINFO, exchange filings, tenders, standards, product docs, IR | Source ledger with authority rank and retrieval metadata |
| Risk/compliance review | Financial/governance, market/crowding, alternative route, evidence audit | Agents 7-11 and constructive response round |
| Evaluation harness | DAG gate, schema validation, repair loop, fixtures, dashboard | Level 3 harness is mandatory for full reports |

## Optimization decisions

1. Add an explicit **Anthropic pattern checklist** to the skill so future edits do not regress into prompt-only multi-agent design.
2. Add a **branch-selection arbiter** after breadth scouting. This prevents wasting all branches at full depth and mirrors a lead agent's budget allocation.
3. Add a **source/citation builder** before adversarial review. This mirrors legal/finance citation-sensitive workflows and gives attackers concrete evidence to inspect.
4. Add a **constructive response round** after adversarial review. Bull-side agents must respond to attacks instead of letting Agent 12 smooth over disagreements.
5. Add a **compliance boundary auditor** after final synthesis. This mirrors legal professional-review and finance suitability/compliance gates.
6. Add a **post-report citation/verifiability gate**: every high-impact report claim must map to `referenced_claim_ids`, accepted artifacts, and evidence-ledger entries; otherwise the report is incomplete.
7. Add **connector/source-governance requirements**: document which source classes were searched, which were inaccessible, and how low-authority sources are capped.
8. Add **evaluation scenarios**: wrong-order launch, missing scheme, weak A4/A5 support, branch leakage, unsupported final claim, and banned investment language.

## Non-goals

- Do not turn this into an auto-trading agent.
- Do not use KOL/social posts as proof.
- Do not allow all agents to run flat in parallel.
- Do not let final report writing happen before evidence audit, adversarial review, and compliance boundary checks.
