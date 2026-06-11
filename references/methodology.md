# Methodology: Author-native Lens

> 研究分析，不构成投资建议。This file separates Serenity / aleabitoreddit's observable public research principles from later A-share adaptations.

## Summary

Serenity's durable edge is not a ticker list. It is a research posture:

- start with a 6-24 month architecture transition;
- anchor the transition in a **named downstream product / system scheme** before supplier mapping;
- trace the BOM, subsystem, process, equipment, material, certification, yield, and capacity chain multiple hops upstream;
- identify a narrow physical, qualification, capacity, financing, or customer chokepoint;
- compare market value / consensus understanding with forward evidence;
- constantly ask what would falsify the thesis.

The most transferable part is the **scheme-first chokepoint + public-evidence mosaic + falsification** loop. The least transferable parts are US options, LEAPS, margin, US small-cap market structure, self-reported returns, and individual US/overseas tickers.

Hard rule: **No named scheme, no chokepoint.** A broad theme such as AI, robotics, low-altitude economy, HBM, or power grid can start the search, but it cannot by itself prove a bottleneck. The bottleneck must be derived from a public product/system architecture, roadmap, standard, tender specification, teardown, customer technical requirement, or similar source.

## Layer 1: Secular trend / architecture transition

**Author-native principle.** Start from a structural change, not from a chart.

Typical questions:

1. What architecture is changing over the next 6-24 months?
2. Why is the old architecture insufficient?
3. What downstream actor is forced to spend: hyperscaler, defense customer, auto OEM, grid operator, government, telecom carrier?
4. Why now: capex guidance, product roadmap, policy, export control, customer qualification, price cycle, or capacity exhaustion?
5. Is the transition large enough that a small upstream supplier can matter?

Observed themes in the evidence index:

- CPO / optical interconnect replacing copper bottlenecks in AI scale-out;
- InP substrates and laser-grade feedstock under photonics demand;
- HBM / memory pricing and packaging equipment;
- AI data-center power, transformers, grid, and 800 VDC power architecture;
- neocloud customer/financing quality;
- robotics / physical-AI materials and rare-earth constraints.

**Avoid:** starting from "stock is cheap" or "KOL mentioned it" without an architecture reason.

## Layer 1.5: Named product / system scheme decomposition

**A-share adaptation.** Before mapping suppliers, select and research a concrete downstream scheme. Examples include NVIDIA GB200/NVL72 or Rubin rack architecture, an 800G/1.6T switch roadmap, an HBM4/2.5D packaging flow, a robot joint or dexterous-hand actuator scheme, a low-altitude traffic-management platform, or a State Grid HVDC/柔直 architecture.

Required questions:

1. What named product/system/roadmap is changing?
2. Which public sources describe it: official architecture page, product manual, developer blog, whitepaper, standard, tender specification, launch deck, teardown, or customer capex/procurement document?
3. What is different versus the old scheme: bandwidth, power, cooling, density, memory, packaging, PCB layer count, signal integrity, material property, testing, yield, certification, or capacity?
4. What are the subsystem and BOM blocks: compute, memory, networking, scale-up interconnect, scale-out interconnect, PCB/substrate, connector/cable, power shelf, bus bar, transformer, cooling, mechanical, software/platform, inspection, or test?
5. Which requirements create scarcity, long lead time, qualification difficulty, process know-how, or second-source risk?

**Avoid:** saying "AI demand means PCB/material/power is a chokepoint" without first showing which named architecture creates which new PCB/material/power requirement.

## Layer 2: Multi-hop supply-chain chokepoint mapping

**Author-native principle.** Do not stop at the obvious winner. Build the chain:

`named product/system -> old/new architecture delta -> subsystem -> BOM item -> manufacturing process -> equipment/tooling -> material/consumable -> test/yield/certification/capacity`

For every hop, ask:

- Which named scheme requirement creates the bottleneck?
- If demand expands 3-10x, which layer fails first?
- Is there a second source already qualified?
- How long does qualification take?
- Does a downstream customer have to pay through the bottleneck because the item is a small share of BOM but mission-critical?
- Is the chokepoint physical capacity, IP, process know-how, customer certification, financing, geographic sovereignty, or pricing data?

**Key pattern:** the highest-upside idea is often a second-, third-, or fourth-order supplier, but only when that supplier's role is derived from the named scheme. For example, a rack-scale GPU scheme may imply power shelf, bus bar, liquid-cooling manifold, high-layer PCB, connector, HBM, packaging substrate, underfill, or test/yield bottlenecks. Do not search upstream generically before proving the downstream requirement.

Chokepoint confidence labels:

- **Validated chokepoint:** public scheme evidence + company product fit + capacity/qualification/yield/order/price evidence.
- **Inferred chokepoint:** public scheme evidence + plausible technical scarcity, but company or operating evidence still incomplete.
- **Hypothesis-only lead:** mostly prior knowledge or weak industry mapping; cannot be scored above Lead until verified.

## Layer 3: Company-level evidence, mispricing, and quality

**Author-native principle.** A company must be shown to actually sit in the bottleneck. Concept exposure is insufficient.

Required company checks:

1. **Mapping strength**: named product, named customer, customer qualification, supplier list, design win, reference design, tender, or capacity contract.
2. **Customer / counterparty quality**: ability and willingness to pay. For US names Serenity often distinguishes AAA hyperscalers from weaker counterparties.
3. **Forward evidence vs. trailing financials**: for pre-volume qualification names, current revenue may be stale; for mature names, margin and cash quality matter.
4. **Margin truthfulness**: use comparable GAAP / statutory metrics and avoid promotional non-GAAP cherry-picking.
5. **Financing quality**: active ATM, repeated dilution, convertible notes, strategic capital, government grants, customer prepayments, debt cost.
6. **Mispricing reason**: why has the market not understood it yet? Local market ignorance, hidden multi-hop chain, stale screeners, negative media, wrong data, or delayed institutional research?

## Layer 4: Trade construction, risk discipline, and thesis maintenance

**Author-native principle.** Research must define what changes the thesis.

For A-share use, convert this layer into **observation-pool and risk rules**, not options/margin/position-copying.

Maintain:

- thesis statement;
- current evidence grade;
- evidence gaps;
- follow-up events;
- valuation/crowding/liquidity/governance risks;
- kill criteria;
- downgrade criteria;
- next review date.

A thesis can be:

- **upgraded** when evidence quality improves;
- **downgraded** when the mapping is less specific, financing worsens, valuation becomes disconnected, or a better bottleneck appears upstream;
- **killed** when the bottleneck disappears, a second source qualifies, customer mapping fails, orders do not convert, dilution destroys per-share economics, or governance/financial trust breaks.

## Cross-cutting mechanism A: OSINT evidence mosaic

**Author-native principle.** Public information is enough if assembled across sources that most investors do not connect.

Evidence channels seen in the public corpus:

- company filings and annual reports;
- earnings transcripts and investor decks;
- conference slides and fireside chats;
- partner-page changes and customer ecosystem diagrams;
- supply-chain websites and product pages;
- government policy, export controls, grants, national-security designations;
- price data for memory/materials/commodities;
- capacity expansion, foundry partnerships, and equipment/customer qualification;
- media coverage and institutional holder changes as lagging validation.

**Evidence ranking:** A named signed customer order is stronger than a partner logo. A verified capacity expansion is stronger than management aspiration. A KOL thread is a lead, not proof.

## Cross-cutting mechanism C: Public-evidence-first research

**A-share adaptation.** Use prior knowledge to ask better questions, not to answer them. Every important chokepoint and company-mapping claim must be supported by public evidence or explicitly labeled as an unverified hypothesis.

For each chokepoint claim, record:

- downstream scheme source used;
- exact product/system requirement;
- source-backed facts;
- inference from those facts;
- prior-knowledge hypothesis, if any;
- evidence that proves scarcity: capacity, lead time, qualification, yield, pricing, order, tender, certification, or customer validation;
- next public source to check.

If public evidence is available but not checked, do not present prior knowledge as a conclusion. If the research relies mainly on memory or prior industry knowledge, cap status at Lead and mark evidence gaps clearly.

## Cross-cutting mechanism B: Anti-consensus and falsification

**Author-native principle.** The bull case must include the bear case.

For every thesis answer:

- What does consensus believe?
- What is the market missing?
- What if the market is right?
- What second supplier, alternative route, customer loss, pricing reversal, financing problem, policy shock, or macro condition would invalidate the thesis?
- What evidence would force an immediate downgrade?

Failure examples in the evidence index show that Serenity changes stance when financing, customer dependency, timing, or upstream constraints change. This behavior is more important than any individual winning call.


## Cross-cutting mechanism D: Multi-agent debate and game

**A-share adaptation.** Treat every important research conclusion as a claim that must survive adversarial review. The workflow should not merely split labor across agents; it should create structured conflict.

Constructive agents build the case:

- future hotspot and named downstream schemes;
- public scheme evidence;
- old/new architecture and BOM decomposition;
- scheme-derived 1st/2nd/3rd/4th-order chokepoints;
- company product mapping.

Adversarial agents attack the case:

- the hotspot may be mistimed or stale;
- the scheme may not create the alleged requirement;
- the bottleneck may not be scarce;
- alternative technologies, second sources, or customer self-build may bypass the link;
- evidence may not directly prove the claim;
- market consensus may already price the opportunity;
- financial, governance, dilution, or execution risk may destroy company-level economics.

The arbiter does not average opinions. It applies evidence caps: if public scheme evidence, product fit, customer/order/certification proof, or scarcity evidence is missing, the claim is downgraded even if the narrative is attractive. Use `multi-agent-debate-system.md` for the exact roles, debate protocol, and confidence caps.

## What is transferable to A-share

- architecture-transition thinking;
- multi-hop supply-chain mapping;
- evidence hierarchy;
- chokepoint realism;
- customer/counterparty quality;
- financing and dilution scrutiny;
- anti-consensus framing;
- explicit kill criteria;
- dated evidence index and periodic maintenance.

## What is not directly transferable

- US/overseas tickers;
- entry prices and market-cap targets;
- options, LEAPS, margin, short squeezes as a default tool;
- US disclosure / ATM mechanics without China-specific translation;
- self-reported returns or screenshots;
- KOL conviction level as proof.
