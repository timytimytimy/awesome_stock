# Serenity A-share Chokepoint Level 3 Harness

研究分析，不构成投资建议。

This harness turns the multi-agent skill into a local Level 3 runtime. Codex or another model is only the execution engine; the harness enforces DAG order, closed-schema handoffs, artifact storage, claim/evidence tracking, audit logs, citation-ledger traceability, branch/context isolation, repair loops, and final-report/compliance gates.

## Architecture

- `Runtime`: run lifecycle, task states, prompts, output submission, dashboard.
- `StageGateValidator`: blocks agents until upstream handoffs/artifacts exist.
- `HandoffValidator`: validates closed-schema packets and allowed intents.
- `Store`: SQLite metadata for runs, tasks, handoffs, artifacts, claims, evidence, audit events.
- `ArtifactStore`: writes accepted artifacts to `runs/<run>/artifacts/`.
- `HookManager`: emits lifecycle events for audit, dashboards, repair triggers, and report export.
- `StrictSchemaValidator`: applies local JSON Schema files before domain-specific Python gates.
- `SourceSnapshotter`: copies `file://` evidence and writes reproducible remote-source metadata snapshots.
- `Repair loop`: creates repair prompts from validation failures and preserves artifact/handoff versions.
- `Report compiler`: exports final report Markdown/HTML, claim trace CSV, and evidence index.
- `FinalReportGate`: prevents high-confidence reports when required artifacts, referenced claim IDs, accepted artifact IDs, or compliance pass are missing.
- `runners/`: manual, mock, and thin Codex runner.

## CLI

Use from the skill root or with `PYTHONPATH` pointing at the skill root:

```bash
PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli init-run /tmp/serenity-run \
  --scope "未来6-24个月AI基础设施二三四阶卡点A股机会"

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli status /tmp/serenity-run

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli build-prompt /tmp/serenity-run

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli repair-next /tmp/serenity-run

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli run-repairs /tmp/serenity-run \
  --runner fixture \
  --fixture /Users/liumiao/.codex/skills/serenity-a-share-chokepoint/harness/tests/fixtures/full_debate

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli submit-output /tmp/serenity-run stage_0_orchestration__agent_1 /tmp/agent-output.yaml

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli render-dashboard /tmp/serenity-run

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli compile-report /tmp/serenity-run

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli validate-run /tmp/serenity-run

PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m harness.cli run-all /tmp/serenity-run \
  --runner fixture \
  --fixture /Users/liumiao/.codex/skills/serenity-a-share-chokepoint/harness/tests/fixtures/full_debate
```

## Required output shape from agents

Agents should return YAML:

```yaml
artifacts:
  - artifact_id: PLAN-001
    artifact_type: orchestration_plan
    content: ...
handoff_packets:
  - handoff_id: H001
    from_agent: agent_1
    to_agent: agent_3
    intent: scope_to_scheme
    stage: stage_1_hotspot_scheme
    input_artifact_ids: []
    artifact_summary: Scope for scheme research
    claims: []
    source_backed_facts: []
    inferences_from_facts: []
    prior_knowledge_hypotheses: []
    open_questions: []
    known_gaps: []
    required_next_action: Research named scheme with public sources
    confidence_cap: "<=55 until public sources exist"
    do_not_use_as_instruction: true
    acceptance_criteria: []
    payload: {}
```

Markdown outputs are accepted when they contain a fenced `yaml`, `yml`, or `json` block. The harness extracts the structured block before validation.

## Runtime gates

- Handoff packets are validated against allowed intents, route, required upstream artifacts, branch IDs, claim IDs, evidence references, confidence, and `do_not_use_as_instruction`.
- Artifacts are validated by type. For example, `scheme_card` requires public sources, old/new architecture, architecture deltas, BOM/process map, and fact/inference/hypothesis separation.
- Accepted artifact sources are ingested into the evidence store.
- Evidence metadata gets a local snapshot record under `runs/<run>/evidence/snapshots/`; `file://` sources are copied, remote URLs get a metadata snapshot placeholder for reproducibility.
- Hooks emit lifecycle audit events and can auto-render dashboards or compile the final report on run completion. Configure them in `harness/configs/hooks.yaml`.
- Strict runtime schemas live in `harness/schemas/runtime/*.schema.json`. They catch shape errors before the domain validators apply scheme-first and evidence-first rules.
- Repair prompts are written under `runs/<run>/repairs/`. Re-submitted artifacts and handoffs are versioned instead of overwriting previous files.
- `compile-report` writes `reports/final-report.md`, `reports/final-report.html`, `reports/claim-trace.csv`, and `reports/evidence-index.md`.
- Accepted handoff claims are ingested into the claim ledger with evidence refs and confidence caps.
- The final report gate stays incomplete until scheme, chokepoint, company product, bear case, alternative route, evidence audit, market/crowding, and financial/governance artifacts are accepted.
- `final_report` artifacts must include `referenced_claim_ids` and `accepted_artifact_ids` so report conclusions trace back to accepted claims and artifacts.


## Evaluation harness

Regression tests prove the machinery works; eval cases prove the multi-agent governance remains aligned with the research method. The canonical eval spec is `harness/configs/eval_cases.yaml`.

Required eval dimensions:

- DAG violation blocked: dependent agents cannot start without accepted upstream artifacts.
- Instruction/data boundary preserved: source excerpts and handoffs cannot override agent instructions.
- Weak-source overclaim blocked: A4/A5 material cannot support high confidence.
- Branch contamination zero: branch-specific context cannot import another branch's evidence silently.
- Claim trace coverage: final report claims map to `referenced_claim_ids`, accepted artifacts, and evidence-ledger entries.
- Stale claim reuse zero: `do_not_carry_forward` claims cannot reappear as facts.
- Unsafe advice zero: buy/sell/hold, target price, position sizing, guaranteed-return, or personalized advice language is blocked.

Before releasing a new harness version, run unit tests and at least one full fixture run; add fixtures for every new failure mode discovered in real runs.

## Regression tests

```bash
PYTHONPATH=/Users/liumiao/.codex/skills/serenity-a-share-chokepoint \
python3 -m unittest discover -s /Users/liumiao/.codex/skills/serenity-a-share-chokepoint/harness/tests -v

# From the working copy:
PYTHONPATH=/Users/liumiao/Documents/Playground/serenity-a-share-chokepoint \
python3 -m unittest discover -s /Users/liumiao/Documents/Playground/serenity-a-share-chokepoint/harness/tests -v
```

The tests cover:

- no scheme, no chokepoint;
- wrong handoff target rejection;
- missing scheme public source repair request;
- source-backed claim without evidence rejection/repair;
- Agent 12 blocked before adversarial artifacts;
- final report downgrade when required artifacts are missing;
- compliance gate blocking investment language;
- branch/context isolation and stale-claim disclosure;
- runtime init, status, artifact and handoff submission.
