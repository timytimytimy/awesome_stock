# Scheme-first Chokepoint Method

> 研究分析，不构成投资建议。This file is an A-share adaptation. It operationalizes the rule: **No named scheme, no chokepoint.**

## Purpose

Force every chokepoint to be derived from a named downstream product / system scheme and public evidence before mapping A-share companies. This prevents the workflow from jumping from a broad theme such as AI, robotics, low-altitude economy, HBM, or power grid directly to generic upstream suppliers.

## Core rule

Use prior knowledge to ask better questions, not to answer them. Every chokepoint must be traced back to public evidence or explicitly labeled as an unverified hypothesis.

## Required steps

1. **Named scheme**
   - Identify the concrete product/system/roadmap: e.g. NVIDIA GB200/NVL72, Rubin rack, 800G/1.6T switch, HBM4 packaging, Tesla Optimus hand/actuator, low-altitude traffic-management platform, State Grid HVDC/柔直 architecture.

2. **Public scheme sources**
   - Collect official architecture pages, product manuals, developer blogs, whitepapers, launch decks, reference designs, standards, tender specifications, customer capex/procurement documents, supplier-conference requirements, or credible teardowns with citations.

3. **Old vs new architecture delta**
   - Record what changed: bandwidth, power, cooling, density, memory, packaging, PCB layer count, signal integrity, material property, reliability, testing, yield, certification, capacity, or lead time.

4. **Subsystem / BOM decomposition**
   - Decompose: compute, memory, packaging, substrate, PCB, connector/cable, scale-up interconnect, scale-out networking, power shelf, bus bar, transformer, cooling, mechanical, software/platform, inspection, testing, equipment, materials, consumables.

5. **Requirement-to-bottleneck derivation**
   - For each candidate bottleneck, write the exact requirement that creates scarcity.
   - Example: rack-scale liquid cooling -> cold plate/manifold/CDU/quick connector qualification and leak reliability; not just "thermal management is hot."

6. **Evidence label**
   - Validated chokepoint: scheme evidence + company product fit + capacity/qualification/yield/order/price evidence.
   - Inferred chokepoint: scheme evidence + plausible scarcity, but operating/company evidence incomplete.
   - Hypothesis-only lead: mainly prior knowledge or weak mapping; cap at Lead.

7. **Company mapping**
   - Map A-share companies only after the bottleneck is scheme-derived. Record the exact product, process, material, equipment, customer qualification, capacity, or revenue evidence.

8. **Falsification**
   - Define what would disprove the scheme, the bottleneck, and the company mapping separately.

## Minimal output block

```markdown
### Scheme: [name]

- Public sources:
- Old architecture:
- New architecture:
- New requirement delta:
- Subsystem/BOM map:
- Candidate chokepoints:
  - [validated / inferred / hypothesis-only]:
- A-share mapping after validation:
- Source-backed facts:
- Inference from facts:
- Prior-knowledge hypotheses:
- Evidence gaps / next sources:
- Kill criteria:
```

## Example pattern

```text
NVIDIA GB200/NVL72 rack-scale architecture
-> 72-GPU NVLink domain / liquid-cooled rack / power shelf / bus bar / switch tray / passive copper backplane
-> new requirements in scale-up interconnect, high-layer PCB, connectors/cables, liquid cooling, power delivery, HBM/advanced packaging, test/yield
-> derive chokepoints from those requirements
-> only then map A-share companies
```

Do not write:

```text
AI demand is strong -> PCB/materials/power are chokepoints -> pick stocks
```
