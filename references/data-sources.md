# A-share Data Sources and Evidence Priority

> 研究分析，不构成投资建议。Use this hierarchy to prevent KOL or concept hype from becoming evidence.

## Priority 0: downstream scheme primary evidence

Use these before supplier mapping whenever the question is about future chokepoints:

- Official product architecture pages, launch decks, product manuals, developer blogs, technical whitepapers, reference designs, BOM descriptions, and compatibility matrices from downstream scheme owners.
- Standards and protocol documents: IEEE/OIF/PCI-SIG/JEDEC/UCIe/CXL/3GPP/北斗/低空/电网/robotics standards where relevant.
- Tender technical specifications, procurement requirements, customer capex plans, supplier-conference materials, and qualification requirements.
- Credible teardown or reverse-engineering reports that cite primary evidence and identify subsystem/BOM changes.
- Official policy or roadmap documents that specify system architecture, not just high-level theme support.

## Priority 1: primary and statutory evidence

- Shanghai / Shenzhen / Beijing Stock Exchange announcements.
- CNINFO / 巨潮资讯: annual report, interim report, quarterly report, prospectus, refinancing, convertible bond, acquisition/restructuring documents.
- Hong Kong filings for A/H peers when relevant.
- Company official website, product manuals, investor presentations, annual ESG/sustainability reports.
- Signed major contract announcements, customer certification, supplier qualification, tender win announcements.
- Earnings call / results briefing / investor relations event records.
- Official government policy, ministry documents, local project approvals, environmental impact assessment, energy-consumption permits, land-use approvals.
- Court / IP / patent databases where relevant.

## Priority 2: high-signal operating evidence

- 招投标 records, procurement platforms, State Grid / telecom / government / SOE tender data.
- Environmental impact reports for expansion projects.
- Equipment purchase, trial production, capacity ramp, utilization and yield data.
- Product pricing: DRAM/NAND, silicon wafers, rare metals, chemicals, modules, industry association price series.
- Customer capex plans and supplier conference materials.
- Industry conferences, standard-setting bodies, trade shows, and technical presentations.
- Patent filings, co-patents, product certifications, recruitment for specific production lines.
- Import/export and customs data when legally accessible.

## Priority 3: useful but needs confirmation

- Institutional research with primary-source citations.
- Investor relation Q&A when answers are specific and non-promotional.
- Media interviews with named executives and factual details.
- Industry expert interviews when cross-checked.
- Supply-chain databases and company registry changes.

## Mandatory search order

1. **Downstream scheme primary sources:** official architecture, manuals, whitepapers, developer blogs, standards, tender specifications, reference designs, teardown with citations, customer capex/procurement.
2. **Company product sources:** annual/interim/quarterly reports, prospectus, investor records, official product brochures, patents, certifications, capacity expansion documents, EIA/project approvals.
3. **Industry validation sources:** reputable industry reports, standards bodies, conference materials, technical media with primary-source citations.
4. **Market / financial evidence:** revenue segment, margin, backlog, capex, customer concentration, receivables, inventory, price series.
5. **Weak leads only:** KOL, broker concept maps, vague Hudongyi, social media, price movement.

## Priority 4: weak leads only

- Hudongyi vague answers.
- Broker concept charts without sources.
- Media PR and sponsored articles.
- KOL posts, X threads, Weibo/Xueqiu/StockTwits/forum sentiment.
- Pure technical chart patterns.
- "同概念" / "影子股" labels without product/customer evidence.

## Evidence grading

### Strong evidence

- Named customer / named supplier relationship in statutory filing.
- Contract with amount, duration, product, and counterparty.
- Tender win with clear product and delivery window.
- Certified supplier qualification or product certification.
- Revenue segment already linked to the target product.
- Capacity expansion with approval, equipment, trial production, and customer demand.
- Product price series showing industry shortage or price power.

### Medium evidence

- Investor presentation with specific product, customer type, timeline, and capacity.
- Results briefing that gives concrete qualification / sample / ramp status.
- Patent, hiring, or environmental approval matching the suspected product line.
- Conference slide showing ecosystem role.
- Downstream customer capex plan that plausibly pulls the product.

### Weak evidence

- Unnamed customer hints.
- Vague "已送样 / 已认证 / 已合作" without scale or timeline.
- KOL mention.
- Broker theme inclusion.
- Price movement.

## Evidence log fields

For each evidence item record:

- date;
- source URL / document path;
- evidence type;
- company;
- theme / supply-chain hop;
- exact claim;
- source-backed facts;
- inference from facts;
- prior-knowledge hypothesis, if any;
- downstream scheme source, if applicable;
- company product source, if applicable;
- strength: strong / medium / weak;
- whether it supports, weakens, or falsifies the thesis;
- next verification step;
- analyst note.


## Connector and source governance

Treat source access like a finance/legal connector policy, not just a search habit. Agent 1 must record what source classes are planned; Agent 5.5 must record what was actually checked and what was inaccessible.

### Source allowlist by authority

- A0: laws, regulations, standards, exchange filings, CNINFO/official disclosure, annual/interim/quarterly reports.
- A1: company official website, IR material, prospectus, inquiry replies, signed contracts, named tenders, product manuals.
- A2: customer procurement documents, certification documents, patents, papers, technical whitepapers, environmental/project approvals.
- A3: industry associations, reputable media/databases with citations.
- A4: broker research, conference notes, concept maps.
- A5: KOL/social/forum/price-action leads.

A4/A5 are quarantined as lead-only sources. They can generate queries, but cannot support high confidence or a final-report upgrade without A0-A3 corroboration.

### Required connector metadata

Every evidence-ledger row should include: source authority rank, source class, URL/path, retrieval date, quote/table-field summary, whether remote content was fetched or metadata-only, and any access failure.

### Access and safety policy

- Do not store cookies, authorization headers, API keys, or private user data in evidence artifacts.
- Redact sensitive URL query parameters such as token, key, secret, password, signature, and access_token.
- Disclose source access gaps instead of inventing evidence.
- Prefer stable public URLs, exchange disclosure pages, and local archived files when available.
- Remote snapshots are optional and off by default; when enabled, obey domain allow/deny policy, max byte limits, timeout, and content hash recording.

### Freshness expectations

- A0/A1 financial and product claims should normally be refreshed for each full run unless the document is a stable annual/interim filing.
- Market/crowding and price-sensitive claims should be current to the report date.
- Weak leads older than the configured freshness window should go to `do_not_carry_forward` unless reconfirmed by stronger sources.

### Canonical IDs and deduplication

Agent 5.5 should assign stable `source_id` values and avoid duplicate ledger rows for the same source/claim pair. If two sources conflict, keep both and route the conflict to Agent 9 rather than choosing silently.
