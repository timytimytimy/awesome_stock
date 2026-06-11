# Candidate Company Scoring Model

> 研究分析，不构成投资建议。Scores are only for research priority and review cadence. They are not buy/sell/hold recommendations.

## Use

Score every candidate 0-100, then classify:

- 80-100: Priority deep research / frequent tracking.
- 65-79: Candidate / needs evidence gap closure.
- 50-64: Lead / monitor only.
- <50: Archive unless new evidence appears.

A high score means "research this first," not "buy."

## Dimensions

| Dimension | Weight | What to check | Red flags |
|---|---:|---|---|
| Downstream scheme specificity | 10 | Named product/system/roadmap, public architecture source, old-vs-new scheme delta | Broad theme only; no named scheme; only prior knowledge |
| Subsystem / BOM mapping strength | 10 | Clear mapping from scheme -> subsystem -> BOM/process/material/equipment/test/certification | Cannot place the company product in the scheme |
| New requirement delta | 8 | Bandwidth, power, cooling, memory, packaging, layer count, Low-alpha, dielectric loss, thermal conductivity, lead time, yield, certification delta | No new technical requirement, just demand growth |
| Chokepoint reality | 12 | Scarcity, qualification barrier, second-source difficulty, capacity/yield constraints, equipment/tooling lead time | Many substitutes, easy capacity, no pricing power |
| Company product fit | 10 | Actual product/spec maps to the scheme-derived bottleneck | Concept label only, product mismatch |
| Customer / order / certification evidence | 11 | Named customer, signed contract, tender, certification, shipment, backlog, production qualification | Framework agreement with no obligation, weak customer credit |
| Market mispricing / cognition gap | 7 | Why consensus may miss a scheme-derived 2nd/3rd/4th-order bottleneck | Everyone already frames it the same way; crowded narrative |
| Valuation and crowding | 7 | Forward revenue/margin plausibility, peer comparison, turnover, limit-up streaks | Valuation only justified by perfect execution; theme mania |
| Financial quality | 7 | Gross margin, cash conversion, receivables, inventory, R&D capitalization, subsidies | Revenue recognition risk, high receivables, poor cash flow |
| Financing / dilution risk | 6 | Private placement, convertibles, debt cost, shareholder reductions, pledge ratio | Repeated refinancing, controlling shareholder pressure |
| Governance risk | 5 | Controller integrity, related parties, audit quality, penalties, pledges | Fraud history, opaque related-party revenue |
| A-share trading / liquidity constraints | 3 | Free float, turnover, limit behavior, suspension risk, index flows | Illiquid, extreme retail crowding, pledge liquidation risk |
| Falsification clarity | 4 | Explicit kill criteria and monitorable milestones for scheme/chokepoint/company mapping | Vague thesis that cannot be disproved |

## Product-platform expansion overlay

After the base 0-100 score is calculated, Agent 12 may add a **0 to +10 research-priority overlay** only for companies where the broader product-platform thesis is separately evidenced. The overlay is for research priority only and must not bypass evidence caps.

| Overlay range | Requirement | Cap / red flag |
|---:|---|---|
| 0-2 | Market label only, or product existence without clear adjacent BOM capture | no product evidence -> max overlay 2 |
| 3-4 | Public product evidence for adjacent/option products, but no customer/order/revenue support | product evidence but no customer/order -> max overlay 4 |
| 5-6 | C2/C3 customer leads, sample/testing/small-batch clues, or credible supply-chain reports | C2/C3 without revenue -> max overlay 6 |
| 7-8 | C0/C1 customer/order/certification evidence for at least one adjacent product line and plausible BOM-share scenario | still require substitution hedge and market-share audit |
| 9-10 | Revenue/order proof across multiple product lines plus defensible per-unit BOM capture and customer pull | must survive Agent 8/9 attacks |

Required overlay fields: market label, stronger platform thesis, core/adjacent/option/substitute-route product matrix, per-unit BOM/value-capture scenario, customer evidence tier, market-share claim audit, substitution hedge, falsification trigger.

## Scoring guidance

- Do not give more than 55 if the chokepoint is mostly prior-knowledge inference.
- Do not give more than 60 if the downstream product/system scheme is not public-source backed.
- Do not give more than 65 if the company product cannot be mapped to a scheme subsystem/BOM/process/material item using filings, product documents, customer evidence, patents, certifications, or tenders.
- Do not give more than 70 if customer/order/certification evidence is absent.
- Do not give more than 60 if evidence is mostly weak leads.
- Do not give more than 70 if customer/order evidence is absent.
- Do not give more than 75 if financing/governance risks are unresolved.
- Do not give more than 80 unless kill criteria are explicit and evidence is at least medium-to-strong.
- Penalize concept hype: if KOL/social-media attention is the main reason, cap at 50.
- Upgrade above 75 only when both the downstream scheme and the company product mapping are source-backed.
- Penalize untestable thesis: if no 3/6/12 month markers exist, cap at 65.
- Do not add platform-expansion overlay when the product matrix is missing.
- Cap total score at 70 if a priority/upgraded company lacks market-label reframing and customer evidence tiers.
- Cap total score at 65 if BOM/value capture is only a broad scenario and no quantity-per-unit or ASP/BOM-share uncertainty is disclosed.
- Cap total score at 60 if the broader platform thesis relies on C3/C4 customer leads or unaudited market-share claims.
- For multi-stock screens, cap the whole ranking at "Incomplete Research Note" and cap individual unresolved rows at 65 if only selected companies received product-matrix/BOM/customer-tier analysis while the rest remain theme-label mappings.
- Do not publish an upgrade/downgrade table unless every active candidate has a recorded binding cap or an explicit `not evaluated / deferred` reason.


## Multi-agent debate caps

Apply these caps after the normal score is calculated:

- No bear-case review: cap at 70.
- No alternative-route review: cap at 70.
- No evidence-auditor verdict: cap at 65.
- No market/crowding check: cap at 75.
- No financial/governance check: cap at 75.
- Bear-case agent identifies an unresolved thesis-kill risk: cap at 60 until resolved.
- Alternative-route agent finds easy substitution or multiple qualified second sources: cap at 65 unless the thesis is reframed as non-chokepoint exposure.
- Evidence auditor grades the key claim as weak: cap at 60.
- Evidence auditor grades company product fit as indirect: cap at 65.
- Market/crowding agent finds extreme narrative crowding with no remaining cognition gap: cap at 70.
- Financial/governance agent finds severe cash-flow, dilution, pledge, audit, or related-party risk: cap at 65, or archive if trust is broken.

Agent 12 must record which cap was binding. If several caps apply, use the lowest cap.

## Output format

```markdown
### Company: [name / ticker]

- Named downstream scheme / source:
- Scheme-derived requirement:
- Theme / chokepoint:
- Evidence provenance: source-backed facts / inference / prior-knowledge hypothesis:
- Score: [0-100]
- Research tier: Priority / Candidate / Lead / Archive
- Evidence grade: Strong / Medium / Weak / Mixed
- Key support:
  1. ...
  2. ...
- Evidence gaps:
  1. ...
- Main risks:
- Kill criteria:
- Next verification:
- Watchlist action:
```
