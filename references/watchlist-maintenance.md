# Watchlist Maintenance Rules

> 研究分析，不构成投资建议。The watchlist is an evidence-maintenance system, not a trading instruction list.

## Required fields for every company

```yaml
company:
ticker:
industry_theme:
named_downstream_scheme:
downstream_scheme_sources:
scheme_derived_requirement:
supply_chain_hop:
exact_company_product_fit:
evidence_provenance:
  source_backed_facts:
  inference_from_facts:
  prior_knowledge_used_for:
  unverified_assumptions:
current_status: lead | candidate | priority | downgraded | removed
thesis:
core_evidence:
evidence_grade: strong | medium | weak | mixed
evidence_gaps:
tracking_indicators_3m:
tracking_indicators_6m:
tracking_indicators_12m:
kill_criteria:
main_risks:
debate_summary:
  bull_case:
  bear_attack:
  alternative_route_attack:
  evidence_auditor_verdict:
  arbiter_verdict:
confidence_cap:
valuation_crowding_note:
financing_governance_note:
last_updated:
next_review:
action_log:
```

## Add conditions

Add to observation pool when at least one is true:

- New architecture transition creates a plausible bottleneck and is anchored in a named downstream scheme.
- Primary evidence links an A-share company to a scarce product / certification / capacity.
- Downstream capex or policy creates a new 6-24 month forcing function.
- A new supply-chain hop appears under-researched.

Minimum add requirement: at least one medium evidence item or two weak-but-independent leads. KOL mention alone is not enough.

## Upgrade conditions

Upgrade from lead -> candidate or candidate -> priority only when evidence quality improves and the multi-agent debate layer does not impose a lower confidence cap:

- named customer, contract, tender, certification, or shipment appears;
- capacity expansion obtains approval + equipment + customer pull;
- downstream customer capex is confirmed, a named scheme requirement is source-backed, and the company maps to the constrained subsystem/BOM/process/material item;
- financials show revenue/margin/backlog consistent with the thesis;
- a stronger anti-consensus explanation emerges;
- kill criteria become clearer and still not triggered;
- bear-case, alternative-route, evidence-audit, market/crowding, and financial/governance checks are complete for the intended tier.

Never upgrade solely because the stock price rose, a KOL mentioned it, or prior industry knowledge says the link is important. Upgrade only when new public evidence appears: named product match, customer qualification, technical requirement match, shipment/order/revenue, capacity/yield constraint, or official roadmap/tender confirming the bottleneck.

## Keep conditions

Keep status unchanged when:

- thesis remains intact but evidence has not improved;
- short-term price movement is unrelated to thesis;
- one quarter misses but forward qualification / capacity / customer evidence remains intact;
- valuation is elevated but not yet disconnected from plausible forward value.

## Downgrade conditions

Downgrade when:

- evidence remains weak after one or two cycles;
- the chokepoint is theme-derived but not scheme-derived;
- no named downstream product/system requirement supports the bottleneck;
- company product cannot be mapped to a subsystem/BOM/process/material item;
- evidence only says "AI / robot / low-altitude / HBM related" without specifying which solution it serves;
- announced orders fail to convert;
- customer qualification is delayed or denied;
- the alternative-route agent identifies a credible substitute, design-around, self-build path, or qualified second source that reduces scarcity;
- a more upstream chokepoint is found outside the company;
- valuation/crowding becomes excessive relative to evidence;
- financing, dilution, shareholder reduction, pledge, or governance risk worsens;
- financial quality deteriorates.

## Remove conditions

Remove when:

- kill criteria are triggered;
- the company is proven not to supply the mapped bottleneck;
- demand architecture shifts away from the product;
- public scheme evidence contradicts the assumed bottleneck;
- financing/governance/accounting risk destroys research usefulness;
- liquidity/suspension/legal risk makes evidence tracking impractical;
- better evidence shows another company owns the chokepoint.

Do not remove solely because of short-term decline unless risk/reward or thesis is structurally worse.

## Review cadence

- Priority: weekly light check, monthly full review.
- Candidate: monthly review, event-triggered check.
- Lead: monthly or quarterly review depending on theme speed.
- Downgraded: review only on new primary evidence.
- Removed: archive with reason; do not delete history.

## Action log format

```markdown
| Date | Action | Evidence | Reason | Next check |
|---|---|---|---|---|
| YYYY-MM-DD | Add / Keep / Upgrade / Downgrade / Remove | Source | Why action changed | Event/date |
```
