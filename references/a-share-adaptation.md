# A-share Adaptation Rules

> 研究分析，不构成投资建议。This file is an A-share adaptation and should not be presented as Serenity's original wording.

## Migration goal

Build a repeatable 6-24 month A-share research process that borrows the chokepoint lens but respects A-share disclosure, liquidity, governance, policy, and trading constraints.

## Transferable

- Long-term industry transition first, ticker second.
- Multi-hop supply-chain reverse mapping.
- Search for second-, third-, and fourth-order bottlenecks.
- OSINT mosaic from public evidence.
- Customer / contract / qualification quality.
- Financing, dilution, and per-share economics.
- Anti-consensus thinking and kill criteria.
- Multi-agent debate: constructive case, adversarial attack, evidence audit, and arbitration.
- Dated evidence index and periodic review.

## Not directly transferable

- US / overseas tickers and Serenity's stated entries or targets.
- Options, LEAPS, margin, short-squeeze construction, and US-specific ATM mechanics.
- US valuation multiples without China comparability adjustments.
- Self-reported returns or screenshots.
- KOL confidence level, follower count, or viral reach.

## A-share market differences to incorporate

1. **Disclosure form:** exchange announcements, annual/interim/quarterly reports, prospectuses, refinancing documents, convertible-bond documents, investor-relation records, and Hudongyi.
2. **Policy and domestic substitution:** government policy can create demand but can also create overcapacity, price controls, procurement localization, or subsidy dependency.
3. **Concept speculation:** concept labels, broker maps, and social-media heat can outrun fundamentals.
4. **Trading limits:** daily limit-up/limit-down, suspension risk, liquidity gaps, index inclusion/exclusion, pledge liquidation, and northbound/southbound flows.
5. **Governance:** related-party transactions, receivable collectability, revenue recognition, local-government support, private-controller pledge ratio, shareholder reductions, and audit quality.
6. **Financing:** private placements, convertible bonds, rights issues, project financing, government grants, and repeated capacity-expansion announcements.
7. **Customer opacity:** many firms cannot name customers. Require triangulation from product specs, qualification language, tender records, patents, equipment purchases, and downstream capex.

## A-share chokepoint mapping steps

1. **Select a downstream forcing function:** choose a named company/product/system/roadmap or tender specification, not just a broad theme. Examples: NVIDIA GB200/NVL72, Rubin rack, 800G/1.6T switch, HBM4 packaging, robot hand/actuator scheme, low-altitude traffic-management platform, State Grid HVDC/柔直 architecture.
2. **Collect public scheme evidence first:** official architecture pages, product manuals, developer blogs, whitepapers, launch decks, standards, tender specifications, reference designs, teardowns with citations, customer capex/procurement documents, and supplier-conference requirements.
3. **Write old-vs-new architecture delta:** what changed in bandwidth, power, cooling, density, memory, packaging, PCB/substrate, materials, reliability, test, yield, certification, or capacity.
4. **Build subsystem/BOM map:** compute, memory, networking, scale-up/scale-out interconnect, PCB, substrate, connector/cable, power, cooling, mechanical, software/platform, inspection, test, certification, materials and consumables.
5. **Identify scheme-derived chokepoint candidates:** scarcity must follow from product/system requirements, not from generic industry association.
6. **Verify chokepoints with evidence:** capacity, lead time, yield, qualification cycle, pricing, tender, certification, order, shipment, customer validation, or production bottleneck. Label each as validated / inferred / hypothesis-only.
7. **Map A-share companies only after step 6:** direct product fit first, then indirect equipment/material suppliers. Record the exact company product that maps to the subsystem/BOM/process/material bottleneck.
8. **Run debate/game layer:** bear-case attack, alternative-route attack, evidence audit, market/crowding check, and financial/governance check.
9. **Grade evidence:** strong / medium / weak, with source-backed facts separated from inference and prior-knowledge hypotheses.
10. **Score research priority:** use `scoring-model.md` and apply evidence-origin and debate caps from `multi-agent-debate-system.md`.
11. **Set watchlist action:** add, keep, upgrade, downgrade, remove.
12. **Define kill criteria:** what evidence would prove the scheme, chokepoint, or company mapping wrong.

## A-share evidence translation examples

| Serenity-style signal | A-share equivalent | Caution |
|---|---|---|
| Signed hyperscaler contract | Major contract announcement, tender win, customer certification, framework agreement with enforceable terms | Framework agreements may lack minimum purchase obligations. |
| Partner-page / ecosystem clue | Supplier qualification list, customer website, product compatibility list, patent co-application, conference sponsor/material | Partner logos can be marketing. Need conversion evidence. |
| Foundry / capacity de-risking | Environmental approval, equipment purchase, trial production, capacity utilization, customer validation | Capacity without customer demand can become overcapacity. |
| Strategic capital | SOE/industry investor participation, customer prepayment, government grant, private placement to strategic party | Related-party or local-government support may distort economics. |
| ATM / dilution concern | Private placement, convertible bond, shareholder reduction, high pledge ratio, repeated refinancing | Some financing is growth-enabling; evaluate per-share returns. |
| GAAP margin war | Statutory gross margin, segment margin, cash conversion, receivables, inventory impairment, capitalized R&D | Beware adjusted profit, one-off subsidies, and channel stuffing. |

## A-share promotion rules

A company can move from **lead** to **candidate** only when at least two non-KOL evidence types support the mapping.

A company can move from **candidate** to **priority research** only when:

- the theme has a 6-24 month forcing function anchored in a named downstream scheme;
- the chokepoint is derived from public scheme evidence, not only prior knowledge;
- the company has strong or multiple medium evidence links to the bottleneck;
- the evidence gap is explicit;
- bear-case and alternative-route attacks have been answered or preserved with appropriate confidence caps;
- evidence auditor verdict allows the upgrade;
- kill criteria are testable;
- financing/governance risk is reviewed;
- valuation/crowding is not obviously detached from plausible forward value.

A company should be downgraded if:

- the mapping remains concept-only after one or two review cycles;
- the chokepoint is theme-derived but not scheme-derived;
- no named downstream product/system requirement supports the bottleneck;
- a stronger upstream chokepoint is found elsewhere;
- the customer path is denied or delayed;
- refinancing / dilution / major shareholder reduction worsens per-share economics;
- financial quality deteriorates;
- valuation/crowding becomes the main thesis.
