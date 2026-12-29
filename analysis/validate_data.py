"""Validate the raw files and, when they exist, the public outputs.

Run from the repository root:
    python3 analysis/validate_data.py
Exits with status 1 when a check fails.
"""
from pathlib import Path
import re
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

SCENARIOS = {"actual", "provisional", "target", "forecast", "scenario", "budget", "milestone", "estimate"}
PERSPECTIVES = {"NL", "EU", "Global"}
EVIDENCE = {"Published figure", "Company claim", "Third-party estimate", "Analyst hypothesis"}
CONFIDENCE = {"High", "Medium", "Low"}
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CLOCK_METRIC_COLUMNS = ["latest_metric_id", "previous_metric_id", "flow_metric_id", "growth_metric_id", "target_metric_id",
                        "proj_a_low_id", "proj_a_high_id", "proj_b_low_id", "proj_b_high_id"]
# Metrics that repeat one value of the wind series file so that a clock can refer to it: metric_id -> (geo, technology, year).
WIND_LINKED_METRICS = {"MM227": ("EU27_2020", "offshore", "2024"), "MM228": ("EU27_2020", "offshore", "2021"), "MM264": ("NL", "offshore", "2024")}
errors = []


def read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def check(condition, message):
    if not condition:
        errors.append(message)


def check_csv(filename, required_columns):
    if not (DATA / filename).exists():
        check(False, f"{filename}: file is missing")
        print(f"{filename}: MISSING")
        return pd.DataFrame(columns=required_columns, dtype=str)
    df = read(DATA / filename)
    missing = sorted(set(required_columns) - set(df.columns))
    check(not missing, f"{filename}: missing columns {missing}")
    print(f"{filename}: {len(df)} rows; schema {'OK' if not missing else 'FAILED'}")
    return df


def bad_values(series, allowed):
    return sorted(set(series) - set(allowed))


def check_sources():
    src = check_csv("source_register.csv", ["source_id", "publisher", "url", "access_date", "source_quality", "reuse_license", "publicly_publishable", "licence_status"])
    check(src.source_id.is_unique, "source_register.csv: duplicate source_id")
    check(not bad_values(src.publicly_publishable, {"yes", "no"}), "source_register.csv: publicly_publishable must be yes or no")
    check(not bad_values(src.source_quality, CONFIDENCE), "source_register.csv: source_quality must be High, Medium or Low")
    bad = src.loc[~src.access_date.str.match(ISO_DATE), "source_id"].tolist()
    check(not bad, f"source_register.csv: access_date is not an ISO date for {bad}")
    return src


def check_metrics(src):
    cols = ["metric_id", "market_segment", "perspective", "geography", "metric_name", "metric_value", "unit", "period_start", "period_end",
            "scenario", "evidence_type", "source_id", "methodology_note", "confidence_level", "series_id"]
    met = check_csv("market_metrics.csv", cols)
    if set(cols) - set(met.columns):
        return met
    check(met.metric_id.is_unique, "market_metrics.csv: duplicate metric_id")
    numeric = pd.to_numeric(met.metric_value, errors="coerce")
    check(numeric.notna().all(), f"market_metrics.csv: non-numeric metric_value in {met.loc[numeric.isna(), 'metric_id'].tolist()}")
    for col, allowed in (("scenario", SCENARIOS), ("perspective", PERSPECTIVES), ("evidence_type", EVIDENCE), ("confidence_level", CONFIDENCE)):
        check(not bad_values(met[col], allowed), f"market_metrics.csv: unexpected {col} values {bad_values(met[col], allowed)}")
    check(not bad_values(met.source_id, src.source_id), f"market_metrics.csv: unknown source_id {bad_values(met.source_id, src.source_id)}")
    for col in ("period_start", "period_end"):
        bad = met.loc[(met[col] != "") & ~met[col].str.match(ISO_DATE), "metric_id"].tolist()
        check(not bad, f"market_metrics.csv: {col} is not an ISO date for {bad}")
    both = met[(met.period_start != "") & (met.period_end != "")]
    check((both.period_start <= both.period_end).all(), "market_metrics.csv: period_start after period_end")
    undated = met.loc[(met.series_id != "") & (met.period_end == ""), "metric_id"].tolist()
    check(not undated, f"market_metrics.csv: series points without period_end {undated}")
    return met


def check_headline_figures(met):
    """The figures on the dashboard, to be looked up in the source by hand."""
    head = check_csv("headline_checks.csv", ["check_id", "scene", "metric_id", "value_in_dataset", "source_id", "source_url", "checked_on", "value_in_source", "result"])
    check(head.check_id.is_unique, "headline_checks.csv: duplicate check_id")
    values = met.set_index("metric_id")
    for r in head.itertuples():
        same = r.metric_id in values.index and values.metric_value[r.metric_id] == r.value_in_dataset and values.source_id[r.metric_id] == r.source_id
        check(same, f"headline_checks.csv: {r.check_id} does not match market_metrics.csv")
        check(r.result in {"", "same", "different"}, f"headline_checks.csv: {r.check_id} has result {r.result!r}; use same or different")
        done = r.result != ""
        check(not done or (ISO_DATE.match(r.checked_on) is not None and r.value_in_source != ""), f"headline_checks.csv: {r.check_id} has a result without a date and a value")
        check(r.result != "different", f"headline_checks.csv: {r.check_id} differs from the source: correct the metric first")
    print(f"headline_checks.csv: {(head.result == 'same').sum()} of {len(head)} figures confirmed in the source by hand")


def check_clocks(met, src):
    clk = check_csv("transition_clocks.csv", ["clock_id", "perspective", "market_segment", "indicator", "short_label", "unit", "method", "target_metric_id"])
    check(clk.clock_id.is_unique, "transition_clocks.csv: duplicate clock_id")
    for col in [c for c in CLOCK_METRIC_COLUMNS if c in clk.columns]:
        unknown = sorted(set(clk.loc[clk[col] != "", col]) - set(met.metric_id))
        check(not unknown, f"transition_clocks.csv: {col} refers to unknown metrics {unknown}")
    if "external_source_id" in clk.columns:
        unknown = sorted(set(clk.loc[clk.external_source_id != "", "external_source_id"]) - set(src.source_id))
        check(not unknown, f"transition_clocks.csv: unknown external_source_id {unknown}")


def check_series_files(src, met):
    eur = check_csv("eurostat_renewable_share.csv", ["geo", "year", "share_pct", "flag", "source_id"])
    check(not eur.duplicated(["geo", "year"]).any(), "eurostat_renewable_share.csv: duplicate geo and year")
    check(pd.to_numeric(eur.share_pct, errors="coerce").between(0, 100).all(), "eurostat_renewable_share.csv: share outside 0-100")
    wind = check_csv("eurostat_wind_capacity.csv", ["geo", "technology", "year", "capacity_mw", "flag", "source_id"])
    check(not wind.duplicated(["geo", "technology", "year"]).any(), "eurostat_wind_capacity.csv: duplicate geo, technology and year")
    check(not bad_values(wind.technology, {"onshore", "offshore"}), "eurostat_wind_capacity.csv: technology must be onshore or offshore")
    check((pd.to_numeric(wind.capacity_mw, errors="coerce") >= 0).all(), "eurostat_wind_capacity.csv: capacity_mw must be a number")
    check(not bad_values(wind.source_id, src.source_id), "eurostat_wind_capacity.csv: unknown source_id")
    values = met.set_index("metric_id").metric_value
    for mid, (geo, tech, year) in WIND_LINKED_METRICS.items():
        row = wind[(wind.geo == geo) & (wind.technology == tech) & (wind.year == year)]
        same = mid in values.index and len(row) == 1 and abs(float(values[mid]) * 1000 - float(row.capacity_mw.iloc[0])) < 0.1
        check(same, f"market_metrics.csv: {mid} does not match eurostat_wind_capacity.csv ({geo}, {tech}, {year})")
    owid = check_csv("owid_electricity_subset.csv", ["country", "year", "electricity_generation", "solar_electricity", "wind_electricity"])
    check(not owid.duplicated(["country", "year"]).any(), "owid_electricity_subset.csv: duplicate country and year")
    world = check_csv("owid_electricity_countries.csv", ["country", "iso_code", "year", "electricity_generation", "solar_share_elec", "wind_share_elec"])
    check(not world.duplicated(["country", "year"]).any(), "owid_electricity_countries.csv: duplicate country and year")
    lit = check_csv("literature.csv", ["lit_id", "citation", "doi", "read_depth", "not_read_in_full", "doi_checked"])
    check(lit.lit_id.is_unique, "literature.csv: duplicate lit_id")
    ben = check_csv("academic_benchmarks.csv", ["benchmark_id", "lit_id", "market_segment", "indicator", "value", "unit"])
    check(ben.benchmark_id.is_unique, "academic_benchmarks.csv: duplicate benchmark_id")
    check(not bad_values(ben.lit_id, lit.lit_id), f"academic_benchmarks.csv: unknown lit_id {bad_values(ben.lit_id, lit.lit_id)}")
    for col in ("value", "value_low", "value_high"):
        filled = ben.loc[ben[col] != "", col]
        check(pd.to_numeric(filled, errors="coerce").notna().all(), f"academic_benchmarks.csv: non-numeric {col}")


def check_public_outputs(src):
    public = set(src.loc[src.publicly_publishable == "yes", "source_id"])
    if not (OUT / "timeline_public.csv").exists():
        print("public outputs: not built yet (run analysis/build_public_datasets.py)")
        return
    for name in ("market_metrics_public.csv", "timeline_public.csv"):
        df = read(OUT / name)
        leaked = sorted(set(df.source_id) - public)
        check(not leaked, f"{name}: rows from sources that are not publishable {leaked}")
        print(f"{name}: {len(df)} rows; only publishable sources {'OK' if not leaked else 'FAILED'}")
    clocks = read(OUT / "transition_clocks_public.csv")
    used = {s for cell in clocks.source_ids for s in cell.split(";") if s}
    check(used <= public, f"transition_clocks_public.csv: sources that are not publishable {sorted(used - public)}")
    print(f"transition_clocks_public.csv: {len(clocks)} clocks; only publishable sources {'OK' if used <= public else 'FAILED'}")
    for folder in ("nl", "eu", "global"):
        for name in ("metrics.csv", "timeline.csv", "clocks.csv", "README.md"):
            check((OUT / folder / name).exists(), f"data/processed/{folder}/{name} is missing")
    for name in ("country_growth_public.csv", "growth_ceiling_counts_public.csv", "share_milestones_public.csv", "milestone_cohorts_public.csv",
                 "clock_sensitivity_public.csv", "clock_history_public.csv", "method_backtest_public.csv", "method_backtest_summary_public.csv", "lead_times_public.csv", "clock_paths_public.csv", "story_facts_public.csv"):
        check((OUT / name).exists(), f"data/processed/{name} is missing")
    if (OUT / "method_backtest_public.csv").exists():      # recompute each case from the raw generation figures
        cases = pd.read_csv(OUT / "method_backtest_public.csv")
        raw = pd.read_csv(DATA / "owid_electricity_countries.csv").set_index(["country", "year"])
        wrong = []
        for r in cases.itertuples():
            twh = raw[f"{r.technology}_electricity"]
            a, b, z, n = twh[(r.country, r.start_year - 1)], twh[(r.country, r.start_year)], twh[(r.country, r.end_year)], r.end_year - r.start_year
            if abs(100 * z / (b + n * (b - a)) - r.actual_pct_of_straight_line) > 0.01 or abs(100 * z / (b * (b / a) ** n) - r.actual_pct_of_compound) > 0.01:
                wrong.append((r.technology, r.country, r.start_year))
        check(not wrong, f"method_backtest_public.csv: cases that differ from the raw figures {wrong[:5]}")
        print(f"method_backtest_public.csv: {len(cases)} cases; {'agree' if not wrong else 'DO NOT AGREE'} with the raw figures")
    timeline = read(OUT / "timeline_public.csv")
    units = timeline.groupby("series_id").unit.nunique()
    check((units == 1).all(), f"timeline_public.csv: series with more than one unit {units[units > 1].index.tolist()}")
    twice = timeline[timeline.duplicated(["series_id", "geography", "date", "scenario", "indicator"])]
    check(twice.empty, f"timeline_public.csv: the same point twice in {sorted(set(twice.series_id))}")
    if (OUT / "clock_paths_public.csv").exists():
        paths = read(OUT / "clock_paths_public.csv")
        check(set(paths.clock_id) <= set(clocks.clock_id), "clock_paths_public.csv: a path for a clock that is not public")
        paths = paths.assign(year=paths.year.astype(int), at_target=pd.to_numeric(paths.value) >= pd.to_numeric(paths.target_value) - 1e-9)
        columns = {"straight line": "arrival_year_straight_line", "compound": "arrival_year_compound"}
        for (cid, kind), g in paths[paths.path.isin(columns)].groupby(["clock_id", "path"]):
            want = clocks.loc[clocks.clock_id == cid, columns[kind]].iloc[0]
            if want == "":
                continue
            want, hit = int(float(want)), g.loc[g.at_target, "year"]
            ok = (len(hit) > 0 and abs(int(hit.min()) - want) <= 1) if want <= g.year.max() else hit.empty
            check(ok, f"clock_paths_public.csv: the {kind} path of {cid} does not agree with the arrival year {want} in the clock table")
        print(f"clock_paths_public.csv: {len(paths)} rows; agrees with the clock table")
    if (DATA / "expert_outlooks.csv").exists():
        raw_exp = read(DATA / "expert_outlooks.csv")
        lit_ids = set(read(DATA / "literature.csv").lit_id)
        unknown = sorted(set(raw_exp.reference_id) - set(src.source_id) - lit_ids)
        check(not unknown, f"expert_outlooks.csv: references that are neither a source nor a paper {unknown}")
        check(raw_exp.outlook_id.is_unique, "expert_outlooks.csv: duplicate outlook_id")
        check(set(raw_exp.compare_clock_id) - {""} <= set(read(DATA / "transition_clocks.csv").clock_id), "expert_outlooks.csv: unknown clock in compare_clock_id")
        check((OUT / "expert_outlooks_public.csv").exists(), "data/processed/expert_outlooks_public.csv is missing")
        if (OUT / "expert_outlooks_public.csv").exists():
            pub_exp = read(OUT / "expert_outlooks_public.csv")
            leaked = sorted(set(pub_exp.reference_id) - public - lit_ids)
            check(not leaked, f"expert_outlooks_public.csv: rows from sources that are not publishable {leaked}")
            print(f"expert_outlooks_public.csv: {len(pub_exp)} of {len(raw_exp)} rows; only publishable references {'OK' if not leaked else 'FAILED'}")
    coverage = read(OUT / "segment_coverage_public.csv")
    empty = coverage[(coverage.segment_type == "core") & (coverage.metrics_public == "0")]
    check(empty.empty, f"segment_coverage_public.csv: core cells without a public metric: {empty[['market_segment', 'perspective']].values.tolist()}")
    print(f"perspective folders and coverage: {'OK' if empty.empty else 'FAILED'}")


if __name__ == "__main__":
    check_csv("competitors.csv", ["competitor_id", "company_name", "source_id", "claim_type"])
    sources = check_sources()
    metrics = check_metrics(sources)
    check_clocks(metrics, sources)
    check_headline_figures(metrics)
    check_series_files(sources, metrics)
    check_public_outputs(sources)
    if errors:
        print(f"\n{len(errors)} check(s) failed:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("\nAll checks passed.")
