# Build guide for scenes 2 to 5

This guide continues `clocks_build_guide.md` (scene 1) and follows `iron_viz_storyboard.md`. Each scene lists the data source, the steps and the values your sheet must show. Like the first guide, it was written from the data files and not tested in Tableau; menu names may differ slightly in your version.

Conventions used in every scene:
- Year fields: Convert to Dimension, Convert to Continuous, number format `0` (see step 1.4 of the first guide).
- Colours: orange `#C1510F` for what is slow or late, blue `#1F5FA8` for what is fast or on time, black for targets and benchmarks, grey for context. No red and green.
- Benchmarks come from `academic_benchmarks_public.csv`; put `citation` and `doi_url` in the tooltip or the caption of every chart that shows one.

Data sources to add (Data > New Data Source > Text file), all from `data/processed`:

| Name in Tableau | File | Rows |
|---|---|---|
| `Growth` | electricity_growth_public.csv | 462 |
| `Ceilings` | growth_ceiling_counts_public.csv | 189 |
| `Timeline` | timeline_public.csv | 2,895 |
| `Lead times` | lead_times_public.csv | 21 |
| `Clock history` | clock_history_public.csv | 26 |
| `Benchmarks` | academic_benchmarks_public.csv | 62 |

## Scene 2. The fast clock: solar

### Sheet 2a `Solar growth`: growth against the ceilings from the literature
Source `Growth`. This sheet computes the growth in Tableau and uses the CSV columns as the answer key.

1. Filter `entity`: World, China, European Union (27), Netherlands. Filter `year`: 2010 to 2025.
2. Calculated field `Solar growth`:
```
100 * (ZN(SUM([solar_electricity])) - LOOKUP(ZN(SUM([solar_electricity])), -1)) / SUM([electricity_generation])
```
3. Calculated field `Solar growth, 3-year mean`:
```
WINDOW_AVG([Solar growth], -2, 0)
```
4. `year` to Columns, `Solar growth, 3-year mean` to Rows, `entity` to Colour. Right-click the Rows pill > Edit Table Calculation > Specific Dimensions: tick `year` only, for the nested `Solar growth` as well. The calculation must restart for every entity.
5. Reference band (Analytics > Reference Band > Table): from constant 0.5 to constant 1.3, light grey, label "Fastest sustained national growth in the literature (0.8, range 0.5 to 1.3)". This is benchmark B07.
6. Reference line: constant 1.4, black, dashed, label "Exceeded in half of the 1.5 C scenarios". This is benchmark B04.
7. Colours: World black and thick, China orange, European Union (27) blue, Netherlands light blue.
8. Axis title: "Solar generation added per year, as percent of all electricity generated (3-year mean)".

Check, three-year mean:

| Entity | 2015 | 2020 | 2025 |
|---|---|---|---|
| World | 0.22 | 0.51 | 1.55 |
| China | 0.21 | 0.64 | 2.45 |
| European Union (27) | 0.35 | 0.45 | 1.90 |
| Netherlands | 0.29 | 1.78 | 3.07 |

The single-year value for the world in 2025 is 2.00. The columns `solar_growth_pct_of_supply` and `solar_growth_3yr_mean` in the file hold the same numbers; if yours differ, the table calculation is not restarting per entity or the first years are filtered out before the calculation (use a table-calculation filter or hide the years instead).

### Sheet 2b `Countries above the ceiling`: the strongest chart for the theme
Source `Ceilings`.

1. Filter `technology`: solar. Filter `benchmark_id`: B07 and B08. Filter `year`: 2005 to 2024. Leave 2025 out: only 60 of the 71 countries have data for that year.
2. `year` to Columns, `countries_at_or_above` (Sum) to Rows, `benchmark_id` to Colour. Mark type Line, or Area for B07 with a line for B08.
3. Alias the legend: B07 "at or above 0.8 (the ceiling in earlier studies)", B08 "at or above 2.3 (the fastest country until then)".
4. Duplicate the sheet as `Countries above the ceiling, wind`: `technology` wind, `benchmark_id` B06 (threshold 1.1). Place both on the dashboard with the same vertical axis range (0 to 35).

Check:

| Year | Solar, 0.8 or more | Solar, 2.3 or more | Wind, 1.1 or more |
|---|---|---|---|
| 2015 | 3 | 0 | 10 |
| 2020 | 11 | 0 | 13 |
| 2024 | 31 | 13 | 15 |

Solar counts are out of 71 countries, wind out of 70.

### Sheet 2c `Solar share to 2030`: the trend against the projections
Source `Growth`.

1. Filter `entity`: World. `year` to Columns, `solar_share_elec` (Average) to Rows.
2. Calculated fields:
```
// Latest year
{ FIXED [entity] : MAX([year]) }
// Share latest
{ FIXED [entity] : MAX(IF [year] = [Latest year] THEN [solar_share_elec] END) }
// Share gain 3yr
{ FIXED [entity] : MAX(IF [year] = [Latest year] THEN [solar_share_gain_3yr_mean] END) }
// Share in 2030 on trend
[Share latest] + (2030 - [Latest year]) * [Share gain 3yr]
```
3. Extend the axis to 2030 (Edit Axis > Fixed, 2010 to 2031). Add the 2030 point as an annotation (right-click > Annotate > Point) or as a reference line with value `Share in 2030 on trend`.
4. Reference band at 2030: 10.6 to 14.8 with a line at 12.3, label "Median projection for 2030 (B14)". Reference line: 23.3, label "Median of 1.5 C pathways (B18)".

Check: world solar share 8.7% in 2025; gain of 1.38 points a year over three years; 15.6% in 2030 on that trend.

## Scene 3. The slow clocks: wind, hydrogen, carbon capture

### Sheet 3a `Wind growth`
Duplicate sheet 2a and replace solar by wind in both calculated fields (`wind_electricity`). Reference band 0.6 to 1.7 around 1.1 (B06); reference line 1.3 (B03).

Check, three-year mean in 2025: World 0.66, China 1.24, European Union (27) 0.70, Netherlands 3.34.

### Sheet 3b `EU wind, on land and at sea`
Source `Timeline`.

1. Filter `series_id`: EU_ONSHORE_WIND_GW and EU_OFFSHORE_WIND_GW. Filter `scenario`: actual.
2. `year` to Columns, `value` (Sum) to Rows, `series_id` to Colour (onshore grey, offshore orange). Mark type Bar gives the yearly stock; for the additions use a table calculation: right-click `SUM(value)` > Quick Table Calculation > Difference, computed along `year`.
3. Second view for offshore only: remove the `scenario` filter for EU_OFFSHORE_WIND_GW so that the targets appear (86 GW for 2030, 259 GW for 2040); put `scenario` on Shape or Colour. Add a constant reference line at 60 with label "EU strategy of 2020: at least 60 GW by 2030".

Check: onshore 172.7 GW (2021) to 210.5 GW (2024), which is 12.6 GW a year; offshore 15.1 GW to 20.7 GW, which is 1.8 GW a year.

### Sheet 3c `Hydrogen and carbon capture: the scale break`
Source `Clocks` (from the first guide). Filter `clock_id`: C10, C11, C16, C20, C22.

1. `short_label` to Rows. `latest_value` and `target_value` to Columns as two bars (Measure Values with Measure Names on Colour), or one bar for `target_value` in light grey with `latest_value` on top in orange.
2. The two differ by a factor of twenty to more than a hundred, so do not use a broken axis. Use one row per clock with an independent axis (right-click the axis > Edit Axis > Independent axis ranges for each row), and print both numbers as labels.
3. Calculated field `Share of target reached`: `SUM([latest_value]) / SUM([target_value])`, formatted as percentage, on Label.

Check: EU electrolysers 0.49 GW at the end of 2025 against 40 GW (1.2%); at the end of 2024 it was 0.308 GW against 6 GW (5%); world CO2 capture 50 Mt against 1,024 Mt (5%); EU CO2 storage 0.425 Mt against 50 Mt.

## Scene 4. Waiting time

### Sheet 4a `Lead times`: the ladder
Source `Lead times`.

1. The file has one row per end of a range. Calculated field `Item (short)`:
```
TRIM(REPLACE(REPLACE(REPLACE(REPLACE([item], "(low end)", ""), "(high end)", ""), "(median)", ""), "(average)", ""))
```
2. `Item (short)` and `where` to Rows. `value_years` to Columns twice: once as MIN, once as MAX. Dual axis, synchronised. First marks card: Gantt Bar starting at `MIN(value_years)` with Size `MAX([value_years]) - MIN([value_years])`. Second marks card: Circle at `MAX(value_years)`.
3. Sort `Item (short)` by `MAX(value_years)` ascending. Colour by `kind` (official source blue, academic orange).
4. Filter out `interconnection request to commercial operation in the United States`: it is a series over time and gets its own sheet.

Check: wind and solar projects 1 to 5 years; new grid infrastructure 5 to 15 years; European transmission investments 14.1 years on average; mines 16 years; construction of a large battery in the Netherlands 0.5 to 2 years.

### Sheet 4b `Waiting for a connection in the United States`
Source `Timeline`, `series_id` US_INTERCONNECTION_WAIT_MONTHS. `year` to Columns, `value` to Rows, mark type Line with Path set to Step. Label every point.

Check: 22 months (2008), 36 (2015), 55 (2024), 61 (2025).

### Sheet 4c `The Dutch waiting list`
Source `Timeline`.

1. Filter `series_id`: NL_GRID_WAITLIST_OFFTAKE_REQUESTS and NL_GRID_WAITLIST_FEEDIN_REQUESTS. `date` (exact date, continuous) to Columns, `value` to Rows, `series_id` to Colour.
2. Second axis or second sheet with NL_GRID_WAITLIST_OFFTAKE_MW and NL_GRID_WAITLIST_FEEDIN_MW.
3. Small chart next to it: NL_SMALL_CONNECTION_WEEKS as bars.

Check, offtake: 14,044 requests on 1 September 2025; 15,154 at the end of 2025; 15,498 on 30 June 2026 (9,131, 9,305 and 9,986 MW). Connection time: 33, 39, 43 and 44 weeks for 2022 to 2025.

The 2024 point (9,396 requests on 1 April 2024) has low confidence: the audit log explains why. Either exclude it with a filter on `date` or mark it with an open circle and a note.

### Sheet 4d `Cost of congestion`
Source `Timeline`, `series_id` EU_CONGESTION_COST_EUR_BN: two bars, EUR 4.0 billion (2023) and 4.3 billion (2024).

## Scene 5. The Netherlands, 2010 to 2040

One dashboard with small charts on a shared time axis from 2010 to 2040. All from `Timeline` with `perspective` NL, one sheet per series, `year` on Columns with a fixed axis 2010 to 2041, `value` on Rows, `scenario` on Colour or Shape (actual filled, target as a black tick, forecast and scenario open).

| Sheet | `series_id` | Check |
|---|---|---|
| Renewable share | NL_RENEWABLE_SHARE_PCT | 3.9% (2010), 22.9% (2025), target 39% (2030) |
| Offshore wind | NL_OFFSHORE_WIND_GW | 4.7 GW (2024); 21 GW was the target for 2030 and is the forecast for 2040 |
| Batteries | NL_BATTERY_POWER_GW | 1.3 GW (2025), 8.7 (2030), 15.8 (2035), 28 (2040) |
| Large batteries | NL_LARGE_BATTERY_SYSTEMS and NL_LARGE_BATTERY_POWER_GW | 84 systems and 0.35 GW (2024); 286 systems and 0.75 GW (2025) |
| Dynamic contracts | NL_DYNAMIC_CONTRACT_SHARE_PCT | 5% (2024), 7% (2025), 8% (2026) |
| Emissions | NL_GHG_REDUCTION_PCT | 36% (2024 and 2025); 46 to 53% projected for 2030 against a target of 55% |
| Electrolysis | NL_ELECTROLYSIS_AMBITION_GW | 3 GW as target for 2030 and again for 2035; 1.2 GW expected for 2030 |

### Sheet 5b `What the clock said`: the clock's own history
Source `Clock history`, filter `geography` Netherlands.

1. `estimate_year` to Columns, `first_year_at_target` to Rows, mark type Line with circles. Reference line at 2030 (the target year).
2. Fix the vertical axis from 2025 to 2110 and reverse it if you want "later" to read downwards; label the first and last points and the minimum.
3. Tooltip: "Read in <estimate_year>, with a share of <share_pct>% and a pace of <pace_3yr_points_per_year> points a year, the target was reached in <first_year_at_target>."
4. Duplicate for the EU.

Check, Netherlands: 2107 (read in 2017), 2031 (read in 2020), 2041 (read in 2023), 2032 (read in 2025). EU: 2090 (read in 2017), 2037 (2020), 2039 (2025).

This sheet carries the main caveat of the whole entry: a clock is a reading of the recent pace, and it moves when the pace moves. Put it last and say so.

## Before publishing

- Run through every check table above with the workbook open.
- Every chart has a title, a one-line summary, and a caption with the source (`publisher` and `source_id` are in `Timeline`; citations in `Benchmarks`).
- State once, near the top, that arrival years continue the recent pace and are not forecasts.
- Publish to Tableau Public as a native workbook with downloads enabled, as the storyboard's contest facts require.

These values hold for the data as committed on 25 December 2026. After a change in `data/raw`, rerun `python3 analysis/build_public_datasets.py` and reread the check tables from the files.
