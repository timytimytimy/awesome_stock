---
name: serenity-a-share-chokepoint
description: Use when researching A-share 6-24 month medium/long-term stock candidates through Serenity / aleabitoreddit-style secular trend, supply-chain chokepoint, OSINT evidence mosaic, falsification, scoring, watchlist maintenance, and periodic screening. This is for research workflow only, not trade execution or investment advice.
---

# Serenity A-share Chokepoint Research Workflow

> Mandatory disclaimer for every output: **研究分析，不构成投资建议。This workflow does not generate buy/sell orders, position sizes, automatic trades, or personal financial advice.**

## Purpose

Use this skill to convert the public research style of X author `aleabitoreddit` / Serenity into a reusable A-share research process for 6-24 month forward-looking candidate discovery.

The skill is **not** for copying Serenity's US / overseas tickers. It is for learning a research lens:

1. secular trend / architecture transition;
2. multi-hop supply-chain chokepoint mapping;
3. company-level evidence, mispricing, and quality;
4. thesis maintenance, risk discipline, and falsification.

Four mechanisms run through every step:

- **Scheme-first chokepoint derivation:** start from a named downstream product / system architecture and derive bottlenecks from its concrete BOM, subsystem, performance, manufacturing, testing, certification, yield, capacity, power, cooling, networking, packaging, material, or software requirements.
- **Public-evidence-first OSINT mosaic:** use public documents before using prior knowledge. Prior knowledge may generate search queries and hypotheses, but it must not be final evidence for a chokepoint or company upgrade.
- **Multi-agent debate / game:** constructive agents propose future schemes, chokepoints, and company mappings; adversarial agents attack demand, timing, evidence, substitutes, crowding, and governance; the arbiter applies confidence caps and preserves unresolved disputes.
- **Anti-consensus and falsification:** what the market may be missing, what you may be missing, and what would kill the thesis.
- **BOM value capture and thesis reframing:** after locating a BOM item, ask whether the company can capture a meaningful per-unit value share through quantity-per-unit, ASP/BOM-share, adjacent product coverage, customer pull, and product-matrix expansion. Reframe narrow market labels only when public evidence supports the broader product platform thesis.

## Hard boundaries

- Do **not** treat KOL mentions as evidence. A KOL post is only a lead.
- Do **not** copy US tickers, entry prices, margin, LEAPS, options, screenshots, or market-cap targets into A-share actions.
- Do **not** present A-share adaptations as Serenity's original words.
- Do **not** upgrade a company because a KOL mentioned it or because the price rose.
- Do **not** remove a company only because the price fell, unless the thesis is falsified or risk/reward is structurally worse.
- Keep every conclusion as research priority / observation-pool action only.
- **No scheme, no chokepoint:** do not label a supply-chain link as a chokepoint unless it is derived from a named downstream product / system architecture, product roadmap, standard, tender specification, customer technical requirement, teardown, or other public scheme evidence.
- **Public evidence first:** use prior industry knowledge only to ask better questions, not to answer them. Every important chokepoint and company-mapping claim must be traced to public evidence or explicitly labeled as an unverified hypothesis.
- **No source, no confidence:** if the downstream scheme, BOM/subsystem mapping, or company product fit is mainly prior-knowledge inference, cap the status at Lead or Candidate and record the next source to check.
- **No opponent, no upgrade:** do not upgrade a chokepoint/company claim until it has been attacked by bear-case, alternative-route, evidence-audit, market/crowding, and financial/governance checks appropriate to the run mode.
- **Dependency-gated execution:** do not dispatch all agents at once. Follow the staged DAG in `references/multi-agent-debate-system.md`; only same-stage agents without direct input dependency may run in parallel.
- **Closed-schema handoff only:** agents do not call each other directly. Agent 1 validates, logs, and routes `handoff_packet` artifacts using `schemas/handoff-packet.yaml`; rejected handoffs do not advance the stage.
- **Reader / Analyzer / Writer separation:** source-heavy agents produce structured evidence; analyzer agents attack or transform accepted artifacts; Agent 12 is the only final-report writer.
- **Evidence caps override narrative strength:** the arbiter must downgrade claims when public evidence, product fit, customer/order/certification proof, or chokepoint scarcity is incomplete.
- **Anthropic-style governance is mandatory for full reports:** lead-agent orchestration, least-context routing, source/instruction separation, citation ledger, professional/compliance boundary, and evaluation harness checks must be applied; prompt-only multi-agent debate is not sufficient.
- **Post-report traceability gate:** every high-impact final-report claim must reference accepted claim IDs, accepted artifact IDs, and evidence-ledger entries; otherwise label the report incomplete and request repair.
- **Breadth before depth for hotspot screens:** when the user asks to predict future 6-24 month hotspots, Agent 2 must build a broad industry universe before any branch is selected. A full hotspot screen cannot collapse directly into one industry without a preserved universe table, selected/deferred/rejected reasons, and next evidence questions.
- **First-class branch preservation:** any theme with at least two of these signals must receive a `branch_card` or explicit `deferred_branch` record: strong policy catalyst, clear 6-24 month milestone, named downstream scheme candidate, architecture/process change, scheme-derived chokepoint decomposability, or A-share evidence path. Weak commercialization proof is a confidence cap, not a reason to make the branch disappear.
- **Low-altitude economy guardrail:** low-altitude economy must not be dismissed as a generic concept. For broad hotspot screens, it must be considered as a policy-strong branch and split into named scheme questions such as low-altitude traffic-management/digital airspace infrastructure, eVTOL/urban air mobility, and industrial/logistics UAV operations. If not deep-dived, record it as deferred with explicit evidence gaps and next-source tasks.
- **No BOM capture, no platform upgrade:** do not upgrade a company from single-product supplier to platform-type chokepoint unless the report shows per-unit BOM/value capture, product-line maturity, evidence-backed adjacency, customer evidence tier, and substitution-hedge analysis. Unsupported expansion remains an option hypothesis.
- **Customer evidence tiering:** named customers, market-share claims, sample orders, potential customers, and KOL/customer rumors must be separated. C0/C1 evidence may support higher confidence; C2/C3 are leads; C4 rumors cannot support conclusions.
- **Market-label reframing required for priority names:** for every priority or upgraded company, explicitly state the market label, the stronger chokepoint/platform thesis, what the market may miss, the evidence that supports the reframing, and what would falsify it.
- **Screen-wide consistency / no cherry-pick patch:** when the method changes, when a company is upgraded/downgraded, or when the user asks to rescreen stocks, apply the same product-matrix, BOM value-capture, customer-tier, substitution-hedge, and confidence-cap framework to **every company in the active observation pool**. Do not only deepen one highlighted company and leave the rest under the old logic. If time or evidence is insufficient, output an all-company coverage matrix showing which fields are complete, partial, or missing, and cap unresolved companies instead of silently omitting them.

## Quick workflow

1. **Load the right references**
   - Author lens: `references/methodology.md`
   - Source trail: `references/evidence-index.md`
   - Failure modes: `references/failure-and-reversal-cases.md`
   - A-share migration: `references/a-share-adaptation.md`
   - Evidence hierarchy: `references/data-sources.md`
   - Scheme-first method: `references/scheme-first-chokepoint.md`
   - Multi-agent debate system: `references/multi-agent-debate-system.md`
   - Context governance: `references/context-governance.md`
   - Anthropic pattern delta: `references/anthropic-pattern-delta.md`
   - Agent role prompts: `references/agent-prompts/`
   - Output schemas: `schemas/`
   - Level 3 harness runtime: `harness/README.md`, `harness/cli.py`, `harness/configs/`, `harness/tests/`
   - Scoring: `references/scoring-model.md`
   - Watchlist rules: `references/watchlist-maintenance.md`
   - Periodic execution: `references/periodic-workflow.md`
   - Output template: `references/report-template.md`

2. **Choose a multi-agent debate mode and enforce dependency gates**
   - Full debate mode: use for new themes, monthly screens, or deep research.
   - Fast scan mode: use only for quick triage; cannot produce high-conviction conclusions.
   - Single-company deep dive mode: map the company backward to a named scheme before judging it.
   - Load `references/multi-agent-debate-system.md` and the specific agent prompts needed from `references/agent-prompts/`.
   - Do **not** launch all agents at once. Agent 1 must run gate checks before each stage.
   - Agent 1 must choose topology first: dependency DAG / breadth-first scout / depth-first deep dive / straightforward update. Full stock reports default to dependency DAG.
   - Required order: Agent 1 scope -> Agent 2/3 hotspot+scheme -> Agent 3.5 branch selection -> Agent 6 chokepoint -> Agent 4 company pool -> Agent 5 company product -> Agent 5.5 citation ledger -> Agents 7/8/9/10/11 adversarial review -> Agent 11.5 constructive response -> Agent 12 report -> Agent 13 compliance audit.
   - For broad hotspot screens, Agent 1 must add a breadth contract to the run: minimum hotspot universe, minimum selected/deferred branch counts, branch-card preservation rules, and mandatory final-report coverage of non-selected branches.
   - At every edge, require a validated handoff packet and audit-log entry before starting the downstream agent.
   - If a required upstream artifact is missing, delay the dependent agent, narrow the task, or explicitly cap confidence.
   - For repeatable or high-stakes runs, use the Level 3 harness instead of ad hoc chat execution: initialize a run, generate prompts, submit structured outputs, validate handoffs, compile the claim trace/evidence index, run compliance checks, and render the dashboard.

3. **Start from a named downstream scheme, not from a broad theme or ticker**
   - Identify the concrete product / system / roadmap that forces the transition, such as NVIDIA GB200/NVL72 or Rubin rack, an 800G/1.6T switching architecture, an HBM4/advanced-packaging flow, a robot joint/hand actuator scheme, a low-altitude traffic-management platform, a State Grid HVDC/柔直 architecture, or a specific tender technical specification.
   - Do not jump from "AI / robot / low-altitude / HBM" directly to suppliers.

3a. **Build and preserve the hotspot industry universe before selecting deep dives**
   - For "未来6-24个月热点方向" or monthly screen tasks, Agent 2 should normally cover at least 6 industries/themes before Agent 3.5 selection, unless the user narrowed the scope.
   - The default universe should consider, when relevant: AI data-center/rack infrastructure, low-altitude economy, humanoid/embodied intelligence, advanced packaging/HBM/semiconductor equipment/materials, commercial aerospace/satellite internet, grid/flexible HVDC/storage, edge AI/AI applications, data elements, and biomanufacturing/innovative drugs.
   - Agent 3.5 must separate: selected deep-dive branches, deferred branches, rejected branches, and source questions. Do not hide deferred branches from Agent 12.
   - Final reports must include the full universe table even if only 1-3 branches receive deep-dive budgets.

4. **Collect public scheme evidence first**
   - Prefer official architecture pages, product manuals, developer blogs, whitepapers, launch decks, standards, tender specifications, reference designs, teardown reports with primary-source citations, customer capex/procurement documents, and supplier-conference technical requirements.
   - Existing industry knowledge may only generate hypotheses and search queries. Mark unsupported claims as "hypothesis only".

5. **Decompose the product / system scheme**
5a. **Estimate per-unit BOM value capture before company upgrades**
   - For hardware schemes, build a per-unit BOM/value map: component quantity per downstream unit, ASP/value range or BOM-share, performance constraint, current supplier structure, and uncertainty.
   - Distinguish a single BOM-item supplier from a platform candidate that covers adjacent BOM nodes.
   - Treat BOM share and platform expansion as scenario hypotheses unless supported by filings, product documents, customer evidence, tenders, or credible source-backed estimates.

   - Named scheme -> old vs new architecture delta -> subsystem -> BOM item -> manufacturing process -> equipment/tooling -> material/consumable -> test/yield/certification/capacity.
   - Record the new requirement delta: bandwidth, power density, thermal load, memory bandwidth, layer count, signal integrity, Low-alpha, dielectric loss, thermal conductivity, lead time, qualification cycle, yield, or reliability.

6. **Derive chokepoints from the scheme before mapping companies**
   - Mark 1st-, 2nd-, 3rd-, and 4th-order chokepoints only when they follow from the named scheme requirement.
   - Classify each as validated chokepoint / inferred chokepoint / hypothesis-only lead.

6a. **Low-altitude economy scheme-first decomposition**
   - If low-altitude economy is in scope, do not evaluate it as one undifferentiated theme. Split it at least into: (1) low-altitude traffic-management / digital airspace infrastructure, (2) eVTOL / urban air mobility, and (3) industrial or logistics UAV operations.
   - Candidate chokepoint questions include CNS/communication-navigation-surveillance, ADS-B/radar/remote sensing, BeiDou high-precision positioning, airspace algorithms and government platform qualification, data access and standards compatibility, airworthiness certification, flight control, high-power-density motor/electric drive, battery/BMS, lightweight materials, reliability testing, payloads, data links, and operating-network proof.
   - Treat policy strength as a catalyst and company/order/certification/platform evidence as the cap. Policy heat alone cannot upgrade a company, but weak company proof alone cannot erase the branch from the universe.

7. **Map A-share companies only after chokepoint derivation**
7a. **Map product matrix, not only current label**
   - For each company, separate core products, adjacent products, option products, substitute-route products, and their maturity: concept / R&D / sample / qualification / small batch / mass production / revenue.
   - Record customer evidence tiers: C0 announced order/revenue, C1 official case/certification, C2 credible media or supply-chain small-batch lead, C3 potential customer/KOL lead, C4 rumor.
   - Audit market-share claims for statistical scope, date, numerator/denominator, source authority, and conflicting third-party estimates.
   - For a multi-stock screen, complete this matrix for every company in the active observation pool, not only for the most interesting or recently discussed name.

   - Identify public A-share companies whose actual products map to the subsystem/BOM/process/material/qualification bottleneck.
   - Separate real product, revenue, certification, order, capacity, yield, and customer evidence from concept mapping.

8. **Build citation ledger before adversarial debate**
   - Insert Agent 5.5 before attackers. It must map core scheme/chokepoint/company claims to public sources, source authority rank, retrieval date, and quote/table-field summary.
   - If a claim lacks a ledger entry, attackers may use it as a target, but Agent 12 cannot use it as a high-confidence conclusion.

9. **Run adversarial debate before scoring**
   - Bear-case agent attacks demand, timing, scheme, chokepoint, company mapping, and 6-24 month realization.
   - Alternative-route agent attacks substitutability, second sources, customer self-build, and design-around risk.
   - Evidence-audit agent grades sources and imposes confidence caps.
   - Market/crowding agent checks whether the opportunity is already priced.
   - Financial/governance agent checks whether company-level economics can be captured.

10. **Require constructive response before scoring**
   - After Agents 7-11 attack the thesis, Agent 11.5 must produce a debate issue table: accepted downgrades, rebutted attacks, unresolved disputes, and next evidence needed.
   - Agent 12 must not silently average away unresolved disputes.

11. **Score only research priority under evidence caps**
   - Use `references/scoring-model.md` to rank research urgency, not to create buy/sell signals.
   - Evidence caps override narrative strength.
   - Before releasing a revised ranking, run a screen-wide consistency pass: every scored company must have the same required fields, and every upgrade/downgrade must reference the same framework. If a single-name deep dive changes the methodology, rescore the entire active pool or mark the output as a single-company note rather than a screen.

12. **Maintain watchlist with kill criteria**
   - Every candidate must have thesis, evidence, evidence gaps, debate disputes, tracking indicators, kill criteria, last update, and next review date.

13. **Output a fixed debate report and run compliance audit**
12a. **Require thesis reframing for high-priority names**
   - Each priority candidate must include: market label, stronger chokepoint thesis, product matrix evidence, BOM value capture scenario, customer evidence tier table, substitution hedge, evidence gaps, and falsification triggers.
   - Each non-priority scored candidate must still include a compact version of the same chain. The difference is depth, not framework. A report cannot compare companies if some were judged by product/BOM/customer-tier logic and others by old theme labels.

   - Use `references/report-template.md` for monthly, weekly, or event-triggered runs.
   - Include the debate table required by `references/multi-agent-debate-system.md`.
   - Route the final report through Agent 13. Do not release a report that fails disclaimer, banned-language, KOL-as-evidence, referenced-claim, or accepted-artifact checks.

## Required output sections

Every report must include:

1. market / industry background change;
2. named downstream product / system schemes and public sources;
3. old-vs-new architecture deltas and subsystem/BOM decomposition;
4. scheme-derived chokepoint map with validated / inferred / hypothesis labels;
5. mapped A-share companies only after scheme-derived chokepoints;
6. evidence provenance: source-backed facts, inference from facts, prior-knowledge hypotheses, and evidence gaps;
7. evidence grade, core evidence, and evidence gaps for each company;
8. evidence ledger coverage: claim IDs, accepted artifact IDs, source authority rank, retrieval date, unsupported claims;
8a. single-stock chokepoint chain: downstream scheme -> per-unit BOM/value map -> bottleneck mechanism -> product matrix -> customer evidence tier -> substitution hedge -> confidence cap;
8b. screen-wide rescreening table for every active candidate: old label -> reframed thesis -> product-matrix coverage -> BOM/value-capture evidence -> customer tier -> substitution hedge -> binding confidence cap -> upgrade/downgrade/keep rationale;
9. multi-agent debate summary: bull case, bear attack, alternative route, evidence-auditor verdict, constructive response, arbiter verdict;
10. valuation / crowding / liquidity / governance risks;
11. observation-pool actions: add, keep, upgrade, downgrade, remove;
12. 3 / 6 / 12 month indicators;
13. strongest bear case and kill criteria;
14. next review plan;
15. compliance audit result and disclaimer: research only, not investment advice.
16. for broad hotspot screens: full industry universe, selected/deferred/rejected branch table, and next evidence plan for deferred branches such as low-altitude economy.
