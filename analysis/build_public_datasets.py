#!/usr/bin/env python3
"""Build the public datasets for Tableau from the raw files.

Usage (from the repository root):
    python3 analysis/build_public_datasets.py
    python3 analysis/build_public_datasets.py --repo PATH

Reads data/raw/*.csv and research/segment_notes.csv, keeps only rows whose source is marked
publicly_publishable = yes, and writes to data/processed:
    market_metrics_public.csv        public metrics with their source
    timeline_public.csv              every time series in long form (one row per series, place and date)
    electricity_growth_public.csv    yearly solar and wind growth per region (from Our World in Data)
    transition_clocks_public.csv     time-to-target calculations
    academic_benchmarks_public.csv   benchmarks from the literature with their citation
    benchmark_comparison_public.csv  our figures set against those benchmarks
    segment_coverage_public.csv      what exists per segment and perspective
    country_growth_public.csv        yearly solar and wind growth for every country with at least 30 TWh
    growth_ceiling_counts_public.csv how many of those countries are above each growth ceiling from the literature
    share_milestones_public.csv      the year each place reached 1, 5, 10 and 20 percent solar or wind
    milestone_cohorts_public.csv     how fast early and late adopters went from 1 to 5 percent
    clock_sensitivity_public.csv     the renewable-share clocks under different pace windows
    clock_history_public.csv         what those clocks would have said in each earlier year
    method_backtest_public.csv       the clock calculation repeated on past solar and wind data, one row per case
    method_backtest_summary_public.csv how far off it was, also with other settings
    lead_times_public.csv            how long projects take, from official sources and the literature
    clock_paths_public.csv           each clock year by year: the pace needed and the recent pace continued
    story_facts_public.csv           headline numbers for the dashboards, each traced to its file
    nl/, eu/, global/                metrics.csv, timeline.csv, clocks.csv and README.md per perspective
Every number in these files is computed here from the raw files. Needs pandas and numpy.
"""
import argparse
import datetime as dt
import math
from pathlib import Path

import numpy as np
import pandas as pd

SIX = ["Energy storage", "Grid flexibility", "Low-carbon industry", "Renewable generation", "Energy software", "Carbon management"]
SUPPORT = ["Heat and electrification", "Investment and finance", "System context"]
PERSPECTIVES = [("nl", "NL", "Netherlands"), ("eu", "EU", "European Union"), ("global", "Global", "Global and other regions")]
OWID_PERSPECTIVE = {"Netherlands": "NL", "European Union (27)": "EU", "Europe": "EU", "Germany": "EU"}
OWID_SOURCE = "SRC075"
# Targets that belong on the Eurostat series, which is kept in its own raw file.
TARGET_LINKS = {"MM056": "EU_RENEWABLE_SHARE_PCT", "MM122": "NL_RENEWABLE_SHARE_PCT"}
# Series built from the Eurostat wind capacity file: (geo, technology) -> series_id.
WIND_SERIES = {("EU27_2020", "offshore"): "EU_OFFSHORE_WIND_GW", ("EU27_2020", "onshore"): "EU_ONSHORE_WIND_GW",
               ("NL", "offshore"): "NL_OFFSHORE_WIND_GW", ("NL", "onshore"): "NL_ONSHORE_WIND_GW"}
OWID_INDICATORS = {
    "solar_share_elec": ("Solar share of electricity generation", "percent"),
    "wind_share_elec": ("Wind share of electricity generation", "percent"),
    "renewables_share_elec": ("Renewables share of electricity generation", "percent"),
    "fossil_share_elec": ("Fossil share of electricity generation", "percent"),
    "solar_growth_pct_of_supply": ("Solar growth, percent of generation added per year", "percent of generation per year"),
    "wind_growth_pct_of_supply": ("Wind growth, percent of generation added per year", "percent of generation per year"),
}
METRIC_KEYS = ["latest_metric_id", "previous_metric_id", "flow_metric_id", "growth_metric_id", "target_metric_id",
               "proj_a_low_id", "proj_a_high_id", "proj_b_low_id", "proj_b_high_id"]
ON_TIME_TOLERANCE = 0.5   # years after the target date that still count as on time
LATE_LIMIT = 5.0          # more than this many years late counts as very late
LAST_DATE_YEAR = 2100     # arrival dates beyond this year are left blank
# Benchmarks from the literature that act as growth ceilings (see academic_benchmarks.csv).
CEILINGS = {"solar": ["B02", "B07", "B04", "B08", "B05"], "wind": ["B01", "B06", "B03", "B09"]}
MILESTONES = (1, 5, 10, 20)           # shares of electricity generation, percent
SENSITIVITY_WINDOWS = (1, 3, 5, 10)   # years used to measure the recent pace of a share
BACKTEST = dict(horizon=5, min_share=1.0, pace_years=1)   # years ahead, smallest share of generation at the start, years used for the pace
BACKTEST_FIRST_YEAR = 2010
BACKTEST_MIN_TWH = 30                 # smallest electricity system in the test
PATH_END_YEAR = 2045                  # last year of the year-by-year clock paths
AGGREGATES = ["World", "Africa", "Asia", "Europe", "North America", "South America", "Oceania", "Middle East (Ember)", "European Union (27)"]


def tdec(date_str):
    """Calendar time at the end of a day as a decimal year: 2025-12-31 gives 2026.0."""
    d = dt.date.fromisoformat(date_str)
    start = dt.date(d.year, 1, 1)
    days = (dt.date(d.year + 1, 1, 1) - start).days
    return d.year + ((d - start).days + 1) / days


def to_date(t):
    """Inverse of tdec. Blank for no value and for dates beyond LAST_DATE_YEAR."""
    if t is None or not math.isfinite(t) or t > LAST_DATE_YEAR + 1:
        return ""
    tt = t - 1e-9
    y = math.floor(tt)
    start = dt.date(y, 1, 1)
    days = (dt.date(y + 1, 1, 1) - start).days
    return (start + dt.timedelta(days=max(1, math.ceil((tt - y) * days)) - 1)).isoformat()


def cal_year(t):
    return None if t is None or not math.isfinite(t) else math.floor(t - 1e-9)


def rnd(x, n=2):
    return None if x is None or not math.isfinite(x) else round(x, n)


def fmt(v, digits=3):
    if v is None or v == "" or pd.isna(v):
        return ""
    s = f"{float(v):,.{digits}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def read_raw(repo):
    raw = repo / "data" / "raw"

    def text(p):
        return pd.read_csv(p, dtype=str, keep_default_na=False)

    d = dict(src=text(raw / "source_register.csv"), met=text(raw / "market_metrics.csv"), clk=text(raw / "transition_clocks.csv"),
             eur=text(raw / "eurostat_renewable_share.csv"), lit=text(raw / "literature.csv"), ben=text(raw / "academic_benchmarks.csv"),
             notes=text(repo / "research" / "segment_notes.csv"), owid=pd.read_csv(raw / "owid_electricity_subset.csv"),
             countries=pd.read_csv(raw / "owid_electricity_countries.csv"), wind=text(raw / "eurostat_wind_capacity.csv"))
    d["exp"] = text(raw / "expert_outlooks.csv") if (raw / "expert_outlooks.csv").exists() else pd.DataFrame()
    d["met"]["value"] = d["met"]["metric_value"].astype(float)
    d["eur"]["year"] = d["eur"]["year"].astype(int)
    d["eur"]["share_pct"] = d["eur"]["share_pct"].astype(float)
    d["wind"]["year"] = d["wind"]["year"].astype(int)
    d["wind"]["capacity_mw"] = d["wind"]["capacity_mw"].astype(float)
    for c in ("value", "value_low", "value_high"):
        d["ben"][c] = pd.to_numeric(d["ben"][c], errors="coerce")
    assert d["met"].metric_id.is_unique and d["src"].source_id.is_unique and d["clk"].clock_id.is_unique
    assert set(d["met"].source_id) <= set(d["src"].source_id), "metric without a source"
    return d


def public_metrics(met, src):
    pub = set(src.loc[src.publicly_publishable == "yes", "source_id"])
    info = src[["source_id", "publisher", "document_title", "url", "reuse_license", "licence_status"]].rename(
        columns={"url": "source_url", "document_title": "source_title"})
    mp = met[met.source_id.isin(pub)].merge(info, on="source_id", how="left", validate="m:1")
    return mp, pub


def build_growth(owid):
    g = owid.sort_values(["country", "year"]).reset_index(drop=True).copy()
    for t in ("solar", "wind"):
        g[f"{t}_added_twh"] = g.groupby("country")[f"{t}_electricity"].diff()
        g[f"{t}_growth_pct_of_supply"] = 100 * g[f"{t}_added_twh"] / g["electricity_generation"]
        g[f"{t}_share_gain_pp"] = g.groupby("country")[f"{t}_share_elec"].diff()
        g[f"{t}_growth_3yr_mean"] = g.groupby("country")[f"{t}_growth_pct_of_supply"].transform(lambda s: s.rolling(3, min_periods=3).mean())
        g[f"{t}_share_gain_3yr_mean"] = g.groupby("country")[f"{t}_share_gain_pp"].transform(lambda s: s.rolling(3, min_periods=3).mean())
    for col in ("electricity_generation", "renewables_electricity", "low_carbon_electricity", "fossil_electricity"):
        g[col.replace("electricity_generation", "generation").replace("_electricity", "") + "_added_twh"] = g.groupby("country")[col].diff()
    g["renewables_share_of_generation_growth_pct"] = np.where(g.generation_added_twh > 0, 100 * g.renewables_added_twh / g.generation_added_twh, np.nan)
    g["perspective"] = g.country.map(OWID_PERSPECTIVE).fillna("Global")
    g["source_id"] = OWID_SOURCE
    g = g.rename(columns={"country": "entity"})
    keep = ["entity", "perspective", "iso_code", "year", "electricity_generation", "solar_electricity", "wind_electricity", "renewables_electricity",
            "fossil_electricity", "solar_share_elec", "wind_share_elec", "renewables_share_elec", "low_carbon_share_elec", "fossil_share_elec",
            "carbon_intensity_elec", "solar_added_twh", "wind_added_twh", "generation_added_twh", "renewables_added_twh", "low_carbon_added_twh",
            "fossil_added_twh", "solar_growth_pct_of_supply", "wind_growth_pct_of_supply", "solar_growth_3yr_mean", "wind_growth_3yr_mean",
            "solar_share_gain_pp", "wind_share_gain_pp", "solar_share_gain_3yr_mean", "wind_share_gain_3yr_mean",
            "renewables_share_of_generation_growth_pct", "source_id"]
    num = g[keep].select_dtypes("number").columns.drop("year")
    g[num] = g[num].round(4)
    return g[keep]


def build_timeline(mp, eur, wind, growth, src, pub):
    publisher = src.set_index("source_id").publisher
    cols = ["perspective", "geography", "market_segment", "series_id", "indicator", "date", "year", "value", "unit", "scenario",
            "source_id", "publisher", "metric_id", "origin"]
    linked = mp[mp.metric_id.isin(TARGET_LINKS)].copy()
    linked["series_id"] = linked.metric_id.map(TARGET_LINKS)
    a = pd.concat([mp[mp.series_id != ""], linked], ignore_index=True)
    assert (a.period_end != "").all(), "a series point has no date"
    a = a.assign(indicator=a.metric_name, date=a.period_end, origin="market_metrics.csv")
    a["year"] = a.date.str[:4].astype(int)
    e = eur[eur.source_id.isin(pub)].copy()
    e["perspective"] = e.geo.map({"EU27_2020": "EU", "NL": "NL"})
    e["geography"] = e.geo.map({"EU27_2020": "EU", "NL": "Netherlands"})
    e["series_id"] = e.geo.map({"EU27_2020": "EU_RENEWABLE_SHARE_PCT", "NL": "NL_RENEWABLE_SHARE_PCT"})
    e = e.assign(market_segment="Renewable generation", date=e.year.astype(str) + "-12-31", value=e.share_pct, unit="percent",
                 scenario=np.where(e.flag == "p", "provisional", "actual"), publisher=e.source_id.map(publisher), metric_id="",
                 origin="eurostat_renewable_share.csv")
    w = wind[wind.source_id.isin(pub)].copy()
    w["perspective"] = w.geo.map({"EU27_2020": "EU", "NL": "NL"})
    w["geography"] = w.geo.map({"EU27_2020": "EU", "NL": "Netherlands"})
    w["series_id"] = [WIND_SERIES[k] for k in zip(w.geo, w.technology)]
    w = w.assign(market_segment="Renewable generation", indicator=w.technology.str.capitalize() + " wind capacity",
                 date=w.year.astype(str) + "-12-31", value=w.capacity_mw / 1000, unit="GW",
                 scenario=np.where(w.flag == "p", "provisional", "actual"), publisher=w.source_id.map(publisher), metric_id="",
                 origin="eurostat_wind_capacity.csv")
    parts = [a[cols], e[cols], w[cols]]
    if OWID_SOURCE in pub:
        for col, (name, unit) in OWID_INDICATORS.items():
            o = growth[["entity", "perspective", "year", col]].dropna().rename(columns={col: "value", "entity": "geography"})
            o = o.assign(market_segment="Renewable generation", series_id="OWID_" + col.upper(), indicator=name,
                         date=o.year.astype(str) + "-12-31", unit=unit, scenario="actual", source_id=OWID_SOURCE,
                         publisher=publisher.get(OWID_SOURCE, ""), metric_id="", origin="owid_electricity_subset.csv")
            parts.append(o[cols])
    tl = pd.concat(parts, ignore_index=True)
    tl["value"] = tl.value.astype(float).round(4)
    return tl.sort_values(["perspective", "series_id", "geography", "date", "scenario"]).reset_index(drop=True)


def build_clocks(clk, met, pub):
    M = met.set_index("metric_id").to_dict("index")
    rows = []
    for c in clk.to_dict("records"):
        ids = [c[k] for k in METRIC_KEYS if c[k]]
        missing = [i for i in ids if i not in M]
        assert not missing, (c["clock_id"], missing)
        used = {M[i]["source_id"] for i in ids} | ({c["external_source_id"]} if c["external_source_id"] else set())

        def get(k):
            return M[c[k]] if c[k] else None

        latest, prev, flow, growth, target = (get(k) for k in METRIC_KEYS[:5])
        method, unit = c["method"], c["unit"]
        factor = float(c["latest_factor"]) if c["latest_factor"] else 1.0
        T, tT = target["value"], tdec(target["period_end"])
        target_year = cal_year(tT)
        F = gr = None
        if method == "flow_rate":      # stock derived from the yearly additions and the growth rate they imply
            F, gr = flow["value"], growth["value"] / 100
            S, t0, latest_date, basis = F * (1 + gr) / gr, tdec(flow["period_end"]), flow["period_end"], "derived from additions and growth rate"
        elif latest is None:           # no dated actual: only the move of the target itself is known
            S, t0, latest_date, basis = None, None, "", "no dated actual"
        else:
            S, t0, latest_date, basis = latest["value"] * factor, tdec(latest["period_end"]), latest["period_end"], latest["scenario"]
            if method == "stock_flow":
                F = flow["value"]
                gr = F / (S - F)
            elif method == "stock_previous":
                span = t0 - tdec(prev["period_end"])
                F = (S - prev["value"]) / span
                gr = (S / prev["value"]) ** (1 / span) - 1
            elif method == "stock_rate":
                gr = growth["value"] / 100
                F = S - S / (1 + gr)
            elif method == "share_pace":
                F = flow["value"]
        is_share = unit == "percent"
        years_left = tT - t0 if t0 is not None else None
        open_gap = years_left is not None and years_left > 1e-9 and S < T
        required = (T - S) / years_left if open_gap else None
        req_growth = 100 * ((T / S) ** (1 / years_left) - 1) if open_gap and not is_share and S > 0 else None
        t_lin = t_cmp = None
        if method in ("stock_flow", "stock_previous", "stock_rate", "share_pace", "flow_rate"):
            if F is not None and F > 0:
                t_lin = t0 + (T - S) / F
            if gr is not None and gr > 0 and not is_share:
                t_cmp = t0 + math.log(T / S) / math.log(1 + gr)
        late, arrive = {}, {}
        if method == "achieved":
            late["reached"], arrive["reached"] = t0 - tT, cal_year(t0)
        if t_lin is not None:
            late["straight line"], arrive["straight line"] = t_lin - tT, cal_year(t_lin)
        if t_cmp is not None:
            late["compound"], arrive["compound"] = t_cmp - tT, cal_year(t_cmp)
        ext_year = int(c["external_year"]) if c["external_year"] else None
        if ext_year is not None:
            late["external"], arrive["external"] = ext_year - target_year, ext_year
        proj_high = proj_low = None
        if method == "interp":         # read the year off two official projection points (low and high end)
            ya, yb = int(M[c["proj_a_low_id"]]["period_end"][:4]), int(M[c["proj_b_low_id"]]["period_end"][:4])

            def cross(a, b):
                if a >= T:
                    return float(ya)
                return None if b < T else ya + (T - a) / (b - a) * (yb - ya)

            proj_high = cross(M[c["proj_a_high_id"]]["value"], M[c["proj_b_high_id"]]["value"])
            proj_low = cross(M[c["proj_a_low_id"]]["value"], M[c["proj_b_low_id"]]["value"])
            for label, v in (("projection, high end", proj_high), ("projection, low end", proj_low)):
                if v is not None:
                    late[label], arrive[label] = v - target_year, math.floor(v)
        vals = list(late.values())
        if not vals:
            status = "no pace data"
        elif max(vals) <= ON_TIME_TOLERANCE:
            status = "reached early" if method == "achieved" else "ahead or on time"
        elif min(vals) <= ON_TIME_TOLERANCE:
            status = "depends on growth shape"
        elif min(vals) <= LATE_LIMIT:
            status = "late"
        else:
            status = "very late"
        rows.append(dict(
            clock_id=c["clock_id"], perspective=c["perspective"], geography=c["geography"], market_segment=c["market_segment"],
            indicator=c["indicator"], short_label=c.get("short_label") or c["indicator"], unit=unit, method=method, latest_value=rnd(S, 3), latest_date=latest_date, latest_basis=basis,
            target_value=T, target_date=target["period_end"], target_year=target_year, years_remaining=rnd(years_left),
            required_pace_per_year=rnd(required, 3), recent_pace_per_year=rnd(F, 3),
            pace_ratio=rnd(F / required) if F is not None and required else None,
            required_growth_pct=rnd(req_growth, 2), recent_growth_pct=rnd(100 * gr, 2) if gr is not None and not is_share else None,
            reached_date=latest_date if method == "achieved" else "",
            arrival_date_straight_line=to_date(t_lin), arrival_year_straight_line=cal_year(t_lin), years_late_straight_line=rnd(late.get("straight line"), 1),
            arrival_date_compound=to_date(t_cmp), arrival_year_compound=cal_year(t_cmp), years_late_compound=rnd(late.get("compound"), 1),
            arrival_year_external=ext_year, years_late_external=late.get("external"),
            arrival_year_projection_high=rnd(proj_high, 1), arrival_year_projection_low=rnd(proj_low, 1),
            arrival_year_earliest=min(arrive.values()) if arrive else None, arrival_year_latest=max(arrive.values()) if arrive else None,
            years_late_earliest=rnd(min(vals), 1) if vals else None, years_late_latest=rnd(max(vals), 1) if vals else None,
            shortfall_at_target_date_pct=rnd(100 * (1 - S / T), 1) if years_left is not None and abs(years_left) <= 1e-9 and S < T else None,
            status=status, external_note=c["external_note"], story_note=c["story_note"],
            source_ids=";".join(sorted(used)), publishable="yes" if used <= pub else "no"))
    out = pd.DataFrame(rows)
    for col in [c for c in out.columns if c.startswith("arrival_year") and "projection" not in c] + ["target_year"]:
        out[col] = out[col].astype("Int64")
    return out


def build_benchmarks(ben, lit):
    keep = ["lit_id", "citation", "title", "journal", "year", "doi", "doi_url", "read_depth", "not_read_in_full", "doi_checked",
            "consensus_url", "scispace_url", "pmc_url"]
    return ben.merge(lit[keep], on="lit_id", how="left", validate="m:1")


def build_comparison(growth, ben):
    bv = ben.set_index("benchmark_id")["value"]
    rows = []

    def add(entity, perspective, tech, measure, period, value, bid, kind):
        if pd.isna(value):
            return
        rows.append(dict(entity=entity, perspective=perspective, technology=tech, measure=measure, period=period, our_value=round(float(value), 3),
                         benchmark_id=bid, benchmark=kind, benchmark_value=float(bv[bid]), ratio=round(float(value) / float(bv[bid]), 2)))

    grow = "Growth, percent of generation added per year (3-year mean)"
    for ent, d in growth.groupby("entity", sort=False):
        for tech, hist_a, hist_b, need in (("solar", "B02", "B07", "B04"), ("wind", "B01", "B06", "B03")):
            dd = d.dropna(subset=[f"{tech}_growth_3yr_mean"])
            if dd.empty:
                continue
            last = dd.iloc[-1]
            period = f"{int(last.year) - 2}-{int(last.year)}"
            add(ent, last.perspective, tech, grow, period, last[f"{tech}_growth_3yr_mean"], hist_a, "fastest national growth in history, median (Cherp et al.)")
            add(ent, last.perspective, tech, grow, period, last[f"{tech}_growth_3yr_mean"], hist_b, "fastest national growth in history, median (Vinichenko et al.)")
            add(ent, last.perspective, tech, grow, period, last[f"{tech}_growth_3yr_mean"], need, "growth exceeded in half of the 1.5 C scenarios (Cherp et al.)")
            if tech == "solar":
                add(ent, last.perspective, tech, "Gain in share of electricity, points per year (3-year mean)", period,
                    last["solar_share_gain_3yr_mean"], "B22", "gain every major region needs for the tripling pledge (Jakhmola et al.)")
    w = growth[growth.entity == "World"].set_index("year")
    y0 = int(w.index.max())
    for tech, med, p15, p2 in (("solar", "B14", "B18", "B20"), ("wind", "B16", "B19", "B21")):
        share = w.loc[y0, f"{tech}_share_elec"]
        for label, gain in (("last-year gain", w.loc[y0, f"{tech}_share_gain_pp"]), ("3-year mean gain", w.loc[y0, f"{tech}_share_gain_3yr_mean"])):
            proj = share + (2030 - y0) * gain
            measure = f"Share of electricity in 2030 if the {label} continues on a straight line"
            add("World", "Global", tech, measure, f"{y0}-2030", proj, med, "median projection for 2030 (Jakhmola et al.)")
            add("World", "Global", tech, measure, f"{y0}-2030", proj, p15, "median of 1.5 C pathways for 2030")
            add("World", "Global", tech, measure, f"{y0}-2030", proj, p2, "median of likely-below-2 C pathways for 2030")
    win = w.loc[2021:2024]
    measure = "Growth of renewable generation as a share of growth in total generation"
    add("World", "Global", "renewables", measure, "2021-2024", 100 * win.renewables_added_twh.sum() / win.generation_added_twh.sum(), "B29",
        "share of demand growth met in 2020-2024 (Tong et al., preprint)")
    add("World", "Global", "renewables", measure, str(y0), 100 * w.loc[y0, "renewables_added_twh"] / w.loc[y0, "generation_added_twh"], "B30",
        "share of demand growth needed in 2025-2030 (Tong et al., preprint)")
    return pd.DataFrame(rows)


def build_coverage(met, mp, tl, clocks, ben):
    rows = []
    for seg in SIX + SUPPORT:
        for _, p, _ in PERSPECTIVES:
            b = mp[(mp.market_segment == seg) & (mp.perspective == p)]
            t = tl[(tl.market_segment == seg) & (tl.perspective == p)]
            rows.append(dict(market_segment=seg, segment_type="core" if seg in SIX else "supporting", perspective=p,
                             metrics_all=int(((met.market_segment == seg) & (met.perspective == p)).sum()), metrics_public=len(b),
                             sources_public=b.source_id.nunique(), series=t.series_id.nunique(), timeline_points=len(t),
                             clocks=int(((clocks.market_segment == seg) & (clocks.perspective == p)).sum()),
                             academic_benchmarks=int((ben.market_segment == seg).sum())))
    return pd.DataFrame(rows)


def build_country_growth(countries):
    """Solar and wind growth for every country with at least 30 TWh of generation."""
    g = countries.sort_values(["country", "year"]).reset_index(drop=True).copy()
    for t in ("solar", "wind"):
        g[f"{t}_added_twh"] = g.groupby("country")[f"{t}_electricity"].diff()
        g[f"{t}_growth_pct_of_supply"] = 100 * g[f"{t}_added_twh"] / g["electricity_generation"]
        g[f"{t}_growth_3yr_mean"] = g.groupby("country")[f"{t}_growth_pct_of_supply"].transform(lambda s: s.rolling(3, min_periods=3).mean())
    g["source_id"] = OWID_SOURCE
    num = g.select_dtypes("number").columns.drop("year")
    g[num] = g[num].round(4)
    return g[g.year >= 2000].reset_index(drop=True)


def build_ceiling_counts(cg, ben):
    """Per year: how many countries grow at or above each ceiling taken from the literature."""
    b = ben.set_index("benchmark_id")
    rows = []
    for tech, ids in CEILINGS.items():
        col = f"{tech}_growth_3yr_mean"
        for year, d in cg.dropna(subset=[col]).groupby("year"):
            if year < 2005:
                continue
            for bid in ids:
                level = float(b.loc[bid, "value"])
                rows.append(dict(year=int(year), technology=tech, benchmark_id=bid, benchmark=b.loc[bid, "indicator"], scope=b.loc[bid, "scope"],
                                 threshold=level, countries_with_data=len(d), countries_at_or_above=int((d[col] >= level).sum())))
    out = pd.DataFrame(rows)
    out["share_pct"] = (100 * out.countries_at_or_above / out.countries_with_data).round(1)
    return out


def build_backtest(countries, horizon, min_share, pace_years):
    """Repeat the clock calculation on past data: what it said `horizon` years ahead, and what happened.

    A case is one country, technology and starting year. Returns the cases and the number of starts where generation
    had fallen, for which the calculation gives no arrival at all."""
    rows, falling = [], {"solar": 0, "wind": 0}
    for country, g in countries.groupby("country"):
        g = g.set_index("year").sort_index()
        for tech in ("solar", "wind"):
            twh, share = g[f"{tech}_electricity"], g[f"{tech}_share_elec"]
            for year in g.index:
                if year < BACKTEST_FIRST_YEAR or not {year - pace_years, year + horizon} <= set(g.index):
                    continue
                before, start, end = twh[year - pace_years], twh[year], twh[year + horizon]
                if pd.isna([before, start, end, share[year]]).any() or before <= 0 or share[year] < min_share or g.electricity_generation[year] < BACKTEST_MIN_TWH:
                    continue
                pace = (start - before) / pace_years
                if pace <= 0:
                    falling[tech] += 1
                    continue
                line, compound = start + horizon * pace, start * (start / before) ** (horizon / pace_years)
                rows.append(dict(technology=tech, country=country, iso_code=g.iso_code[year], start_year=int(year), end_year=int(year + horizon),
                                 start_twh=start, recent_pace_twh_per_year=pace, straight_line_twh=line, compound_twh=compound, actual_twh=end,
                                 actual_pct_of_straight_line=100 * end / line, actual_pct_of_compound=100 * end / compound,
                                 pace_multiple=(end - start) / horizon / pace, source_id=OWID_SOURCE))
    out = pd.DataFrame(rows)
    num = out.select_dtypes("number").columns.drop(["start_year", "end_year"])
    out[num] = out[num].round(4)
    return out.sort_values(["technology", "country", "start_year"]).reset_index(drop=True), falling


def median_interval(cases, column, draws=2000):
    """95% interval of a median. Whole countries are drawn, because the cases of one country overlap in time."""
    groups, rng = [g.to_numpy() for _, g in cases.groupby("country")[column]], np.random.default_rng(1)
    medians = [np.median(np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])) for _ in range(draws)]
    return np.quantile(medians, [.025, .975])


def build_backtest_summary(countries):
    """The main test and the same test with one setting changed at a time."""
    rows = []
    for change in ({}, dict(horizon=3), dict(horizon=8), dict(min_share=0.5), dict(min_share=2.0), dict(pace_years=3)):
        setting = {**BACKTEST, **change}
        cases, falling = build_backtest(countries, **setting)
        for tech in ("solar and wind", "solar", "wind"):
            d = cases if tech == "solar and wind" else cases[cases.technology == tech]
            line, compound = d.actual_pct_of_straight_line, d.actual_pct_of_compound
            (a, b), (e, f) = [median_interval(d, c) if not change else (np.nan, np.nan) for c in (line.name, compound.name)]
            rows.append(dict(test="main" if not change else "check", technology=tech, years_ahead=setting["horizon"], min_share_pct=setting["min_share"],
                             pace_years=setting["pace_years"], cases=len(d), countries=d.country.nunique(),
                             starts_with_falling_generation=sum(falling.values()) if tech == "solar and wind" else falling[tech],
                             below_straight_line_pct=100 * (line < 100).mean(), above_compound_pct=100 * (compound > 100).mean(),
                             median_pct_of_straight_line=line.median(), p10_pct_of_straight_line=line.quantile(.1), p90_pct_of_straight_line=line.quantile(.9),
                             median_low_pct_of_straight_line=a, median_high_pct_of_straight_line=b,
                             median_pct_of_compound=compound.median(), p10_pct_of_compound=compound.quantile(.1), p90_pct_of_compound=compound.quantile(.9),
                             median_low_pct_of_compound=e, median_high_pct_of_compound=f,
                             pace_doubled_pct=100 * (d.pace_multiple >= 2).mean(), pace_times_five_pct=100 * (d.pace_multiple >= 5).mean()))
    out = pd.DataFrame(rows)
    num = [c for c in out.columns if c.endswith("_pct") or "_pct_of_" in c]
    out[num] = out[num].round(2)
    return out


def first_reach(d, col, level):
    d = d.dropna(subset=[col]).sort_values("year")
    if d.empty:
        return None, ""
    if d[col].iloc[0] >= level:
        return None, "before the data start"
    hit = d[d[col] >= level]
    return (int(hit.year.iloc[0]), "") if len(hit) else (None, "")


def build_milestones(countries, owid):
    """First year in which solar or wind reached 1, 5, 10 and 20 percent of generation."""
    both = pd.concat([countries.assign(entity_type="country"), owid[owid.country.isin(AGGREGATES)].assign(entity_type="aggregate")], ignore_index=True)
    rows = []
    for (name, etype), d in both.groupby(["country", "entity_type"]):
        for tech in ("solar", "wind"):
            col = f"{tech}_share_elec"
            r = dict(entity=name, entity_type=etype, perspective=OWID_PERSPECTIVE.get(name, "Global"), technology=tech)
            notes = []
            for lv in MILESTONES:
                r[f"year_{lv}pct"], note = first_reach(d, col, lv)
                if note:
                    notes.append(f"{lv}%: {note}")
            have = d.dropna(subset=[col]).sort_values("year")
            r["latest_year"] = int(have.year.iloc[-1]) if len(have) else None
            r["latest_share_pct"] = round(float(have[col].iloc[-1]), 2) if len(have) else None
            for a, z in ((1, 5), (1, 10), (5, 10), (10, 20)):
                ya, yz = r[f"year_{a}pct"], r[f"year_{z}pct"]
                r[f"years_{a}_to_{z}pct"] = yz - ya if ya is not None and yz is not None else None
            r["note"] = "; ".join(notes)
            rows.append(r)
    out = pd.DataFrame(rows)
    for c in [c for c in out.columns if c.startswith("year")]:
        out[c] = out[c].astype("Int64")
    out["source_id"] = OWID_SOURCE
    return out.sort_values(["technology", "entity_type", "entity"]).reset_index(drop=True)


def build_milestone_cohorts(ms, last_year):
    """Did late adopters move from 1 to 5 percent faster? Counted only where five years of data follow."""
    c = ms[ms.entity_type == "country"]
    bins = [("1% reached by 2012", None, 2012), ("1% reached 2013-2017", 2013, 2017), ("1% reached 2018-2020", 2018, 2020), ("1% reached 2021 or later", 2021, None)]
    rows = []
    for tech in ("solar", "wind"):
        d = c[(c.technology == tech) & c.year_1pct.notna()]
        for label, lo, hi in bins:
            g = d[(d.year_1pct >= (lo or 0)) & (d.year_1pct <= (hi or 9999))]
            followed = g[g.year_1pct <= last_year - 5]
            within = followed[followed.years_1_to_5pct.notna() & (followed.years_1_to_5pct <= 5)]
            reached = g[g.years_1_to_5pct.notna()]
            rows.append(dict(technology=tech, cohort=label, countries=len(g), reached_5pct=len(reached),
                             median_years_1_to_5pct=float(reached.years_1_to_5pct.median()) if len(reached) else None,
                             countries_with_5yr_follow_up=len(followed), reached_5pct_within_5yr=len(within),
                             share_within_5yr_pct=round(100 * len(within) / len(followed), 1) if len(followed) else None))
    return pd.DataFrame(rows)


def build_clock_sensitivity(eur, mp):
    """The two renewable-share clocks under other pace windows, and as they would have read in earlier years."""
    targets = mp[mp.metric_id.isin(TARGET_LINKS)].set_index("metric_id")
    sens, hist = [], []
    for mid, sid in TARGET_LINKS.items():
        if mid not in targets.index:
            continue
        geo, label = ("EU27_2020", "EU") if sid.startswith("EU") else ("NL", "Netherlands")
        s = eur[eur.geo == geo].set_index("year").share_pct.sort_index()
        target, ty, last = float(targets.loc[mid, "value"]), int(targets.loc[mid, "period_end"][:4]), int(s.index.max())
        base = dict(series_id=sid, geography=label, target_pct=target, target_year=ty)
        for w in SENSITIVITY_WINDOWS:
            if last - w not in s.index:
                continue
            pace = (s[last] - s[last - w]) / w
            arrive = last + (target - s[last]) / pace if pace > 0 else None
            sens.append(dict(base, latest_year=last, latest_share_pct=s[last], window_years=w, pace_points_per_year=round(pace, 3),
                             required_points_per_year=round((target - s[last]) / (ty - last), 3), share_in_target_year_pct=round(s[last] + pace * (ty - last), 1),
                             year_target_reached=rnd(arrive, 1), first_year_at_target=math.ceil(arrive - 1e-9) if arrive is not None else None))
        for y in s.index:
            if y - 3 not in s.index:
                continue
            pace = (s[y] - s[y - 3]) / 3
            arrive = y + (target - s[y]) / pace if pace > 0 else None
            hist.append(dict(base, estimate_year=int(y), share_pct=s[y], pace_3yr_points_per_year=round(pace, 3), year_target_reached=rnd(arrive, 1),
                             first_year_at_target=math.ceil(arrive - 1e-9) if arrive is not None else None, years_late=rnd(arrive - ty, 1) if arrive is not None else None))
    sens, hist = pd.DataFrame(sens), pd.DataFrame(hist)
    for f in (sens, hist):
        f["first_year_at_target"] = f["first_year_at_target"].astype("Int64")
    return sens, hist


def build_lead_times(mp, benp):
    """Everything named 'Lead time: ...' in the public metrics and in the benchmarks, on one scale (years)."""
    tag = "Lead time:"
    rows = []
    for r in mp[mp.metric_name.str.startswith(tag)].itertuples():
        rows.append(dict(kind="official source", item=r.metric_name[len(tag):].strip(), where=r.geography, market_segment=r.market_segment, value=r.value, unit=r.unit,
                         value_years=round(r.value / 12 if r.unit == "months" else r.value, 2), period=period_text(r.period_start, r.period_end),
                         reference=f"{r.publisher} ({r.source_id})", link=r.source_url, id=r.metric_id, not_read_in_full=""))
    for r in benp[benp.indicator.str.startswith(tag)].itertuples():
        rows.append(dict(kind="academic", item=r.indicator[len(tag):].strip(), where=r.scope, market_segment=r.market_segment, value=r.value, unit=r.unit,
                         value_years=round(r.value / 12 if r.unit == "months" else r.value, 2), period=r.period, reference=r.citation, link=r.doi_url,
                         id=r.benchmark_id, not_read_in_full=r.not_read_in_full))
    return pd.DataFrame(rows).sort_values(["value_years", "item"]).reset_index(drop=True)


def build_expert_outlooks(exp, src, lit, clocks, pub):
    """What agencies and researchers say about pace and timing, next to this repository's own clock where one exists.

    A row is public when its reference is a publishable source or a paper in literature.csv."""
    if exp.empty:
        return exp
    S, L, C = src.set_index("source_id"), lit.set_index("lit_id"), clocks.set_index("clock_id")
    rows = []
    for r in exp.to_dict("records"):
        ref = r["reference_id"]
        if ref in S.index:
            if ref not in pub:
                continue
            x = S.loc[ref]
            r.update(reference=f"{x.publisher}: {x.document_title} ({ref})", link=x.url, published=x.publication_date, authors="", not_read_in_full="")
        else:
            assert ref in L.index, (r["outlook_id"], ref)
            x = L.loc[ref]
            r.update(reference=f"{x.citation}, {x.journal}", link=x.doi_url, published=x.year, authors=x.authors, not_read_in_full=x.not_read_in_full)
        cid = r["compare_clock_id"]
        if cid and cid in C.index:
            k = C.loc[cid]
            r.update(clock_label=k.short_label, clock_target_year=k.target_year, clock_arrival_straight_line=k.arrival_year_straight_line,
                     clock_arrival_compound=k.arrival_year_compound, clock_status=k.status)
        else:
            r.update(compare_clock_id="", clock_label="", clock_target_year="", clock_arrival_straight_line="", clock_arrival_compound="", clock_status="")
        rows.append(r)
    return pd.DataFrame(rows)


def build_extras(ceilings, miles, sens, hist, leads):
    """Extra sections for the three generated README files."""
    out = {}
    for code, sid in (("EU", "EU_RENEWABLE_SHARE_PCT"), ("NL", "NL_RENEWABLE_SHARE_PCT")):
        s, h = sens[sens.series_id == sid], hist[hist.series_id == sid]
        if s.empty:
            continue
        rows = [[f"{int(r.window_years)} year{'s' if r.window_years != 1 else ''}", fmt(r.pace_points_per_year), fmt(r.required_points_per_year),
                 fmt(r.share_in_target_year_pct, 1), year_text(r.first_year_at_target)] for r in s.itertuples()]
        pick = h[h.estimate_year.isin([2013, 2017, 2020, 2023, int(h.estimate_year.max())])]
        seen = "; ".join(f"{int(r.estimate_year)}: {year_text(r.first_year_at_target)}" for r in pick.itertuples())
        out[code] = "\n".join(["## How firm the renewable-share clock is", "",
                               "The arrival year depends on how many years are used to measure the recent pace.", "",
                               md_table(rows, ["Window", "Pace, points per year", "Needed, points per year", "Share in the target year at this pace", "First year at the target"]), "",
                               f"The same clock read in earlier years (three-year pace, today's target): {seen}."])
    years = [y for y in (2015, 2020, 2023, 2024, 2025) if y in set(ceilings.year)]
    rows = []
    for (tech, bid), d in ceilings[ceilings.year.isin(years)].groupby(["technology", "benchmark_id"], sort=False):
        d = d.set_index("year")
        rows.append([tech, f"{d.benchmark.iloc[0]} ({d.scope.iloc[0]})", fmt(d.threshold.iloc[0])] + [f"{d.countries_at_or_above[y]} of {d.countries_with_data[y]}" for y in years])
    L = ["## Countries above the growth ceilings", "",
         "Countries with at least 30 TWh of generation whose three-year mean growth of solar or wind (percent of generation added per year) is at or above a benchmark from the literature.", "",
         md_table(rows, ["Technology", "Benchmark", "Level"] + [str(y) for y in years]), ""]
    w = miles[miles.entity == "World"].set_index("technology")
    L += ["World milestones: " + "; ".join(f"{t} reached 1% of electricity in {year_text(w.year_1pct[t])} and 5% in {year_text(w.year_5pct[t])}" for t in ("solar", "wind") if t in w.index) + ".", "",
          "## Lead times", "",
          md_table([[r.item, fmt(r.value), r.unit, r.where, r.reference + (" (not read in full)" if r.not_read_in_full == "yes" else "")] for r in leads.itertuples()],
                   ["What", "Time", "Unit", "Where", "Reference"])]
    out["Global"] = "\n".join(L)
    return out


def build_clock_paths(clocks):
    """Each clock year by year: the pace needed, and the recent pace continued as a straight line and as compound growth."""
    rows = []
    for c in clocks.itertuples():
        if pd.isna(c.latest_value) or not isinstance(c.latest_date, str) or not c.latest_date:
            continue
        S, T, t0, tT = float(c.latest_value), float(c.target_value), tdec(c.latest_date), tdec(c.target_date)
        if S >= T:
            continue
        last = max(PATH_END_YEAR, int(c.target_year))
        times = [(c.latest_date, t0)] + [(f"{y}-12-31", y + 1.0) for y in range(math.floor(t0 + 1e-9), last + 1) if y + 1.0 > t0 + 1e-9]
        paths = {}
        if tT > t0 + 1e-9:
            paths["needed"] = lambda t: S + (T - S) * (t - t0) / (tT - t0) if t <= tT + 1e-9 else None
        if not pd.isna(c.recent_pace_per_year) and c.recent_pace_per_year > 0:
            paths["straight line"] = lambda t, F=float(c.recent_pace_per_year): min(T, S + F * (t - t0))
        if not pd.isna(c.recent_growth_pct) and c.recent_growth_pct > 0:
            paths["compound"] = lambda t, g=float(c.recent_growth_pct) / 100: min(T, S * (1 + g) ** (t - t0))
        for name, f in paths.items():
            for date, t in times:
                v = f(t)
                if v is not None:
                    rows.append(dict(clock_id=c.clock_id, perspective=c.perspective, geography=c.geography, market_segment=c.market_segment,
                                     indicator=c.indicator, short_label=c.short_label, unit=c.unit, path=name, date=date, year=int(date[:4]), value=round(v, 3),
                                     target_value=T, target_year=int(c.target_year)))
    return pd.DataFrame(rows)


def build_story_facts(growth, ceilings, clocks, hist, miles, cohorts, leads, tl, tests):
    """Headline numbers for the dashboards. Every sentence is filled from the data, so it cannot drift from the files."""
    facts = []

    def add(key, topic, statement, value, unit, source_file, where):
        facts.append(dict(fact_id=key, topic=topic, statement=statement, value=value, unit=unit, source_file=source_file, where=where))

    def yr(v):
        return "a year after 2100" if int(v) > LAST_DATE_YEAR else str(int(v))

    def when(v):
        return "after 2100" if int(v) > LAST_DATE_YEAR else f"in {int(v)}"

    w = growth[growth.entity == "World"].set_index("year")
    y = int(w.index.max())
    src = "electricity_growth_public.csv"
    add("SOLAR_GROWTH_3YR", "Solar", f"The world added solar generation equal to {w.solar_growth_3yr_mean[y]:.2f}% of all generation per year in {y - 2}-{y}.",
        round(float(w.solar_growth_3yr_mean[y]), 2), "percent of generation per year", src, f"entity World, year {y}, solar_growth_3yr_mean")
    add("SOLAR_GROWTH_LATEST", "Solar", f"In {y} alone the world added solar equal to {w.solar_growth_pct_of_supply[y]:.1f}% of all generation.",
        round(float(w.solar_growth_pct_of_supply[y]), 1), "percent of generation per year", src, f"entity World, year {y}, solar_growth_pct_of_supply")
    add("WIND_GROWTH_3YR", "Wind", f"Wind added {w.wind_growth_3yr_mean[y]:.2f}% of all generation per year in {y - 2}-{y}.",
        round(float(w.wind_growth_3yr_mean[y]), 2), "percent of generation per year", src, f"entity World, year {y}, wind_growth_3yr_mean")
    add("SOLAR_WIND_SHARE", "Solar", f"Solar supplied {w.solar_share_elec[y]:.1f}% of the world's electricity in {y} and wind {w.wind_share_elec[y]:.1f}%.",
        round(float(w.solar_share_elec[y]), 1), "percent of electricity", src, f"entity World, year {y}, solar_share_elec and wind_share_elec")
    add("RENEWABLES_SHARE_OF_GROWTH", "Demand", f"Renewables covered {w.renewables_share_of_generation_growth_pct[y]:.0f}% of the growth in generation in {y}.",
        round(float(w.renewables_share_of_generation_growth_pct[y])), "percent", src, f"entity World, year {y}, renewables_share_of_generation_growth_pct")
    c = ceilings.set_index(["technology", "benchmark_id", "year"])
    full = int(ceilings[ceilings.countries_with_data == ceilings.countries_with_data.max()].year.max())   # latest year with every country
    src = "growth_ceiling_counts_public.csv"
    for tech, bid, what in (("solar", "B07", "the typical fastest growth in history"), ("solar", "B08", "the fastest country on record"),
                            ("wind", "B06", "the typical fastest growth in history")):
        for yy in (2015, 2020, full):
            if (tech, bid, yy) in c.index:
                r = c.loc[(tech, bid, yy)]
                add(f"CEILING_{tech.upper()}_{bid}_{yy}", "Ceilings",
                    f"In {yy}, {int(r.countries_at_or_above)} of {int(r.countries_with_data)} countries grew {tech} at or above {fmt(r.threshold)}% of generation a year, {what}.",
                    int(r.countries_at_or_above), "countries", src, f"{tech}, {bid}, {yy}")
    src = "transition_clocks_public.csv"
    for k in clocks.itertuples():                       # one sentence per clock, chosen by what the clock knows
        head = f"{k.short_label} by {k.target_year}"
        if k.reached_date:
            text, value, unit, where = f"reached on {k.reached_date}", int(k.reached_date[:4]), "year", "reached_date"
        elif not pd.isna(k.shortfall_at_target_date_pct):
            text, value, unit, where = f"missed by {k.shortfall_at_target_date_pct:.0f}%", round(float(k.shortfall_at_target_date_pct)), "percent", "shortfall_at_target_date_pct"
        elif not pd.isna(k.arrival_year_projection_high) and not pd.isna(k.arrival_year_projection_low):
            text = f"reached between {int(k.arrival_year_projection_high)} and {int(k.arrival_year_projection_low)} in the official projections"
            value, unit, where = int(k.arrival_year_projection_low), "year", "arrival_year_projection_high and arrival_year_projection_low"
        elif not pd.isna(k.arrival_year_straight_line) and not pd.isna(k.arrival_year_compound):
            text = f"reached {when(k.arrival_year_straight_line)} on a straight line and {when(k.arrival_year_compound)} with compound growth"
            value, unit, where = int(k.arrival_year_straight_line), "year", "arrival_year_straight_line and arrival_year_compound"
        elif not pd.isna(k.arrival_year_straight_line):
            per = "points" if k.unit == "percent" else k.unit
            text = f"reached {when(k.arrival_year_straight_line)} at the recent pace of {fmt(k.recent_pace_per_year, 2)} {per} a year; {fmt(k.required_pace_per_year, 2)} are needed"
            value, unit, where = int(k.arrival_year_straight_line), "year", "arrival_year_straight_line"
        elif not pd.isna(k.arrival_year_external):
            text, value, unit, where = f"now expected for {int(k.arrival_year_external)}", int(k.arrival_year_external), "year", "arrival_year_external"
        elif not pd.isna(k.required_growth_pct):
            text = f"needs growth of {k.required_growth_pct:.1f}% a year; no recent pace is known"
            value, unit, where = round(float(k.required_growth_pct), 1), "percent per year", "required_growth_pct"
        else:
            continue
        add(f"CLOCK_{k.clock_id}", "Clocks", f"{head}: {text}.", value, unit, src, f"{k.clock_id}, {where}")
    h = hist.set_index(["geography", "estimate_year"]).first_year_at_target
    last = int(hist.estimate_year.max())
    for geo, key in (("Netherlands", "NL"), ("EU", "EU")):
        if (geo, 2017) in h.index:
            add(f"CLOCK_HISTORY_{key}", "Clock history", f"{geo}: read in 2017 the renewable-share clock pointed to {yr(h[(geo, 2017)])}; read in {last} it points to {yr(h[(geo, last)])}.",
                int(h[(geo, last)]), "year", "clock_history_public.csv", f"{geo}, estimate_year 2017 and {last}, first_year_at_target")
    k = tests[(tests.test == "main") & (tests.technology == "solar and wind")].iloc[0]
    where = "test main, solar and wind"
    add("BACKTEST_STRAIGHT_LINE", "Backtest", f"In {k.cases} past cases of solar and wind in {k.countries} countries, the median outcome after five years was "
        f"{k.median_pct_of_straight_line:.0f}% of what the straight line gave.", round(float(k.median_pct_of_straight_line)), "percent",
        "method_backtest_summary_public.csv", where + ", median_pct_of_straight_line")
    add("BACKTEST_COMPOUND", "Backtest", f"In the same cases it was {k.median_pct_of_compound:.0f}% of what compound growth gave.",
        round(float(k.median_pct_of_compound)), "percent", "method_backtest_summary_public.csv", where + ", median_pct_of_compound")
    add("BACKTEST_PACE_DOUBLED", "Backtest", f"In {k.pace_doubled_pct:.0f}% of those cases a country built at least twice its earlier yearly amount, on average over the next five years.",
        round(float(k.pace_doubled_pct)), "percent", "method_backtest_summary_public.csv", where + ", pace_doubled_pct")
    m = miles.set_index(["entity", "technology"])
    for tech in ("solar", "wind"):
        if ("World", tech) in m.index and not pd.isna(m.years_1_to_5pct[("World", tech)]):
            add(f"MILESTONE_WORLD_{tech.upper()}", "Milestones",
                f"World {tech} went from 1% to 5% of electricity in {int(m.years_1_to_5pct[('World', tech)])} years ({int(m.year_1pct[('World', tech)])}-{int(m.year_5pct[('World', tech)])}).",
                int(m.years_1_to_5pct[("World", tech)]), "years", "share_milestones_public.csv", f"World, {tech}, years_1_to_5pct")
    co = cohorts.set_index(["technology", "cohort"])
    for label, key in (("1% reached 2013-2017", "2013_2017"), ("1% reached 2018-2020", "2018_2020")):
        if ("solar", label) in co.index:
            r = co.loc[("solar", label)]
            add(f"COHORT_SOLAR_{key}", "Milestones", f"Solar, {label.lower()}: {int(r.reached_5pct_within_5yr)} of {int(r.countries_with_5yr_follow_up)} countries passed 5% within five years.",
                int(r.reached_5pct_within_5yr), "countries", "milestone_cohorts_public.csv", f"solar, {label}")
    lt = leads.set_index("id")
    if {"MM199", "MM200", "MM201", "MM202"} <= set(lt.index):
        add("LEAD_TIME_PROJECT_AND_GRID", "Lead times",
            f"A wind or solar project takes {fmt(lt.value['MM201'])} to {fmt(lt.value['MM202'])} years; new grid infrastructure takes {fmt(lt.value['MM199'])} to {fmt(lt.value['MM200'])} years.",
            float(lt.value["MM200"]), "years", "lead_times_public.csv", "MM199 to MM202")
    us = leads[leads.item.str.startswith("interconnection request")].sort_values("period")
    if len(us) >= 2:
        add("LEAD_TIME_US_QUEUE", "Lead times",
            f"In the United States the median time from interconnection request to operation rose from {fmt(us.value.iloc[0])} months ({us.period.iloc[0]}) to {fmt(us.value.iloc[-1])} months ({us.period.iloc[-1]}).",
            float(us.value.iloc[-1]), "months", "lead_times_public.csv", "interconnection request to commercial operation")

    def series(sid, scenarios=("actual", "provisional")):
        return tl[(tl.series_id == sid) & tl.scenario.isin(scenarios)].sort_values("date")

    src = "timeline_public.csv"
    off, goal = series("EU_OFFSHORE_WIND_GW"), series("EU_OFFSHORE_WIND_GW", ("target",))
    goal = goal[goal.year == 2030]
    if len(off) >= 4 and len(goal):
        a, b = off.iloc[-4], off.iloc[-1]
        add("EU_OFFSHORE_WIND", "Wind", f"EU offshore wind grew from {a.value:.1f} GW at the end of {a.year} to {b.value:.1f} GW at the end of {b.year}; "
            f"the goal of the member states for 2030 starts at {fmt(goal.value.min())} GW.", round(float(b.value), 1), "GW", src, "series EU_OFFSHORE_WIND_GW")
    eon = series("EU_ONSHORE_WIND_GW")
    if len(eon) >= 4 and len(off) >= 4 and eon.year.iloc[-1] == off.year.iloc[-1] and eon.year.iloc[-4] == off.year.iloc[-4] == eon.year.iloc[-1] - 3:
        add("EU_WIND_SPLIT", "Wind", f"In the three years to the end of {eon.year.iloc[-1]}, EU onshore wind added {(eon.value.iloc[-1] - eon.value.iloc[-4]) / 3:.1f} GW a year "
            f"and offshore wind {(off.value.iloc[-1] - off.value.iloc[-4]) / 3:.1f} GW a year.", round(float((off.value.iloc[-1] - off.value.iloc[-4]) / 3), 2), "GW per year", src,
            "series EU_ONSHORE_WIND_GW and EU_OFFSHORE_WIND_GW")
    on, sea = series("NL_ONSHORE_WIND_GW"), series("NL_OFFSHORE_WIND_GW")
    if len(on) and len(sea) and on.year.iloc[-1] == sea.year.iloc[-1]:
        add("NL_WIND_SPLIT", "Wind", f"Dutch wind capacity at the end of {on.year.iloc[-1]}: {on.value.iloc[-1]:.1f} GW onshore and {sea.value.iloc[-1]:.1f} GW offshore.",
            round(float(sea.value.iloc[-1]), 1), "GW", src, "series NL_ONSHORE_WIND_GW and NL_OFFSHORE_WIND_GW")
    p, n = series("NL_LARGE_BATTERY_POWER_GW"), series("NL_LARGE_BATTERY_SYSTEMS")
    if len(p) >= 2 and len(n) >= 2:
        add("NL_LARGE_BATTERIES", "Storage", f"The Netherlands had {int(n.value.iloc[-1])} large batteries with {p.value.iloc[-1]:.2f} GW of power at the end of {p.year.iloc[-1]}, "
            f"against {int(n.value.iloc[-2])} with {p.value.iloc[-2]:.2f} GW at the end of {p.year.iloc[-2]}.", round(float(p.value.iloc[-1]), 3), "GW", src,
            "series NL_LARGE_BATTERY_POWER_GW and NL_LARGE_BATTERY_SYSTEMS")
    dc = series("NL_DYNAMIC_CONTRACT_SHARE_PCT")
    if len(dc) >= 2:
        add("NL_DYNAMIC_CONTRACTS", "Energy software", f"Dutch households with a dynamic energy contract: {fmt(dc.value.iloc[0])}% in {dc.date.iloc[0][:7]} and {fmt(dc.value.iloc[-1])}% in {dc.date.iloc[-1][:7]}.",
            float(dc.value.iloc[-1]), "percent", src, "series NL_DYNAMIC_CONTRACT_SHARE_PCT")
    return pd.DataFrame(facts)


def md_table(rows, headers):
    def cell(x):
        return str(x).replace("|", "\\|").replace("\n", " ")

    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    return "\n".join(out + ["| " + " | ".join(cell(x) for x in r) + " |" for r in rows])


def period_text(a, b):
    if not a and not b:
        return "undated"
    if a == b:
        return b
    if a[:4] == b[:4] and a.endswith("-01-01") and b.endswith("-12-31"):
        return a[:4]
    return f"{a} to {b}"


def year_text(v):
    if pd.isna(v):
        return ""
    return "after 2100" if int(v) > LAST_DATE_YEAR else str(int(v))


def clock_table(clocks):
    rows = []
    for c in clocks.itertuples():
        other = []
        if not pd.isna(c.arrival_year_external):
            other.append(f"{int(c.arrival_year_external)} (other source)")
        if not pd.isna(c.arrival_year_projection_high) or not pd.isna(c.arrival_year_projection_low):
            hi = "" if pd.isna(c.arrival_year_projection_high) else str(int(c.arrival_year_projection_high))
            lo = "after the last projection year" if pd.isna(c.arrival_year_projection_low) else str(int(c.arrival_year_projection_low))
            other.append(f"{hi} to {lo} (official projections)")
        if c.reached_date:
            other.append(f"reached on {c.reached_date}")
        rows.append([c.clock_id, c.indicator, f"{fmt(c.latest_value)} {c.unit} ({c.latest_date})" if not pd.isna(c.latest_value) else "no dated actual",
                     f"{fmt(c.target_value)} by {c.target_year}",
                     fmt(c.required_pace_per_year), fmt(c.recent_pace_per_year), year_text(c.arrival_year_straight_line),
                     year_text(c.arrival_year_compound), "; ".join(other), c.status])
    return md_table(rows, ["Clock", "Indicator", "Latest", "Target", "Needed per year", "Recent per year", "Reached, straight line",
                           "Reached, compound growth", "Other estimate", "Status"])


def write_readme(path, name, mp_p, tl_p, clocks_p, benp, notes_p, as_of, extra=""):
    L = [f"# {name}: six segments over time", "",
         f"Generated by `analysis/build_public_datasets.py` from the files in `data/raw` (sources accessed up to {as_of}). "
         "Do not edit by hand: change the raw files and run the script again.", "",
         f"This folder holds the public data for this perspective: `metrics.csv` ({len(mp_p)} metrics), `timeline.csv` "
         f"({len(tl_p)} points in {tl_p.series_id.nunique()} series) and `clocks.csv` ({len(clocks_p)} clocks). Only sources marked "
         "as publicly publishable are included. Segment notes are analyst hypotheses, not sourced facts. Clock arrival years are "
         "simple extrapolations of the latest pace, not forecasts.", ""]
    if len(clocks_p):
        L += ["## Clocks", "", clock_table(clocks_p), ""]
    if extra:
        L += [extra, ""]
    for seg in SIX + SUPPORT:
        m = mp_p[mp_p.market_segment == seg]
        t = tl_p[tl_p.market_segment == seg]
        b = benp[benp.market_segment == seg]
        if seg in SUPPORT and m.empty and t.empty:
            continue
        L += [f"## {seg}" + ("" if seg in SIX else " (supporting)"), ""]
        n = notes_p[notes_p.market_segment == seg]
        if len(n):
            r = n.iloc[0]
            L += [f"**{r.headline}.** {r.note} ({r.evidence_type})", "", f"Data gap: {r.data_gap}", ""]
        if len(m):
            rows = [[r.metric_id, r.metric_name + ("" if r.geography in ("Netherlands", "EU", "Global") else f" ({r.geography})"),
                     fmt(r.value), r.unit, period_text(r.period_start, r.period_end), r.scenario, f"{r.publisher} ({r.source_id})"]
                    for r in m.itertuples()]
            L += ["### Metrics", "", md_table(rows, ["ID", "Metric", "Value", "Unit", "Period", "Type", "Source"]), ""]
        else:
            L += ["No public metric yet.", ""]
        if len(t):
            L += ["### Time series", ""]
            for sid in sorted(t.series_id.unique()):
                d = tl_p[tl_p.series_id == sid]      # the whole series, also where its points sit in two segments
                places = sorted(d.geography.unique())
                where = places[0] if len(places) == 1 else f"{len(places)} places"
                names = d.indicator.unique()
                label = names[0] if len(names) == 1 else "several metrics on one scale"
                shared = ", shared with another segment" if d.market_segment.nunique() > 1 else ""
                L.append(f"- `{sid}` ({d.unit.iloc[0]}): {label}, {len(d)} point{'s' if len(d) != 1 else ''}, "
                         f"{d.year.min()}-{d.year.max()}, {where}{shared}")
            L.append("")
        if len(b) and seg in SIX:
            L += ["### Academic benchmarks", ""]
            for r in b.itertuples():
                f = (lambda v: str(int(v))) if r.unit == "year" else fmt     # no thousands separator in a year
                if pd.isna(r.value):
                    val = f"{f(r.value_low)} to {f(r.value_high)}"
                elif pd.isna(r.value_low):
                    val = f(r.value)
                else:
                    val = f"{f(r.value)} ({f(r.value_low)} to {f(r.value_high)})"
                mark = " (not read in full)" if r.not_read_in_full == "yes" else ""
                note = f" {r.note}." if r.note else ""
                L.append(f"- {r.indicator}, {r.scope}: {val} {r.unit}.{note} [{r.citation}]({r.doi_url}){mark}")
            L.append("")
    path.write_text("\n".join(L).rstrip() + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Build the public datasets from data/raw.")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[1]), help="repository root")
    repo = Path(ap.parse_args().repo)
    out = repo / "data" / "processed"
    out.mkdir(parents=True, exist_ok=True)
    d = read_raw(repo)
    mp, pub = public_metrics(d["met"], d["src"])
    growth = build_growth(d["owid"])
    tl = build_timeline(mp, d["eur"], d["wind"], growth, d["src"], pub)
    clocks_all = build_clocks(d["clk"], d["met"], pub)
    clocks = clocks_all[clocks_all.publishable == "yes"].drop(columns="publishable").reset_index(drop=True)
    benp = build_benchmarks(d["ben"], d["lit"])
    comp = build_comparison(growth, d["ben"])
    cov = build_coverage(d["met"], mp, tl, clocks, d["ben"])
    assert OWID_SOURCE in pub, "the Our World in Data source must be publishable"
    cgrowth = build_country_growth(d["countries"])
    ceilings = build_ceiling_counts(cgrowth, d["ben"])
    miles = build_milestones(d["countries"], d["owid"])
    cohorts = build_milestone_cohorts(miles, int(d["countries"].year.max()))
    sens, hist = build_clock_sensitivity(d["eur"], mp)
    cases, _ = build_backtest(d["countries"], **BACKTEST)
    tests = build_backtest_summary(d["countries"])
    leads = build_lead_times(mp, benp)
    extras = build_extras(ceilings, miles, sens, hist, leads)
    paths = build_clock_paths(clocks)
    experts = build_expert_outlooks(d["exp"], d["src"], d["lit"], clocks, pub)
    facts = build_story_facts(growth, ceilings, clocks, hist, miles, cohorts, leads, tl, tests)
    dates = d["src"].access_date[d["src"].access_date.str.match(r"^\d{4}-\d{2}-\d{2}$")]
    as_of = dates.max() if len(dates) else "unknown"

    mcols = [c for c in mp.columns if c != "value"]
    mp[mcols].to_csv(out / "market_metrics_public.csv", index=False)
    tl.to_csv(out / "timeline_public.csv", index=False)
    if not experts.empty:
        experts.to_csv(out / "expert_outlooks_public.csv", index=False)
    growth.to_csv(out / "electricity_growth_public.csv", index=False)
    clocks.to_csv(out / "transition_clocks_public.csv", index=False)
    benp.to_csv(out / "academic_benchmarks_public.csv", index=False)
    comp.to_csv(out / "benchmark_comparison_public.csv", index=False)
    cov.to_csv(out / "segment_coverage_public.csv", index=False)
    cgrowth.to_csv(out / "country_growth_public.csv", index=False)
    ceilings.to_csv(out / "growth_ceiling_counts_public.csv", index=False)
    miles.to_csv(out / "share_milestones_public.csv", index=False)
    cohorts.to_csv(out / "milestone_cohorts_public.csv", index=False)
    sens.to_csv(out / "clock_sensitivity_public.csv", index=False)
    hist.to_csv(out / "clock_history_public.csv", index=False)
    cases.to_csv(out / "method_backtest_public.csv", index=False)
    tests.to_csv(out / "method_backtest_summary_public.csv", index=False)
    leads.to_csv(out / "lead_times_public.csv", index=False)
    paths.to_csv(out / "clock_paths_public.csv", index=False)
    facts.to_csv(out / "story_facts_public.csv", index=False)
    for folder, code, name in PERSPECTIVES:
        p = out / folder
        p.mkdir(exist_ok=True)
        mp_p, tl_p, cl_p = mp[mp.perspective == code], tl[tl.perspective == code], clocks[clocks.perspective == code]
        mp_p[mcols].to_csv(p / "metrics.csv", index=False)
        tl_p.to_csv(p / "timeline.csv", index=False)
        cl_p.to_csv(p / "clocks.csv", index=False)
        write_readme(p / "README.md", name, mp_p, tl_p, cl_p, benp, d["notes"][d["notes"].perspective == code], as_of, extras.get(code, ""))

    print(f"sources {len(d['src'])} (public {len(pub)}) | metrics {len(d['met'])} (public {len(mp)}) | timeline points {len(tl)} in "
          f"{tl.series_id.nunique()} series | clocks {len(clocks_all)} (public {len(clocks)}) | benchmarks {len(benp)} | comparisons {len(comp)}")
    core = cov[cov.segment_type == "core"]
    print("core cells without a public metric:", int((core.metrics_public == 0).sum()), "of", len(core))
    return dict(mp=mp, tl=tl, growth=growth, clocks_all=clocks_all, clocks=clocks, benp=benp, comp=comp, cov=cov, cgrowth=cgrowth, ceilings=ceilings,
                miles=miles, cohorts=cohorts, sens=sens, hist=hist, leads=leads, paths=paths, facts=facts)


if __name__ == "__main__":
    main()
