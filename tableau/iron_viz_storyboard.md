# Iron Viz 2027 storyboard: clocks of the energy transition

## Contest facts
- Theme: Time. Submissions are due on 18 January 2027 at 11:59 a.m. Pacific time, which is 20:59 in the Netherlands. Checked on the Tableau Iron Viz page in December 2026.
- Judged on design, storytelling and analysis. The analysis criteria ask that the topic fits the theme, that data and calculations are accurate and clean, that the analysis is mostly produced within Tableau and that it shows a broad range of Tableau capabilities.
- Build in Tableau Desktop or Tableau Public, publish on Tableau Public as a native workbook with downloads enabled, one entry per person. Submit at https://www.tableau.com/iron-viz-submit.
- Not checked: the 2027 official rules PDF could not be opened (the site blocks automated reading). Link: https://wp.sfdcdigital.com/tableau/en-us/wp-content/uploads/sites/47/documents/iron-viz/2027/TableauIronViz2027GlobalQualifierContestOfficialRules-English.pdf
- Open question before any submission: the 2026 rules required the submission to be the entrant's original creation, owned 100% by the entrant, and prohibited "help, assistance, or aid in any form" (Submission Guidelines d, g and j). Check first whether the way the dataset, analysis, figures and build guides in this repository were made meets that rule. Read the 2027 text on assistance, originality, data set and residency, and ask the organisers if it is unclear. The dashboard can be published as a portfolio piece either way.
- Build guides: `clocks_build_guide.md` (scene 1), `scenes_2_to_5_build_guide.md` and `scenes_6_and_7_build_guide.md`.

## Story in one sentence
The energy transition does not run on one clock: solar and batteries run ahead of the models, wind, hydrogen and carbon capture run behind them, and grid queues add waiting time.

The opening question comes from the literature: how long will it take? Past energy transitions took 50 to 100 years; today's targets allow five to fifteen.

## Data to connect
All files are in `data/processed` and contain only public sources.

| File | Rows | Use |
|---|---|---|
| transition_clocks_public.csv | 22 | One row per clock: latest value, target, pace needed and achieved, arrival dates, status |
| clock_paths_public.csv | 712 | Each clock year by year: the path needed, the straight line and the compound path. One line chart per clock without any calculation |
| story_facts_public.csv | 52 | Headline sentences with their value, to check the text on the viz against |
| timeline_public.csv | 2,895 | Every time series in long form: filter on `series_id` and `geography` |
| electricity_growth_public.csv | 462 | Solar and wind per region and year since 2000 |
| academic_benchmarks_public.csv | 62 | Reference lines and bands with their citation |
| country_growth_public.csv | 1,835 | Solar and wind growth per year for the 71 countries with at least 30 TWh of generation |
| growth_ceiling_counts_public.csv | 189 | Per year: how many of those countries grow at or above each ceiling from the literature |
| share_milestones_public.csv | 160 | The year each place reached 1, 5, 10 and 20 percent solar or wind |
| clock_history_public.csv | 26 | What the EU and Dutch renewable-share clocks would have said in each year since 2013 |
| clock_sensitivity_public.csv | 8 | The same two clocks with the pace measured over 1, 3, 5 and 10 years |
| lead_times_public.csv | 21 | How long projects take, from half a year (building a battery) to sixteen (mines) |
| benchmark_comparison_public.csv | 140 | Answer key: our figures against the benchmarks |
| market_metrics_public.csv | 324 | Single figures with their source; scene 6 uses the investment rows MM354 to MM367 |
| expert_outlooks_public.csv | 32 | What agencies and researchers say about pace and timing, each next to the clock it can be read against |

The folders `nl`, `eu` and `global` hold the same data split by perspective.

## Release cut: three scenes
Build guide: `release_build_guide.md`. The seven clocks include one that is on time (India), because a selection of late clocks only would mislead; say on screen that these are 7 of 22.

Seven scenes are too many for one story. Build these three first; the others stay as material for later versions.

| Scene | Question | Sheets | Built from |
|---|---|---|---|
| A. What time is it? | Which targets arrive on time? | The clocks, limited to C01, C02, C05, C09, C10, C18 and C22, with the switch between straight-line and compound growth | Scene 1 |
| B. Fast and slow | Why do the clocks differ? | Solar growth against the ceilings (2a) and the number of countries above each ceiling, solar beside wind | Scene 2, with the wind chart of scene 3 |
| C. The Netherlands waits | What does this look like at home? | The Dutch renewable-share clock and its own history (5b), the PBL projection for 2030, and the lead times of projects against grids | Scenes 4 and 5 |

Line of argument: some clocks run fast and most run slow; the fast one is solar, which can be built without waiting; in the Netherlands the wait for the grid is now visible. Close with the caution that a clock is a reading of the recent pace, shown by the history of the Dutch clock.

Text on the dashboard: one title, one sentence per scene and one caption with sources. Look up every figure in `data/raw/headline_checks.csv` before publishing. The figures of scene B come from the Our World in Data file and from paper L06 (benchmarks B06 and B07) and are checked against the tables in the build guide.

## Scenes

### 1. What time is it?
One row per clock. A mark at the target year, a second mark at the arrival year, a bar between them coloured by status. A parameter switches between straight-line and compound arrival, which moves the storage and tripling clocks from late to on time.
Numbers to show: the tripling pledge of 11,000 GW by 2030 arrives in 2034 on a straight line and in 2031 with compound growth; storage arrives in 2035 or 2029; China reached its 2030 pledge of 1,200 GW in July 2024.

### 2. The fast clock: solar
Line chart of solar growth as percent of generation added per year, 2010 to 2025, for the world, China, the EU and the Netherlands. Reference band for the fastest national cases in the literature (0.6 to 0.8), reference line for the growth that half of the 1.5 C scenarios exceed (1.4). The world line crosses both: 1.55 on a three-year mean, 2.0 in 2025.
Third chart, the strongest for the theme: the number of countries above each ceiling per year. For solar at 0.8 it runs 3 (2015), 11 (2020), 31 (2024) of 71 countries; 13 countries are above the earlier record of 2.3. The same chart for wind stays flat (10 countries above 1.1 in 2015, 15 in 2024).
Second chart: solar share of world electricity, 8.7% in 2025, with a straight-line continuation to 2030 (15.6% on the three-year trend) against the academic median projection (12.3%, range 10.6 to 14.8) and the 1.5 C median (23.3%).

### 3. The slow clocks: wind, hydrogen, carbon capture
The same growth chart for wind: 0.66 for the world against 1.3 needed.
Split wind in two with `EU_ONSHORE_WIND_GW` and `EU_OFFSHORE_WIND_GW`: in the three years to the end of 2024 the EU added 12.6 GW of onshore wind a year and 1.8 GW offshore. The offshore fleet stood at 20.7 GW; the EU strategy asks for 60 GW by 2030 (reached in 2046 on a straight line) and the member states' goal for 86 to 89 GW (2060). That goal was 109 to 112 GW when first agreed in 2023.
Hydrogen as a scale break: 0.31 GW in the EU at the end of 2024 against 6 GW promised, and 0.49 GW a year later against 40 GW for 2030; 4 GW worldwide against 350 GW in 1.5 C scenarios. Announced hydrogen for 2030 fell from 49 to 37 Mt between two IEA reviews, with 4.2 Mt backed by committed projects.
Carbon capture: about 50 Mt a year operating against an EU target of 50 Mt of injection capacity by 2030 and a feasible upper bound of 0.37 Gt a year worldwide in the literature.

### 4. Waiting time
A ladder of lead times from `lead_times_public.csv`: 1 to 5 years for a wind or solar project, 5 to 15 years for grid infrastructure, 14.1 years on average for European transmission investments, 16 years for a mine. Step chart of the months from interconnection request to operation in the United States: 22 (2008), 36 (2015), 55 (2024), 61 (2025). Dutch large batteries add a local ladder: one to five years of development, half a year to two years of building. Next to it the Dutch waiting list and the cost of grid congestion in the EU (EUR 4.0 billion in 2023, EUR 4.3 billion in 2024).

### 5. The Netherlands, 2010 to 2040
One timeline with the renewable share (3.9% in 2010, 22.9% in 2025, 39% expected for 2030; PBL projects 34%, range 31 to 37%), offshore wind (21 GW planned for 2030, now 2040 in the official baseline), batteries (1.3 GW in 2025 to 28 GW in 2040; large batteries went from 84 systems and 0.35 GW at the end of 2024 to 286 systems and 0.75 GW a year later), dynamic contracts (5% of households in late 2024, 8% in mid-2026) and greenhouse gas reduction (37% in 2024, 55% target for 2030, reached between 2031 and 2038 in official projections). Add the clock's own history from `clock_history_public.csv`: read in 2017, the Dutch renewable-share clock pointed to 2107; in 2020 to 2031; today to 2032. Electrolysis repeats the offshore wind pattern: 3 GW moved from 2030 to 2035.

### 6. Does the money follow?
One chart for the EU, from `market_metrics_public.csv` (rows MM356 to MM360, source I4CE): bars for the share of yearly investment needs covered in 2025, with a reference line at 100%. All climate investment 61% (EUR 534 billion of 878), wind power 25%, electricity grids 78%. Solar, battery storage and public charging are above 100% according to I4CE, but the dataset holds no percentage for them: show them as a text note beside the chart, not as bars with an invented length.
Beside the wind bar, show the offshore wind clock (`C18`: target 2030, arrival 2046 on a straight line, 2035 with compound growth). Beside the grid bar, show the waiting times of scene 4. The point of the scene: the fast clock has the money, the slow clocks do not.
A second, smaller panel for the world from rows MM362 to MM366 (source IEA, 2026): solar USD 365 billion, upstream oil and gas 546, coal supply 180, nuclear 80, low-emissions fuels 30. The smallest bar covers biofuels, biogases, hydrogen and hydrogen-based fuels. Carbon capture is counted separately: just over USD 5 billion in 2025 (MM336).
Say on the viz that the 25% covers all wind power while the clock is offshore wind only, that the European Commission's EUR 660 billion a year (MM354) covers the energy sector alone and is not a second estimate of I4CE's EUR 878 billion, and that the scene is a single year: there is no investment time series in the dataset yet.

### 7. What the experts say (closing scene)
A table or a row of cards from `expert_outlooks_public.csv`, grouped by `question`: when is the target reached, how reliable are announcements, how good were earlier expectations, how long do transitions take, where does the present course lead, is the money following. Show `body`, `statement` and the reference with its link; where `compare_clock_id` is filled, show the clock's own arrival year beside it.
Three pairings carry the scene: the IEA expects the tripling around 2032 where the clock says 2034 on a straight line and 2031 with compound growth; the European Environment Agency projects 54% for the EU by 2030 where the clock says 55% is reached in 2036; 7% of announced electrolysis was running on time and 88% of carbon capture plans failed, where both clocks point beyond 2080.
End on the caution: model projections of solar cost averaged a decline of 2.6% a year where 15% happened. Experts were too slow about solar; a clock that continues the recent pace can be too slow as well.
State that the statements are paraphrased, and mark the papers read as abstracts only (`not_read_in_full`).

## Calculations to build in Tableau
Build these in the workbook so that the analysis is done in Tableau. The matching columns in the CSV files are the answer key.

| Calculation | Formula |
|---|---|
| Years remaining | `DATEDIFF('day', [Latest Date], [Target Date]) / 365.25` |
| Required pace | `([Target Value] - [Latest Value]) / [Years remaining]` |
| Pace ratio | `[Recent Pace Per Year] / [Required pace]` |
| Arrival, straight line | `DATEADD('day', INT(365.25 * ([Target Value] - [Latest Value]) / [Recent Pace Per Year]), [Latest Date])` |
| Arrival, compound | `DATEADD('day', INT(365.25 * LN([Target Value] / [Latest Value]) / LN(1 + [Recent Growth Pct] / 100)), [Latest Date])` |
| Arrival, chosen | `IF [Growth shape] = "Compound" AND NOT ISNULL([Recent Growth Pct]) THEN [Arrival, compound] ELSE [Arrival, straight line] END` |
| Years late | `DATEDIFF('day', [Target Date], [Arrival, chosen]) / 365.25` |
| Status | `IF [Years late] <= 0.5 THEN "Ahead or on time" ELSEIF [Years late] <= 5 THEN "Late" ELSE "Very late" END` |
| Solar growth, percent of generation | `100 * (ZN(SUM([Solar Electricity])) - LOOKUP(ZN(SUM([Solar Electricity])), -1)) / SUM([Electricity Generation])` |
| Three-year mean | `WINDOW_AVG([Solar growth, percent of generation], -2, 0)` |
| Latest year per region | `{ FIXED [Entity] : MAX([Year]) }` |
| Share in 2030 on trend | `[Share latest] + (2030 - [Latest year]) * [Share gain 3yr]` |

Add a string parameter `Growth shape` (Straight line, Compound) and a numeric parameter for a what-if growth rate. Compute the table calculations along Year, restarting for every Entity. Use reference lines and bands for the benchmark values, with the citation in the tooltip.

## Reference figures
`figures/clock_delays.png`, `growth_ceilings.png` and `lead_times.png` in the repository show scenes 1, 2 and 4 as static charts. Use them as a layout reference and as a check on the Tableau versions; build the charts themselves in Tableau.

## Design checklist
- One colour per status, chosen from a colour-blind-safe palette; do not rely on red and green.
- Fonts of 12 pt or larger, a title, a one-line summary and a caption with the source on every chart.
- State on the viz that arrival years are extrapolations of the latest pace, not forecasts, and that wind includes offshore wind.
- List the sources with links in a final section; the citation text is in `academic_benchmarks_public.csv` and `market_metrics_public.csv`.
- Check every number on the viz against the CSV answer key before publishing.
