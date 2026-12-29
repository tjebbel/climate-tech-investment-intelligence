# Data dictionary

## Raw datasets (`data/raw`)

| Dataset | Grain | Primary key | Purpose |
|---|---|---|---|
| competitors.csv | One row per competitor/product | competitor_id | Capability comparison |
| market_metrics.csv | One row per metric, segment, geography and period | metric_id | Market size, deployment and adoption indicators |
| source_register.csv | One row per source | source_id | Provenance, quality and reuse rights |
| headline_checks.csv | One row per dashboard figure | check_id | Figures to look up in the source by hand: fill in `checked_on`, `value_in_source` and `result` (same or different) |
| transition_clocks.csv | One row per time-to-target clock | clock_id | Which metrics form a clock and how it is calculated |
| eurostat_renewable_share.csv | One row per area and year | geo + year | Renewable share of gross final energy consumption, 2010-2025 (EU and NL) |
| eurostat_wind_capacity.csv | One row per area, technology and year | geo + technology + year | Onshore and offshore wind capacity in MW: EU 2017-2024, NL 2010-2024 |
| owid_electricity_subset.csv | One row per region and year | country + year | Electricity generation by source since 2000 for 18 regions (Our World in Data) |
| owid_electricity_countries.csv | One row per country and year | country + year | Generation and solar and wind shares since 1985 for the 71 countries with at least 30 TWh of generation in 2024 (Our World in Data) |
| literature.csv | One row per paper | lit_id | Academic papers and where each was found |
| academic_benchmarks.csv | One row per benchmark value | benchmark_id | Numbers from the literature to compare the dataset with |

The empty templates for companies, funding, prices and the financial model are in `planned/`.

`source_register.csv` has a derived column `licence_status` (what is known about the reuse terms), which is repeated per metric in the public files.

`research/segment_notes.csv` holds one analyst note per perspective and core segment (labelled Analyst hypothesis).

### expert_outlooks.csv
One row per statement by an agency, a research group or a company about pace or timing. Columns: `outlook_id`, `body`, `body_type` (official agency, research consortium, company forecast, academic study), `market_segment`, `perspective`, `question`, `statement` (our paraphrase, one sentence), `value` and `unit` (the headline number, empty for a qualitative statement), `refers_to_year`, `compare_clock_id` (the clock in `transition_clocks.csv` that the statement can be read against, or empty), `reference_id` (a `source_id` or a `lit_id`), `confidence`.

`data/processed/expert_outlooks_public.csv` keeps the rows whose reference is a publishable source or a paper, and adds `reference`, `link`, `published`, `authors`, `not_read_in_full` and the clock's own label, target year, arrival years and status.

## Required conventions
- Dates: ISO `YYYY-MM-DD`.
- Country: ISO country name or ISO-2 code, consistently.
- Currency: ISO 4217 (EUR, USD, GBP).
- Percentages: store as numeric percentage points (e.g. 12.5), document this convention.
- Confidence: High / Medium / Low.
- Evidence type: Published figure / Company claim / Third-party estimate / Analyst hypothesis.
- Missing data: blank or `unknown`; never silently estimate.

## market_metrics.csv

| Column | Meaning |
|---|---|
| metric_id | Stable ID (MM001, ...) |
| market_segment | One of the six core segments, or a supporting segment: Heat and electrification, Investment and finance, System context |
| perspective | NL, EU or Global, derived from geography |
| geography | Country or region the value is about |
| metric_name | What is measured |
| metric_value | Always numeric; a range is stored as two rows (low end, high end) |
| unit | Unit of the value |
| period_start, period_end | Period the value covers; a stock at a date has the same start and end; blank when the source gives no date |
| scenario | actual, provisional, target, forecast, scenario, budget, milestone or estimate |
| evidence_type | Published figure when the value is an actual, target, budget or milestone from a High-quality public source; otherwise Third-party estimate |
| source_id | Link to source_register.csv |
| methodology_note | Scope, definition or caveat |
| confidence_level | High, Medium or Low |
| series_id | Points with the same series_id form one time series on one scale; blank for single values |

## transition_clocks.csv

| Column | Meaning |
|---|---|
| clock_id | Stable ID (C01, ...) |
| perspective, geography, market_segment, indicator, unit | What the clock measures |
| short_label | Place and target in a few words, for chart labels |
| method | stock_flow, stock_previous, stock_rate, flow_rate, share_pace, achieved, external, interp or required_only (see methodology.md) |
| latest_metric_id, previous_metric_id, flow_metric_id, growth_metric_id, target_metric_id | Metrics the clock is built from |
| latest_factor | Multiplier to bring the latest value to the clock's unit (blank means 1) |
| proj_a_low_id, proj_a_high_id, proj_b_low_id, proj_b_high_id | Two official projection points (low and high end) for the interp method |
| external_year, external_source_id, external_note | An arrival year or remark from another source |
| story_note | One line for the dashboard |

## Processed datasets (`data/processed`)

All files are written by `analysis/build_public_datasets.py` and hold only rows from sources with `publicly_publishable = yes`.

| File | Grain | Notes |
|---|---|---|
| market_metrics_public.csv | One row per public metric | Metric columns plus publisher, source_title, source_url, reuse_license and licence_status |
| timeline_public.csv | One row per series, place and date | Columns: perspective, geography, market_segment, series_id, indicator, date, year, value, unit, scenario, source_id, publisher, metric_id, origin |
| electricity_growth_public.csv | One row per region and year | Generation, shares, TWh added, growth as percent of generation, 3-year means, share gains |
| transition_clocks_public.csv | One row per public clock | Columns below |
| academic_benchmarks_public.csv | One row per benchmark | Benchmark columns plus citation, DOI, read depth and links |
| benchmark_comparison_public.csv | One row per comparison | Our value, the benchmark value and their ratio |
| segment_coverage_public.csv | One row per segment and perspective | Counts of metrics, sources, series, points, clocks and benchmarks |
| country_growth_public.csv | One row per country and year | Solar and wind TWh added, growth as percent of generation and its 3-year mean, for 71 countries since 2000 |
| growth_ceiling_counts_public.csv | One row per year, technology and benchmark | Number of countries with data and number at or above the benchmark level |
| share_milestones_public.csv | One row per place and technology | First year at 1, 5, 10 and 20 percent of electricity, and the years in between; a note marks a level that was passed before the data start |
| milestone_cohorts_public.csv | One row per technology and adoption cohort | How many countries went from 1 to 5 percent, how fast, and how many did so within five years |
| clock_sensitivity_public.csv | One row per renewable-share clock and pace window | Pace over 1, 3, 5 and 10 years, the share that pace gives in the target year and the first year at the target |
| clock_history_public.csv | One row per renewable-share clock and year | What the clock would have said in each year since 2013 (3-year pace, today's target) |
| method_backtest_public.csv | One row per country, technology and starting year | Past solar and wind generation: the recent pace, what the straight line and compound growth gave five years ahead (TWh), the actual figure as percent of both, and `pace_multiple`, the average yearly addition over those years divided by the recent pace |
| method_backtest_summary_public.csv | One row per test and technology | `main` is the test used on the page, each `check` changes one setting. Medians, 10th and 90th percentiles, the 95% interval of the median (main test only), and the share of cases in which the pace at least doubled or rose five times |
| lead_times_public.csv | One row per lead time | Every metric and benchmark whose name starts with `Lead time:`, with the value in years |
| clock_paths_public.csv | One row per clock, path and year | Year-end values of three paths: `needed` (straight to the target), `straight line` and `compound` (recent pace continued, capped at the target), up to 2045 |
| story_facts_public.csv | One row per headline sentence | A stable `fact_id`, the sentence, its value and the file and row it comes from |
| nl/, eu/, global/ | Per perspective | metrics.csv, timeline.csv, clocks.csv (same columns as above) and a generated README.md |

### Columns of transition_clocks_public.csv

| Column | Meaning |
|---|---|
| latest_value, latest_date, latest_basis | Latest stock or share, its date and whether it is an actual, a forecast or derived |
| target_value, target_date, target_year | The target |
| years_remaining | Years from the latest date to the target date |
| required_pace_per_year, recent_pace_per_year, pace_ratio | Units per year needed, units per year achieved recently, and recent divided by needed |
| required_growth_pct, recent_growth_pct | The same comparison as compound growth per year, two decimals (not for shares) |
| reached_date | Date on which a target was already reached |
| arrival_date_straight_line, arrival_year_straight_line, years_late_straight_line | Arrival if the recent yearly amount continues |
| arrival_date_compound, arrival_year_compound, years_late_compound | Arrival if the recent growth rate continues |
| arrival_year_external, years_late_external | Arrival year given by another source |
| arrival_year_projection_high, arrival_year_projection_low | Arrival read off official projections (high and low end) |
| arrival_year_earliest, arrival_year_latest, years_late_earliest, years_late_latest | Range over the estimates above |
| shortfall_at_target_date_pct | Share of a target that was missing when its date passed; blank when the latest value is not from that date |
| status | reached early, ahead or on time, depends on growth shape, late, very late or no pace data |
| external_note, story_note, source_ids | Remarks and the sources of every metric used |

Arrival dates after 2100 are left blank; the arrival year is still given.

### Columns of literature.csv

| Column | Meaning |
|---|---|
| citation | Author and year as in the Crossref record |
| read_depth, read_via, not_read_in_full | How the paper was read: full text, preprint or working-paper version, or abstract only |
| found_via, consensus_url, scispace_url, pmc_url | Where it was found and links to those records |
| key_finding | The finding in our own words |
| doi_checked, retracted, notices | Result of the Crossref check of the DOI, retraction flag and any correction notice |
