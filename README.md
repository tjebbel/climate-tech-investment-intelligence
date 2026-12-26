# Climate Tech Investment Intelligence

**Which parts of the energy transition will hit their targets on time, which will not, and is the money going to the right places?** A dataset and a method for six climate-tech segments, seen from the Netherlands, the European Union and the world.

## Three findings
**1. Solar has outrun the literature.** Studies put the typical fastest national growth of solar at about 0.8% of electricity generation a year. In 2015, 3 of 71 countries were at or above that level; in 2024 it was 31. Wind hardly moved: 10 countries at its equivalent level in 2015, 15 in 2024.

**2. Most other targets arrive late.** Of 22 targets, three are met early or on time, two only if growth keeps compounding, and fifteen arrive late if the recent pace continues or, for some, on official projections. Two have no pace to measure. EU offshore wind reaches its 60 GW goal for 2030 in 2046 at the recent pace, or in 2035 if its growth rate holds.

**3. The grid sets the pace.** A wind or solar project takes one to five years, the grid it needs five to fifteen. On the Dutch waiting list for offtake, 2,656 requests joined in the first half of 2026 and 1,699 were honoured.

**What it means for capital:** EU climate investment covered 61% of the yearly need in 2025. Wind covered a quarter of its need and grids 78%, while solar and batteries were already above theirs (I4CE).

![Target year and arrival year for each clock](figures/clock_delays.png)

*Each row is a target. The black tick is the target year; the marks show when it is reached if the latest yearly amount continues (circle), if the latest growth rate continues (diamond), or according to another source (square). These are extrapolations of the recent pace, not forecasts.*

## How far to trust this
- **What has been checked by hand.** `data/raw/headline_checks.csv` lists the 29 figures behind the planned dashboard, with a link for each. On 26 December 2026 none had been checked by hand yet.
- **Reuse terms.** Of the 105 sources behind the public files, 49 state terms that allow reuse. For the other 56 the terms are unconfirmed, missing or unknown, or a single finding is cited from a paper. Figures are cited with attribution; see `licence_status` before you reuse them.
- **What the labels mean.** "Published figure" means that a high-quality source reports the number. It does not mean that it was independently verified.

## What is in the repository
| What | Size | File |
|---|---|---|
| Sources | 143, of which 105 feed the public files | `data/raw/source_register.csv` |
| Market metrics | 360, of which 311 public | `data/processed/market_metrics_public.csv` |
| Time series | 38 series, 2,891 points | `data/processed/timeline_public.csv` |
| Clocks: when is a target reached? | 23, of which 22 public | `data/processed/transition_clocks_public.csv` |
| Academic papers and the benchmark values taken from them | 40 and 62 | `data/raw/literature.csv`, `data/raw/academic_benchmarks.csv` |
| Statements by agencies and researchers | 31, of which 29 public | `data/processed/expert_outlooks_public.csv` |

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
```
Files in `data/processed` are generated: change the raw files and rebuild.

## Where to read on
- `documentation/methodology.md`: how the clocks, labels and benchmarks work
- `documentation/literature_review.md`: what the academic literature measured
- `documentation/data_dictionary.md`: every file and column
- `tableau/release_build_guide.md`: how to build the three dashboards of the first release; `tableau/iron_viz_storyboard.md` holds the full design

Code is under the MIT licence. Figures from third parties remain under the terms of their publishers.
