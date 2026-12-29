# Research methodology

## Evidence labels
- **Published figure:** reported by a high-quality source, such as a statistics office, an agency or a research institute. It has not been independently verified. Until 26 December 2026 this label was called "Verified fact", which claimed too much.
- **Company claim:** statement made by a vendor/company; not independently validated.
- **Third-party estimate:** external estimate with its own methodology and limitations.
- **Analyst hypothesis:** interpretation or assumption to be tested.

In `market_metrics.csv` the label is derived: a value is a Published figure when it is an actual, provisional figure, target, budget or milestone from a High-quality source that may be published; forecasts, scenarios and estimates, and anything from a Medium-quality or non-public source, are Third-party estimates.

## Confidence scale
- High: primary source, explicit metric, clear period and methodology.
- Medium: credible secondary source or partial methodological detail.
- Low: indirect inference, marketing language, unclear scope or stale evidence.

## Source hierarchy
1. Regulatory filings, audited reports, official datasets and company documentation.
2. Investor presentations and official press releases.
3. Recognised industry associations and research institutions.
4. Reputable specialist media and market research.
5. Interviews and expert commentary, with consent and attribution rules.

## Data quality rules
- Preserve original currency and unit; add converted fields only with exchange-rate source/date.
- Distinguish announced funding from closed funding where evidence permits.
- Do not treat grant awards, debt, equity and project finance as equivalent.
- Do not compare market-size estimates without aligning geography, period, segment and definition.
- Use `unknown` or blank rather than inventing missing values.
- Maintain one stable ID per company, source, competitor and technology.
- Store a source ID on each material datapoint.

## Public rule
A row reaches `data/processed` only when its source has `publicly_publishable = yes` in the source register. The flag is a judgement per source: yes for public bodies, research institutes and open datasets whose individual figures are cited with attribution, no for commercial data providers, industry associations and press coverage. It does not mean that the reuse terms were confirmed. The column `licence_status` says what is known: stated by the publisher, not confirmed, no statement found, unknown, or citation of a finding. An earlier version of this page said that the licence had been checked for every public source; that was not the case.

## Checking
`headline_checks.csv` lists the figures used on the dashboard. Each one is looked up in the source by hand, filling in the date, the value found and the result (same or different). The validation script fails when a figure differs from its source or when the dataset changes after the list was made.

## Perspectives and segments
Each metric has one perspective: NL for the Netherlands, EU for the European Union and Europe-wide figures, Global for the world and all other countries and regions. The six core segments are energy storage, grid flexibility, low-carbon industry, renewable generation, energy software and carbon management. Three supporting segments hold context: heat and electrification, investment and finance, and system context.

## Scenario labels
`actual` (measured), `provisional` (official first estimate), `target` (set by a government or pledge), `forecast` (an institution's expectation), `scenario` (a conditional pathway or a pipeline of announcements), `budget` (money committed), `milestone` (a dated event) and `estimate` (an approximate figure from the source).

## Time-to-target clocks
A clock compares the latest value of an indicator with a dated target. Time is counted as calendar time at the end of a day, so a stock at 31 December 2025 sits at 2026.0 and a target for the end of 2030 at 2031.0.

- Required pace = (target - latest) / years remaining. Required growth = (target / latest)^(1 / years remaining) - 1.
- Recent pace depends on the method: the additions of the latest year (`stock_flow`), the change since an earlier stock (`stock_previous`, three years for the renewable shares), a growth rate reported by the source (`stock_rate`), a pace reported by the source (`share_pace`), or additions together with a growth rate from which the stock is derived (`flow_rate`, used for Africa).
- Straight-line arrival = latest date + (target - latest) / recent pace. Compound arrival = latest date + ln(target / latest) / ln(1 + recent growth). No compound arrival is calculated for shares, which cannot grow without limit.
- `achieved` records a target that was already reached, `external` takes the arrival year from another source, `interp` reads the year off two official projection points, and `required_only` reports the required pace when no recent pace is known.
- Status: `ahead or on time` when every estimate is at most half a year late, `depends on growth shape` when only the earliest estimate is, `late` when the earliest estimate is at most five years late and `very late` beyond that.

These are extrapolations of one recent period, not forecasts. They ignore saturation, grid access, policy changes and weather, and the compound estimate assumes that a growth rate holds for years. Where the two estimates differ, the later one is the prudent reading; the test below supports that.

## Did this calculation work in the past?
`method_backtest_public.csv` repeats the clock calculation on past data. A case is one country, one technology (solar or wind) and one starting year from 2010. It takes the generation added in that year, continues it for five years as a straight line and as compound growth, and compares both with the generation measured five years later. Countries count when they generated at least 30 TWh and the technology supplied at least 1% of it at the start. That gives 472 cases in 48 countries. In 78 other cases generation had fallen or stood still in the starting year, so there was no pace to continue.

- **Straight line:** the median outcome was 103% of the calculation (95% interval 96-111%, drawing whole countries at random). That supports its place as the default on the page.
- **Compound growth:** the median outcome was 70% (66-74%), so this calculation was usually too optimistic.
- **Spread:** one case in ten ended below 58% of the straight line and one in ten above 189%. In 47% of the cases the outcome was below the straight line and in 28% it was above compound growth. The two estimates are therefore two readings and not a range that contains the outcome.
- **Solar and wind:** solar ended at a median 116% of the straight line, wind at 96%.
- **Faster than before:** in 27% of the cases a country added on average at least twice its earlier yearly amount over the next five years, and in 8% at least five times.

`method_backtest_summary_public.csv` repeats the test over three and eight years, with other minimum shares and with a pace measured over three years. The median stays between 97% and 111% of the straight line and between 48% and 83% of compound growth.

The test has limits. It covers solar and wind generation only, so it says nothing about hydrogen, carbon capture, storage or shares of energy use. Generation varies with the weather, and a weak starting year makes the next pace look high. Cases of one country overlap in time. Countries where solar and wind never reached 1% are not in it.

## Clocks with a reading within the year
The clocks for wind and solar in China and for non-fossil power in India use the latest month (November 2026) and the same month a year earlier. A window of twelve months keeps out the season: China connects much of its new capacity in December. The other clocks use year-end values or the window named in the file.

The clock for Dutch batteries counts systems above 1 MWh (Statistics Netherlands) at both ends of the pace, while the guide value of 110 GWh covers all batteries. Smaller batteries added about 0.5 GWh at the end of 2025, so the clock reads slightly late. Growth of 154% a year on 1.6 GWh cannot last; read its compound year as a lower bound.

## Interactive page
`docs/index.html` and `docs/nl/index.html` read the public clock table. At the recent pace they show the arrival years of that table. The slider multiplies the recent yearly amount, or the recent growth rate, and applies the same two formulas again. Clocks without a recent pace keep the year of the official projection. `data/raw/clock_revisions.csv` keeps the reading of a clock before an update; the page compares it with the present one. The section on speed divides the pace that is needed by the recent pace, for every clock that knows both and is behind. For capacity targets in renewable generation the page adds how often countries sped up as much with solar or wind, counted from `method_backtest_public.csv`; those are single countries and generation, so the figure is an indication. The view is kept in the address (`?growth=rate&place=NL&pace=2#C18`), so a link opens the same view. Dutch labels and statements are translations kept in `analysis/page_text.json`; the build stops when one is missing.

## Growth metric and academic benchmarks
`electricity_growth_public.csv` measures solar and wind growth as the generation added in a year divided by total generation in that year, in percent, and as a three-year mean to dampen weather. This follows the national-growth studies in the literature, which normalise growth to total electricity supply. Their numbers come from fitted growth curves and give the maximum rate a country reached, so the comparison is indicative. Wind in the dataset includes offshore wind; some benchmarks cover onshore wind only. Total generation is used where the studies use electricity supply.

## Tests of time added in the second round
- Growth ceilings: for the 71 countries with at least 30 TWh of generation in 2024, `growth_ceiling_counts_public.csv` counts per year how many have a three-year mean growth at or above each benchmark level. The latest year has fewer countries because not all have reported.
- Milestones: `share_milestones_public.csv` gives the first year in which solar or wind reached 1, 5, 10 and 20 percent of generation. The cohort file compares early and late adopters only where at least five years of data follow the 1 percent year, so that slow countries in recent cohorts are not left out of the comparison.
- Clock sensitivity and history: the two renewable-share clocks are recalculated with the pace measured over 1, 3, 5 and 10 years, and as they would have read in each year since 2013. In these two files a year means the year whose annual figure reaches the target; the main clock file counts calendar time and lands on the same year.
- Lead times: metrics and benchmarks whose name starts with `Lead time:` are collected in `lead_times_public.csv` and converted to years. They mix definitions (request to operation, planning to completion, discovery to production), so they show orders of magnitude.

## Additions of the third round
- Wind split: `eurostat_wind_capacity.csv` holds onshore and offshore capacity in MW; the timeline gives it in GW. Three metrics repeat a value of that file so that a clock can refer to it, and the validation script checks that they match.
- Offshore clocks: the recent pace is the change in the EU offshore fleet over three years. Offshore capacity arrives in large steps, so the compound estimate is the optimistic reading.
- Clock paths: `clock_paths_public.csv` is computed from the rounded values in the public clock table, so anyone can recompute it. The validation script checks that each path reaches the target within one year of the arrival year in that table.
- Story facts: each sentence in `story_facts_public.csv` is filled in by the build script from the data files. Quote these sentences instead of retyping numbers.
- Arithmetic check: `analysis/check_clock_math.py` runs the build functions on made-up cases with answers that can be worked out by hand.

Benchmarks in `academic_benchmarks.csv` keep the wording, unit and scope of the paper. `literature.csv` records for each paper whether it was read in full, as a preprint or working-paper version, or as an abstract only; a benchmark from an abstract carries less weight. Check an exact number against the paper before reuse.

## Additions of the second version: expert outlooks
- `expert_outlooks.csv` records statements, not measurements. Each row paraphrases one conclusion of one body in one sentence and carries the headline number where there is one. Nothing is averaged or ranked.
- A statement is linked to a clock only when it answers the same question for the same target. The clock continues the recent pace; an agency forecast also assumes policies and projects under way. A difference between the two is information, not an error in either.
- Statements come from the reports in the source register and from the papers in `literature.csv`. Rows whose source is not marked as publicly publishable stay in `data/raw`.
- Definitions differ between bodies: IRENA counts the tripling goal as 11.2 TW and the IEA as about 11,000 GW; warming estimates differ in probability level and in what counts as current policy.
