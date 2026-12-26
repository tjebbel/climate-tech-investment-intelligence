# Build guide: the clocks overview

This guide builds the first scene of the storyboard (`tableau/iron_viz_storyboard.md`): one row per clock, with the target year, the arrival year and a status.

## 1. Connect
1. Open Tableau Desktop or Tableau Public and connect to the text file `data/processed/transition_clocks_public.csv`.
2. Check the data types: `Latest Date`, `Target Date`, `Arrival Date Straight Line` and `Arrival Date Compound` are dates; values and paces are numbers.
3. The file has 15 rows. `Clock Id` is the key.

## 2. Calculated fields
Create the fields from the storyboard table in this order: Years remaining, Required pace, Pace ratio, Arrival (straight line), Arrival (compound), the parameter `Growth shape`, Arrival (chosen), Years late and Status. Clocks without a recent pace (C13, C14, C15) return no arrival from these formulas: for those, use the columns `Arrival Year External` and `Arrival Year Projection Low` from the file.

Check your results against the file: C01 should arrive in 2034 on a straight line and in 2031 with compound growth; C02 in 2035 and 2029; C09 in 2041; C12 in 2032.

## 3. The chart
1. Put `Indicator` on Rows, sorted by Years late.
2. Put `Target Date` on Columns as a continuous date and choose the Gantt bar mark.
3. Create `Days late` as `DATEDIFF('day', [Target Date], [Arrival (chosen)])` and put it on Size, so the bar runs from the target to the arrival date.
4. Add `Arrival (chosen)` as a second continuous date on Columns, make it a dual axis with synchronised axes and use a circle mark.
5. Put `Status` on Colour.
6. Show the parameter control for `Growth shape`.

## 4. Text and tooltips
- Title: say what the reader should see, for example "Two clocks depend on how growth continues".
- Tooltip: indicator, latest value and date, target, pace needed and achieved, `Story Note` and `Source Ids`.
- Caption: arrival years are extrapolations of the latest pace, not forecasts. Sources are in `market_metrics_public.csv`.

## 5. Next scenes
- Solar and wind growth: connect `electricity_growth_public.csv` and `academic_benchmarks_public.csv`.
- Waiting time and the Dutch timeline: connect `timeline_public.csv` and filter on `Series Id` (for example `US_INTERCONNECTION_WAIT_MONTHS`, `NL_RENEWABLE_SHARE_PCT`, `NL_OFFSHORE_WIND_GW`, `NL_BATTERY_POWER_GW`, `NL_GHG_REDUCTION_PCT`).
