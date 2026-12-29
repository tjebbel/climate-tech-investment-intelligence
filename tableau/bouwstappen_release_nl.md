# Bouwstappen release (Nederlandse Tableau), dashboards A, B en C

Aanvulling op `release_build_guide.md`, in de Nederlandse menunamen en met het palet van de solar-and-storage-reeks.
Kleuren: Teal 1F9E89 (op tijd, goed), Lichtmagenta E3A0BE (laat), Magenta C4457A (zeer laat, slecht), Oranje E39A2D (Nederland),
Batterijblauw 4A5FC1, Lichtblauw 9AA5E0, Warmgrijs A8A29E, Lichtgrijs D6D3D1, Middengrijs 78716C, Donkergrijs 44403C.
Elk dashboard: vast formaat 1400 x 900, bronregel onderaan in Middengrijs 78716C: uitgevers · Data: github.com/tjebbel/climate-tech-investment-intelligence.

## Gegevensbronnen
Verbinden > Tekstbestand, uit `data/processed`: `Clocks` (transition_clocks_public), `Growth` (electricity_growth_public),
`Ceilings` (growth_ceiling_counts_public), `Clock history` (clock_history_public), `Lead times` (lead_times_public),
`Metrics` (market_metrics_public, voor de KPI-tegels van C). Jaarvelden: Converteren naar dimensie, daarna doorlopend, getalnotatie `0`.

## A. What time is it?
Zie de stappen in het gesprek van 27 december (werkblad `Clocks` uit `clocks_build_guide.md` secties 1 tot 3, filter op C01, C02, C05, C09, C10, C18, C22).
- Titel: **Most targets for 2030 arrive late**
- Ondertitel: *Seven of the 22 clocks in the dataset, one of them on time. If the latest pace continues, when is the target reached? Not a forecast.*
- Kleuren status: On time or early Teal 1F9E89, Late Lichtmagenta E3A0BE, Very late Magenta C4457A, No pace known Lichtgrijs D6D3D1; balk Lichtgrijs D6D3D1, doeljaar-streepje Donkergrijs 44403C.
- Controle straight line / compound: op tijd 1 / 3, laat 2 / 2, zeer laat 4 / 2.

## B. Fast and slow
**Dashboardtitel:** Solar broke through its ceiling, wind did not
**Ondertitel:** Growth ceilings from the literature against what 71 countries built · Our World in Data, paper L06

1. Werkblad `Countries above the ceiling` (`Ceilings`). Filters: `technology` = solar, `benchmark_id` = B07 en B08, `year` 2005 tot 2024.
   `year` op Kolommen, SOM(`countries_at_or_above`) op Rijen, `benchmark_id` op Kleur. Markering Lijn.
   Aliassen: B07 "at or above 0.8 (the ceiling in earlier studies)", B08 "at or above 2.3 (the fastest country until then)".
   Kleur: B07 Teal 1F9E89 (dik), B08 Middengrijs 78716C. As vast 0 tot 35. Label aan het eind van de lijn.
   - Titel: Solar: from 3 countries to 31
   - Ondertitel: Countries growing solar at or above the ceiling, out of 71 with at least 30 TWh of generation
2. Dupliceren als `Countries above the ceiling, wind`: `technology` = wind, `benchmark_id` = B06. Kleur Teal 1F9E89, zelfde as 0 tot 35.
   - Titel: Wind: from 10 countries to 15
   - Ondertitel: Countries growing wind at or above 1.1% of generation a year, out of 70
   Plaats beide naast elkaar (zelfde hoogte), zodat het verschil in één oogopslag zichtbaar is.
3. Werkblad `Solar growth` (`Growth`). Filters: `entity` = World, China, European Union (27), Netherlands; `year` 2010 tot 2025.
   Rekenvelden `Solar growth` en `Solar growth, 3-year mean` zoals in `scenes_2_to_5_build_guide.md` 2a.
   Rechtsklik op het Rijen-veld > Tabelberekening bewerken > Specifieke dimensies: alleen `year` (ook voor het geneste veld).
   Referentieband Tabel, constante 0,5 tot 1,3, Lichtgrijs D6D3D1, label "Fastest sustained national growth in the literature".
   Kleur: World Donkergrijs 44403C (dik), China Batterijblauw 4A5FC1, European Union (27) Lichtblauw 9AA5E0, Netherlands Oranje E39A2D.
   - Titel: The world now adds solar faster than the ceiling
   - Ondertitel: Solar added per year as % of all electricity, 3-year mean · grey band: 0.5 to 1.3 from the literature
4. Controle: solar B07 3 / 11 / 31 (2015 / 2020 / 2024), B08 0 / 0 / 13, wind B06 10 / 13 / 15. Driejaarsgemiddelde 2025: World 1.55, China 2.45, EU 1.90, Netherlands 3.07.

## C. The Netherlands waits
**Dashboardtitel:** In the Netherlands the queue for the grid grows
**Ondertitel:** What the Dutch clock for 39% renewable energy in 2030 said each year, and how long projects and grids take

1. Werkblad `What the clock said` (`Clock history`). Filter `geography` = Netherlands.
   `estimate_year` op Kolommen, SOM(`first_year_at_target`) op Rijen, Lijn met cirkels, Oranje E39A2D.
   Referentielijn constante 2030, Donkergrijs 44403C, label "target year". As vast 2025 tot 2110. Labels: eerste, laatste en minimum.
   Annotatie bij het laatste punt: "The clock says 2032. PBL projects 34% in 2030 (31 to 37%) and gives the 39% a chance below 5%."
   - Titel: The Dutch clock moved from 2107 to 2032
   - Ondertitel: Year in which 39% is reached at the pace of the three years before each reading
2. Werkblad `Lead times` (`Lead times`). Rekenveld `Item (short)` zoals in 4a. Filter `Item (short)` op:
   wind and solar projects; new grid infrastructure, planning to completion; delivery of a high-voltage transformer.
   Rijen `Item (short)`, Kolommen MIN(`value_years`) en MAX(`value_years`), Dubbele as, gesynchroniseerd.
   Eerste markeringskaart Gantt-balk, Grootte `MAX([value_years]) - MIN([value_years])`; tweede Cirkel.
   Rekenveld `Lead colour`: `IF CONTAINS([Item (short)], "grid") THEN "Grid" ELSEIF CONTAINS([Item (short)], "transformer") THEN "Transformer" ELSE "Projects" END`
   op Kleur: Projects Teal 1F9E89, Grid Magenta C4457A, Transformer Middengrijs 78716C. As 0 tot 16.
   - Titel: Panels in one to five years, the grid in five to fifteen
   - Ondertitel: How long it takes, from planning to completion · IEA and Dutch sources
3. KPI-tegels (automatisch, geen getypte getallen): werkblad `Queue` (`Metrics`). Filter `metric_id` = MM310, MM338, MM339.
   `metric_name` op Kolommen (handmatig sorteren MM310, MM338, MM339), Tekst: SOM(`metric_value`) met getalnotatie duizendtallen, groot en vet, Donkergrijs 44403C.
   Aliassen: MM310 "Waiting on 30 June 2026", MM338 "Joined in the first half of 2026", MM339 "Honoured in the first half of 2026".
   - Titel: The Dutch waiting list for offtake
   - Ondertitel: Requests to take power from the regional grids · Landelijk Actieprogramma Netcongestie, autumn 2026
4. Controle: 2107 (2017), 2031 (2020), 2041 (2023), 2032 (2024 en 2025); 15,498 / 2,656 / 1,699; projecten 1 tot 5 jaar, net 5 tot 15, transformator 3 tot 5.

## Verhaal
Story met A, B, C in die volgorde (of drie tabbladen). Slotregel op C: "A clock reads the recent pace. When the pace changes, the clock moves."
Vóór publicatie: `data/raw/headline_checks.csv` nalopen (op 26 december 0 van 29 met de hand gecontroleerd).
