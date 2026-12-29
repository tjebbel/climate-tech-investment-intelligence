# Build guide for scene 1: what time is it?

This guide builds the first screen of the Iron Viz entry in Tableau Desktop or Tableau Public: one row per clock, a tick at the target year, a dot at the year the target is reached, and a detail chart that opens when a clock is clicked. It uses two files from `data/processed` and no data preparation outside Tableau.

Menu names are those of recent Tableau versions and may differ slightly in yours. The guide was written from the data files, not tested in Tableau: section 7 lists the values your workbook must show, so that you can check it.

## 1. Connect the data

1. Connect > Text file > `data/processed/transition_clocks_public.csv`. Name the data source `Clocks`.
2. In the data grid, check the types: `target_year` whole number; every `arrival_year_...` and `years_late_...` field number (decimal); `reached_date` and `target_date` date; the rest string.
3. Data > New Data Source > Text file > `data/processed/clock_paths_public.csv`. Name it `Paths`. Check: `year` and `target_year` whole number, `value` and `target_value` number (decimal).
4. In both sources, right-click `target_year` (and `year` in `Paths`) > Convert to Dimension, then Convert to Continuous. Right-click > Default Properties > Number Format > Custom > `0`, so that years show as 2030 and not 2,030.

Expected: `Clocks` has 22 rows, `Paths` has 712 rows.

## 2. Parameter and calculated fields (data source `Clocks`)

Create one parameter:

| Name | Data type | Allowable values | Current value |
|---|---|---|---|
| `Growth shape` | String | List: `Straight line`, `Compound` | `Straight line` |

Right-click the parameter > Show Parameter.

Create these calculated fields. The fallback fields `arrival_year_latest` and `arrival_year_earliest` cover the clocks whose year comes from another source or that are already reached.

`Arrival year`
```
IF [Growth shape] = "Compound"
THEN IFNULL([arrival_year_compound], [arrival_year_earliest])
ELSE IFNULL([arrival_year_straight_line], [arrival_year_latest])
END
```

`Years late`
```
IF [Growth shape] = "Compound"
THEN IFNULL([years_late_compound], [years_late_earliest])
ELSE IFNULL([years_late_straight_line], [years_late_latest])
END
```

`Status (live)` (the thresholds are those of the repository: half a year and five years)
```
IF ISNULL([Years late]) THEN "No pace known"
ELSEIF [Years late] <= 0.5 THEN "On time or early"
ELSEIF [Years late] <= 5 THEN "Late"
ELSE "Very late"
END
```

`Arrival year (shown)` (keeps the axis readable; five clocks arrive after 2047 on a straight line)
```
MIN([Arrival year], 2048)
```

`Bar length`
```
[Arrival year (shown)] - [target_year]
```

`Arrival label`
```
IF ISNULL([Arrival year]) THEN "no recent pace known"
ELSEIF [Arrival year] > 2100 THEN "after 2100"
ELSEIF [Arrival year] > 2047 THEN STR(INT([Arrival year]))
ELSE ""
END
```

## 3. Sheet `Clocks`: the overview

1. New worksheet, name it `Clocks`. Use data source `Clocks`.
2. Drag `short_label` to Rows.
3. Drag `target_year` to Columns. It must be a green (continuous) pill without aggregation.
4. Marks card: change Automatic to Gantt Bar. Drag `Bar length` to Size. Right-click the pill on Size > Measure > Average. Set the colour to a light grey and make the bar thin with the Size slider.
5. Drag `Arrival label` to Label on the same marks card. This shows "no recent pace known" on the two clocks without a pace.
6. Drag `Arrival year (shown)` to Columns, to the right of `target_year`. Right-click the pill > Measure > Average. Right-click it again > Dual Axis. Right-click the top axis > Synchronize Axis, then untick Show Header.
7. On the marks card of `AVG(Arrival year (shown))`: mark type Circle. Drag `Status (live)` to Colour. Drag `Arrival label` to Label, aligned right of the mark.
8. Colours (Colour > Edit Colours): `On time or early` blue `#1F5FA8`, `Late` light orange `#E8A77C`, `Very late` dark orange `#C1510F`, `No pace known` grey `#8A8A8A`. Blue against orange stays readable for colour-blind viewers; do not use red and green.
9. Target tick: Analytics pane > drag Reference Line onto the view > Cell. Value: `target_year`, Label: None, Line: black, thick. This draws a short vertical tick in every row at the target year.
10. Sort: right-click `short_label` on Rows > Sort > Field > `Arrival year`, Ascending, Aggregation Average. The two clocks without an arrival year go to the bottom.
11. Axis: right-click the bottom axis > Edit Axis > Fixed, start 2023, end 2050; Major tick marks every 5, starting at 2025; title empty.
12. Filters: drag `perspective` and `market_segment` to Filters, select all, then Show Filter for both.
13. Tooltip of the circle marks (Tooltip > edit). Add `indicator`, `latest_value`, `unit`, `target_value`, `required_pace_per_year`, `recent_pace_per_year`, `story_note` and `external_note` to Detail first, then write:

```
<indicator>
Now: <latest_value> <unit>. Target: <target_value> <unit> by <target_year>.
Needed per year: <required_pace_per_year>. Recent pace: <recent_pace_per_year>.
At this pace the target is reached in <AVG(Arrival year)> (<Growth shape>).
<story_note>
<external_note>
```

## 4. Sheet `Path`: one clock year by year

1. New worksheet, name it `Path`. Use data source `Paths`.
2. Drag `year` to Columns (continuous dimension) and `value` to Rows (Sum).
3. Drag `path` to Colour and to Detail. Colours: `needed` black, `straight line` orange `#C1510F`, `compound` blue `#1F5FA8`. On Path (marks card), make `needed` dashed if your version allows a line pattern per colour; otherwise leave it solid and black.
4. Drag `clock_id` to Filters and select `C01` for now. The dashboard action in section 5 will drive this filter.
5. Target line: Analytics > Reference Line > Table, value `target_value` (Average), label "Target", grey.
6. Target year: drag `target_year` to Detail; Analytics > Reference Line > Table on the `year` axis, value `target_year` (Average), dotted.
7. Title: `<short_label>`, with `<unit>` as axis title (drag `short_label` and `unit` to Detail to use them).

Each path stops when it reaches the target or in 2045, whichever comes first. A clock with only a `needed` path has no measured pace.

## 5. Dashboard

1. New dashboard, size Automatic or a fixed desktop size (1400 x 900 works for this layout).
2. Place `Clocks` on the left (about two thirds of the width) and `Path` on the right. Put the `Growth shape` parameter above `Clocks`.
3. Dashboard > Actions > Add Action > Filter. Source sheet `Clocks`, run on Select. Target sheet `Path`. Clearing the selection will: Exclude all values. Target filters > Selected fields > Add: source field `clock_id` (data source `Clocks`), target field `clock_id` (data source `Paths`).
4. Add a text box next to `Path`: "Click a clock to see its path." It stays visible while `Path` is empty.
5. Add the sources line under the dashboard. `source_ids` in `Clocks` gives the register numbers per clock; `data/raw/source_register.csv` gives publisher, title and link.

## 6. Text that must be on the screen

A clock continues the recent pace; it is not a forecast. Say so on the dashboard, in one line under the title, for example: "Each clock asks one question: if the latest pace continues, when is the target reached?"

Five clocks need their own note, in the tooltip or as an annotation:

| Clock | Note |
|---|---|
| Germany: smart meters 50% | The 50% is a Commission proposal of July 2026, not law; it counts final customers, the German figure counts metering points; member states below 30% would get an extension |
| EU: emissions -55% | The EEA projects 54% by 2030 if all additional planned measures are carried out |
| Netherlands: batteries 110 GWh | Counts batteries above 1 MWh. Growth of 154% in 2025 started from a very small base, so the compound year is a lower bound |
| World: CO2 capture 1,024 Mt | A milestone in the IEA's net zero scenario, not a pledge |
| World: electrolysers 350 GW and EU: electrolysers 40 GW | The straight-line year is far beyond 2100 because growth starts from a very small base |

## 7. Check your workbook against these values

With `Growth shape` on `Straight line`:

| Status | Clocks |
|---|---|
| On time or early | 3 |
| Late | 4 |
| Very late | 14 |
| No pace known | 1 |

With `Growth shape` on `Compound`:

| Status | Clocks |
|---|---|
| On time or early | 6 |
| Late | 7 |
| Very late | 8 |
| No pace known | 1 |

Eight clocks change status when you switch: World renewables 11,000 GW, World storage 1,500 GW, Africa renewables 300 GW, Netherlands emissions -55%, Netherlands batteries 110 GWh, World electrolysers 350 GW, EU electrolysers 40 GW and EU offshore wind 60 GW.

Spot checks (arrival year, straight line then compound):

| Clock | Target year | Straight line | Compound |
|---|---|---|---|
| China: wind and solar 1,200 GW | 2030 | 2024 (reached) | 2024 (reached) |
| World: renewables 11,000 GW | 2030 | 2034 | 2031 |
| World: storage 1,500 GW | 2030 | 2035 | 2029 |
| Netherlands: 39% renewable energy | 2030 | 2032 | 2032 |
| EU: emissions -55% | 2030 | 2036 | 2036 |
| Germany: smart meters 50% | 2030 | 2041 | 2041 |
| EU: offshore wind 60 GW | 2030 | 2046 | 2035 |
| EU: offshore renewables 86 GW | 2030 | 2060 | 2038 |
| World: CO2 capture 1,024 Mt | 2030 | 2462 (label: after 2100) | 2089 |

If a value differs, the usual causes are a field read as text (step 1.2), an aggregation other than Average on a clock-level field, or a filter left on.

These values hold for the data as updated on 29 December 2026 (22 public clocks). After a change in `data/raw`, rerun `python3 analysis/build_public_datasets.py` and reread the tables above from `transition_clocks_public.csv`.

## 8. Iron Viz criteria this scene covers

- Theme: every mark is a year; the question on screen is about time.
- Analysis in Tableau: the parameter, the calculated fields that react to it, the dual axis, the per-cell reference line and the cross-source filter action are all built in the workbook.
- Storytelling: the parameter switch is the first interaction and shows that the shape of growth decides whether the world is late.
