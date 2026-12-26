# Tableau Public dashboard specification

## Workbook strategy
Build one workbook with four dashboard tabs, using small, purpose-built processed CSVs. Avoid one giant workbook with dozens of worksheets. Keep extracts lean and use aggregated data where row-level detail is not needed.

## Dashboard 1 — Market Landscape
**Audience question:** Where is climate-tech investment activity concentrated, and where are the evidence gaps?
- KPI strip: companies mapped; funding events; disclosed funding; segments covered.
- Treemap or bar chart: companies by technology segment.
- Timeline: disclosed funding by year and segment.
- Map: company headquarters by country (only when location data is reliable).
- Scatter: segment maturity vs funding activity (clearly label proxy/estimate).
- Filters: geography, technology, stage, year.
- Footnote: disclosed funding is not total market investment; coverage bias must be visible.

## Dashboard 2 — Competitive Intelligence
**Audience question:** Which capabilities are already served, and where might a differentiated workflow exist?
- Competitor comparison matrix with capability dimensions.
- Heatmap: competitor vs capability, with evidence status.
- Segment/customer coverage.
- Pricing evidence panel: public price / quote-based / undisclosed.
- Evidence drawer or detail table: source, date checked, claim type, confidence.
- Do not create a numeric “winner” score unless scoring rules are transparent and validated.

## Dashboard 3 — Pricing & Business Case
**Audience question:** Under what assumptions could an advisory-to-software model become viable?
- Revenue by stream and year (scenario selector).
- Revenue composition by service, subscription and software.
- Operating result and cashflow (separate metrics).
- Break-even revenue vs modelled revenue.
- Sensitivity: customer count, average contract value, sales cycle, delivery hours and gross margin.
- Clearly label all inputs as hypotheses until validated.

## Dashboard 4 — Investment Decision Framework
**Audience question:** How does evidence become an investment view?
- Four-layer framework: market, technology, financial, evidence.
- Risk register by risk category and severity.
- Evidence quality distribution.
- Missing-information tracker.
- Sample company/technology case with source-linked claims.
- Output: investment thesis, key risks, diligence questions and decision conditions.

## Data model
Prefer separate, clean CSVs with stable IDs. Join on `company_id`, `technology_id`, `competitor_id` and `source_id`. Avoid many-to-many joins that duplicate funding totals. Aggregate funding at company/period/segment level before combining with company attributes.

## Visual and performance rules
- Target 5–7 meaningful views per dashboard, not 40+.
- Use one consistent colour meaning across tabs (e.g. technology segment or evidence status).
- Keep source detail in a separate table or tooltip.
- Use extracts and pre-aggregated CSVs where appropriate.
- Hide unused fields and worksheets before publishing.
- Test on a public-safe copy before publishing to Tableau Public.
