# Build guide for scenes 6 and 7

This guide continues `scenes_2_to_5_build_guide.md` and follows `iron_viz_storyboard.md`. The conventions of that guide hold here too: orange `#C1510F` for slow or late, blue `#1F5FA8` for fast or on time, black for targets, grey for context. Like the other guides, it was written from the data files and not tested in Tableau; menu names may differ slightly in your version.

Data sources to add (Data > New Data Source > Text file), both from `data/processed`:

| Name in Tableau | File | Rows |
|---|---|---|
| `Metrics` | market_metrics_public.csv | 311 |
| `Experts` | expert_outlooks_public.csv | 29 |

The clocks source of scene 1 (`transition_clocks_public.csv`) is used again in sheet 6a.

## Scene 6. Does the money follow?

Scene 6 is a single year, not a time series. For the contest theme it is the weakest scene; keep it small or leave it out of the contest version.

### Sheet 6a `Needs covered`: EU investment against what is needed
Source `Metrics`.

1. Filter `metric_id`: MM358, MM359, MM360.
2. Calculated field `Short name`:
```
CASE [metric_id]
WHEN "MM358" THEN "All climate investment"
WHEN "MM359" THEN "Wind power"
WHEN "MM360" THEN "Electricity grids"
END
```
3. `Short name` to Rows, `SUM([metric_value])` to Columns, mark type Bar. Sort manually: All climate investment, Electricity grids, Wind power.
4. Fix the horizontal axis from 0 to 110. Reference line: constant 100, black, label "Needed each year to 2030".
5. Colour: Wind power orange, Electricity grids orange, All climate investment grey. Label the bars with the value and a percent sign.
6. Axis title: "Share of yearly investment needs covered in 2025 (percent)".
7. Add a text box beside the chart, not a bar: "Solar, battery storage and public charging are already above the level needed for 2030 (I4CE). The dataset holds no percentage for them."
8. Tooltip: `<metric_name>: <metric_value>%. <methodology_note> Source: <source_id>.`
9. Annotation on the wind bar (right-click the bar > Annotate > Mark): "Offshore wind clock: target 2030, arrival 2046 on a straight line, 2035 with compound growth." Read those years from clock C18 in the clocks source; do not type them from this guide.
10. Caption: "Source: I4CE, The State of Europe's Climate Investment, 2026 edition. The wind figure covers all wind power; the clock covers offshore wind only."

Check:

| Bar | Value |
|---|---|
| All climate investment | 61 |
| Electricity grids | 78 |
| Wind power | 25 |

Behind the 61%: EUR 534 billion invested (MM356) of EUR 878 billion needed (MM357). Put both in the subtitle.

Do not add the European Commission's EUR 660 billion (MM354) to this chart. It covers the energy sector alone; I4CE's EUR 878 billion also covers buildings, transport and cleantech manufacturing.

### Sheet 6b `Where the money goes`: world, 2026
Source `Metrics`.

1. Filter `metric_id`: MM362, MM363, MM364, MM365, MM366.
2. Calculated field `Fuel`:
```
CASE [metric_id]
WHEN "MM362" THEN "Solar power"
WHEN "MM363" THEN "Upstream oil and gas"
WHEN "MM364" THEN "Nuclear power"
WHEN "MM365" THEN "Low-emissions fuels"
WHEN "MM366" THEN "Coal supply"
END
```
3. `Fuel` to Rows, `SUM([metric_value])` to Columns, mark type Bar, sorted descending.
4. Colour: Solar power blue, Low-emissions fuels orange, the rest grey.
5. Axis title: "Investment in 2026, USD billion (2025 dollars)".
6. Annotation on the smallest bar: "Biofuels, biogases, hydrogen and hydrogen-based fuels." Do not mention carbon capture here: the IEA counts it separately (USD 5 billion in 2025, MM336).
7. Caption: "Source: IEA, World Energy Investment 2026. Figures for 2026 are the IEA's estimate for the year. Nuclear is 'above 80', low-emissions fuels 'around 30', coal 'about 180'."

Check:

| Bar | USD billion |
|---|---|
| Upstream oil and gas | 546 |
| Solar power | 365 |
| Coal supply | 180 |
| Nuclear power | 80 |
| Low-emissions fuels | 30 |

These five are not a full breakdown: grids (about 550) and battery storage (above 100) are in earlier rows of the same file, and the bars do not add up to the IEA's total of USD 3.4 trillion. Say so in the caption if you show a total.

## Scene 7. What the experts say (closing scene)

### Sheet 7a `Expert table`: all statements by question
Source `Experts`.

1. `question`, `body` and `statement` to Rows, in that order. Mark type Text; put `reference` on Text.
2. Right-click `question` > Sort > Manual, in the order of the story: When is the target reached?, How fast can it go?, How reliable are announcements?, How good were earlier expectations?, How long do projects take?, How long do transitions take?, Is the money following?, Where does the present course lead?
3. Calculated field `Read in full`:
```
IF [not_read_in_full] = "yes" THEN "abstract only" ELSE "" END
```
Add it to Rows after `body` and colour that text orange.
4. Add a URL action (Worksheet > Actions > Add Action > Go to URL), URL `<link>`, run on Menu, name "Open the source".
5. Add `question` as a filter shown as a single-value list, so that a viewer reads one question at a time.

Check, rows per question:

| Question | Rows |
|---|---|
| When is the target reached? | 9 |
| How reliable are announcements? | 4 |
| How good were earlier expectations? | 3 |
| How long do transitions take? | 3 |
| Is the money following? | 3 |
| Where does the present course lead? | 3 |
| How fast can it go? | 2 |
| How long do projects take? | 2 |
| Total | 29 |

Eight rows are marked "abstract only".

### Sheet 7b `Expert against clock`: the statements that have a clock
Source `Experts`.

1. Filter `compare_clock_id`: exclude Null. Thirteen rows remain.
2. `clock_label` and `body` to Rows. `clock_target_year`, `clock_arrival_straight_line` and `clock_arrival_compound` as Measure Values on Text (aggregation MIN, number format `0`), with `statement` after them.
3. Calculated field `Arrival (shown)`, so that arrivals centuries away do not print as a precise year:
```
IF MIN([clock_arrival_straight_line]) > 2100 THEN "after 2100"
ELSE STR(MIN([clock_arrival_straight_line])) END
```
Use it in place of the straight-line column.
4. Colour the rows by `clock_status` with the colours of scene 1.

Check, the pairings the storyboard names:

| Expert | Says | Clock | Target | Straight line | Compound |
|---|---|---|---|---|---|
| International Energy Agency (X01) | tripling reached around 2032 | C01 | 2030 | 2034 | 2031 |
| European Environment Agency (X06) | 54% by 2030 | C23 | 2030 | 2036 | none |
| Odenweller and Ueckerdt (X09) | 7% delivered on time | C16 | 2030 | after 2100 | 2032 |
| Kazlou et al. (X11) | 88% of plans failed | C22 | 2030 | after 2100 | 2089 |

Two clocks in this sheet have no arrival year at all (C15 and C20); show a dash, not zero.

### Closing text
End the dashboard with the caution from the storyboard: models expected solar costs to fall 2.6% a year and 15% happened, so a clock that continues the recent pace can be too slow as well. State beside the table that the statements are paraphrased, not quoted.

## Before publishing

- Run through every check table above with the workbook open.
- These values hold for the data as committed on 25 December 2026. After a change in `data/raw`, rerun `python3 analysis/build_public_datasets.py` and reread the check tables from the files.
