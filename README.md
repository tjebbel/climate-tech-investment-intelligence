# Climate Tech Investment Intelligence

**Which parts of the energy transition will hit their targets on time, which will not, and is the money going to the right places?** A dataset and a method for six climate-tech segments, seen from the Netherlands, the European Union and the world.

[![When will the energy transition arrive? Five of the 22 targets, with the year each is reached](docs/preview.png)](https://tjebbel.github.io/climate-tech-investment-intelligence/)

**[Open the interactive page](https://tjebbel.github.io/climate-tech-investment-intelligence/)**: 22 targets, the year each one is reached, how much faster it has to go, and how well the calculation worked in the past. Also [in Dutch](https://tjebbel.github.io/climate-tech-investment-intelligence/nl/).

## Three findings
**1. Solar has outrun the literature.** Studies put the typical fastest national growth of solar at about 0.8% of electricity generation a year. In 2015, 3 of 71 countries were at or above that level; in 2024 it was 31. Wind hardly moved: 10 countries at its equivalent level in 2015, 15 in 2024.

**2. Most other targets arrive late.** Of 22 targets, three are met early or on time, three only if growth keeps compounding, and fifteen arrive late if the recent pace continues or, for some, on official projections. One has no pace to measure. The three on time are in China (two) and India; if the same amount is added each year, none of the 13 Dutch and EU targets is. To be on time, the Netherlands needs 1.3 times its recent pace for renewable energy, the world 1.7 times for renewable capacity, the EU 3.5 times for offshore wind and 43 times for electrolysers. EU offshore wind reaches its 60 GW goal for 2030 in 2046 at the recent pace, or in 2035 if its growth rate holds.

**3. The grid sets the pace.** A wind or solar project takes one to five years, the grid it needs five to fifteen. On the Dutch waiting list for offtake, 2,656 requests joined in the first half of 2026 and 1,699 were honoured. Dutch emissions stood still in 2025, at 36% below 1990.

**What it means for capital:** EU climate investment covered 61% of the yearly need in 2025. Wind covered a quarter of its need and grids 78%, while solar and batteries were already above theirs (I4CE).

![Target year and arrival year for each clock](figures/clock_delays.png)

*Each row is a target. The black tick is the target year; the marks show when it is reached if the latest yearly amount continues (circle), if the latest growth rate continues (diamond), or according to another source (square). These are extrapolations of the recent pace, not forecasts.*

## How far to trust this
- **Did the calculation work in the past?** On average, but not per country. In 472 past cases of solar and wind in 48 countries, the median outcome after five years was 103% of the same-amount calculation and 70% of the same-rate one. One case in ten ended below 58% of the same-amount calculation and one in ten above 189%. Read an arrival year as a direction, not a date. See `documentation/methodology.md`.
- **What the comparison means.** The 22 targets are a selection, not a sample, and they are not equally hard: China chose a target that asks for less than it already builds. Being on time is no ranking of countries.
- **What has been checked by hand.** `data/raw/headline_checks.csv` lists the 29 figures behind the planned dashboard, with a link for each. On 26 December 2026 none had been checked by hand yet.
- **Reuse terms.** Of the 116 sources behind the public files, 51 state terms that allow reuse. For the other 65 the terms are unconfirmed, missing or unknown, or a single finding is cited from a paper. Figures are cited with attribution; see `licence_status` before you reuse them.
- **What the labels mean.** "Published figure" means that a high-quality source reports the number. It does not mean that it was independently verified.

## What is in the repository
| What | Size | File |
|---|---|---|
| Sources | 154, of which 116 feed the public files | `data/raw/source_register.csv` |
| Market metrics | 373, of which 324 public | `data/processed/market_metrics_public.csv` |
| Time series | 38 series, 2,895 points | `data/processed/timeline_public.csv` |
| Clocks: when is a target reached? | 23, of which 22 public | `data/processed/transition_clocks_public.csv` |
| Past cases used to test the calculation | 472 in 48 countries | `data/processed/method_backtest_public.csv` |
| Academic papers and the benchmark values taken from them | 40 and 62 | `data/raw/literature.csv`, `data/raw/academic_benchmarks.csv` |
| Statements by agencies and researchers | 34, of which 32 public | `data/processed/expert_outlooks_public.csv` |

The six segments are energy storage, grid flexibility, low-carbon industry, renewable generation, energy software and carbon management. The folders `nl`, `eu` and `global` in `data/processed` each hold the data and an overview for one perspective.

**Not in this release:** company profiles, funding rounds, prices, returns and a financial model. The dataset says where targets and money diverge; it does not value companies or deals. Empty templates for that work are in `planned/`.

## Two more figures
![Countries at or above growth ceilings from the literature](figures/growth_ceilings.png)

Countries with at least 30 TWh of generation. 2025 is left out because only 60 of the 71 have reported.

![Lead times in official sources and in the literature](figures/lead_times.png)

Definitions differ per row, so read this as orders of magnitude. The Australian and European averages come from papers of which only the abstract was read.

## Rebuild and check
```text
python3 analysis/build_public_datasets.py   # rewrites data/processed from data/raw (pandas, numpy)
python3 analysis/validate_data.py           # checks the raw files and the public outputs
python3 analysis/check_clock_math.py        # tests the clock arithmetic on cases worked out by hand
python3 analysis/make_figures.py            # redraws the figures (matplotlib)
python3 analysis/build_page.py              # rebuilds the interactive page, in English and Dutch
python3 analysis/build_page.py --check      # fails when that page is behind the data
```
Files in `data/processed` are generated: change the raw files and rebuild.

## Where to read on
- `documentation/methodology.md`: how the clocks, labels and benchmarks work
- `documentation/literature_review.md`: what the academic literature measured
- `documentation/data_dictionary.md`: every file and column
- `tableau/release_build_guide.md`: how to build the three dashboards of the first release; `tableau/iron_viz_storyboard.md` holds the full design

Code is under the MIT licence. The page uses the typeface Overpass, under the SIL Open Font License (`analysis/fonts/OFL.txt`). Figures from third parties remain under the terms of their publishers.
