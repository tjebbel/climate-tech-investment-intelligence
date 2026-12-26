# Build guide for the first release: three dashboards

This is the short route. It uses parts of the longer guides and says exactly which. It was written from the data files and not tested in Tableau; menu names may differ slightly.

Work in this order and save after each sheet. Check the numbers of a sheet before you start the next one.

## Connect
Text files from `data/processed`:

| Name | File | Rows | Used in |
|---|---|---|---|
| `Clocks` | transition_clocks_public.csv | 22 | A, C |
| `Growth` | electricity_growth_public.csv | 462 | B |
| `Ceilings` | growth_ceiling_counts_public.csv | 189 | B |
| `Clock history` | clock_history_public.csv | 26 | C |
| `Lead times` | lead_times_public.csv | 21 | C |

## Dashboard A. What time is it?
1. Follow sections 1 to 3 of `clocks_build_guide.md`. Skip `Paths`, section 4 and the filter action: they are not needed for this release.
2. Add a filter on `clock_id`: C01, C02, C05, C09, C10, C18, C22. Leave out the filters on perspective and segment.
3. Title: "Most targets for 2030 arrive late".
4. Line under the title: "Seven of the 22 clocks in the dataset, one of them on time. If the latest pace continues, when is the target reached? Not a forecast."
5. Show the parameter `Growth shape` beside the title.

Check, number of clocks per status:

| Status | Straight line | Compound |
|---|---|---|
| On time or early | 1 | 3 |
| Late | 2 | 1 |
| Very late | 4 | 3 |

Check, arrival year:

| Clock | Straight line | Compound |
|---|---|---|
| India: non-fossil 500 GW | 2030 | 2028 |
| World: renewables 11,000 GW | 2034 | 2031 |
| World: storage 1,500 GW | 2035 | 2029 |
| EU: 42.5% renewable energy | 2041 | 2041 |
| EU: offshore wind 60 GW | 2046 | 2035 |
| EU: electrolysers 40 GW | after 2100 | 2036 |
| World: CO2 capture 1,024 Mt | after 2100 | 2089 |

The EU renewable share has no compound estimate, so it does not move with the switch.

## Dashboard B. Fast and slow
1. Sheet 2b of `scenes_2_to_5_build_guide.md`: countries at or above the ceiling, solar and wind side by side, both axes from 0 to 35.
2. Sheet 2a of the same guide: solar growth of the world, China, the EU and the Netherlands, with the band of 0.5 to 1.3.
3. Title: "Solar broke through its ceiling, wind did not".

Check: solar at 0.8 or more is 3 (2015), 11 (2020) and 31 (2024) of 71 countries; wind at 1.1 or more is 10, 13 and 15 of 70. World solar growth, three-year mean: 1.55 in 2025.

## Dashboard C. The Netherlands waits
1. Sheet 5b of `scenes_2_to_5_build_guide.md`: the history of the Dutch clock. Check: 2107 (read in 2017), 2031 (2020), 2041 (2023), 2032 (2025).
2. Add an annotation at the last point: "The clock says 2032. PBL projects 34% in 2030 (31 to 37%) and gives the 39% a chance below 5%." The clock and the projection agree: at the recent pace the share is about 35% at the end of 2030.
3. Sheet 4a of the same guide: lead times. Keep only wind and solar projects (1 to 5 years), new grid infrastructure (5 to 15 years) and the delivery of a high-voltage transformer in the Netherlands (3 to 5 years).
4. Three large numbers as text: 15,498 requests on the Dutch waiting list for offtake on 30 June 2026; 2,656 new in the first half of 2026; 1,699 honoured. Add in small type: "Another 613 left the list for other reasons."
5. Title: "In the Netherlands the queue for the grid grows".

## One story or three tabs
Make a Tableau story with the three dashboards in this order, or one long dashboard. Close with one line: "A clock reads the recent pace. When the pace changes, the clock moves."

## Before publishing
- Look up all figures in `data/raw/headline_checks.csv` in their sources and fill in the result. The column `where_to_look` says where.
- Caption on every dashboard: publishers of the figures and "Data: github.com/tjebbel/climate-tech-investment-intelligence".
- Read the dashboard aloud once. Remove every sentence that you cannot explain without notes.
