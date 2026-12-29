#!/usr/bin/env python3
"""Check the arithmetic of the build script on small made-up cases.

Usage (from the repository root): python3 analysis/check_clock_math.py
Uses no project data: every case can be verified by hand.
"""
import runpy
from pathlib import Path

import pandas as pd

B = runpy.run_path(str(Path(__file__).resolve().parent / "build_public_datasets.py"), run_name="build_module")
passed = 0


def ok(condition, what):
    global passed
    assert condition, what
    passed += 1


# time helpers
ok(B["tdec"]("2025-12-31") == 2026.0, "a stock at the end of 2025 sits at 2026.0")
ok(B["to_date"](2031.0) == "2030-12-31", "2031.0 is the end of 2030")
for d in ("2024-07-31", "2025-01-20", "2028-02-29", "2030-12-31"):
    ok(B["to_date"](B["tdec"](d)) == d, f"round trip of {d}")
ok(B["cal_year"](2031.0) == 2030 and B["cal_year"](2034.4) == 2034, "calendar year of an arrival time")
ok(B["to_date"](2500.0) == "", "dates far in the future are left blank")


def metric(mid, value, end, scenario="actual", source="S1"):
    return dict(metric_id=mid, value=float(value), period_end=end, scenario=scenario, source_id=source)


M = pd.DataFrame([metric("A", 100, "2025-12-31"), metric("B", 10, "2025-12-31"), metric("T", 150, "2030-12-31", "target"),
                  metric("P", 70, "2022-12-31"), metric("G", 25, "2025-12-31"), metric("S", 40, "2025-12-31"), metric("R", 3, "2025-12-31"),
                  metric("T2", 55, "2030-12-31", "target"), metric("DONE", 160, "2024-06-30"),
                  metric("LOW30", 46, "2030-12-31", "forecast"), metric("HIGH30", 53, "2030-12-31", "forecast"),
                  metric("LOW40", 57, "2040-12-31", "forecast"), metric("HIGH40", 68, "2040-12-31", "forecast"), metric("X", 1, "2025-12-31", source="S2")])
KEYS = B["METRIC_KEYS"]


def clock(cid, method, unit="GW", **refs):
    row = dict(clock_id=cid, perspective="Global", geography="Test", market_segment="Test", indicator=cid, unit=unit, method=method,
               latest_factor="", external_year="", external_source_id="", external_note="", story_note="")
    row.update({k: "" for k in KEYS})
    row.update(refs)
    return row


C = pd.DataFrame([
    clock("flow", "stock_flow", latest_metric_id="A", flow_metric_id="B", target_metric_id="T"),
    clock("previous", "stock_previous", latest_metric_id="A", previous_metric_id="P", target_metric_id="T", short_label="Short name"),
    clock("rate", "stock_rate", latest_metric_id="A", growth_metric_id="G", target_metric_id="T"),
    clock("share", "share_pace", unit="percent", latest_metric_id="S", flow_metric_id="R", target_metric_id="T2"),
    clock("done", "achieved", latest_metric_id="DONE", target_metric_id="T"),
    clock("moved", "external", target_metric_id="T", external_year="2035"),
    clock("official", "interp", unit="percent", latest_metric_id="S", target_metric_id="T2", proj_a_low_id="LOW30", proj_a_high_id="HIGH30",
          proj_b_low_id="LOW40", proj_b_high_id="HIGH40"),
    clock("hidden", "stock_flow", latest_metric_id="A", flow_metric_id="X", target_metric_id="T"),
]).fillna("")
out = B["build_clocks"](C, M, {"S1"}).set_index("clock_id")

# 100 now, +10 a year, 150 needed in five years: exactly on time on a straight line
ok(out.required_pace_per_year["flow"] == 10 and out.pace_ratio["flow"] == 1, "needed pace and ratio")
ok(out.arrival_date_straight_line["flow"] == "2030-12-31" and out.years_late_straight_line["flow"] == 0, "straight-line arrival")
ok(out.arrival_year_compound["flow"] == 2029 and out.status["flow"] == "ahead or on time", "compound arrival at 11.1% a year comes earlier")
# 70 three years ago, 100 now: +10 a year, 12.62% a year
ok(abs(out.recent_pace_per_year["previous"] - 10) < 1e-9 and abs(out.recent_growth_pct["previous"] - 12.62) < 0.005, "pace from an earlier stock")
ok(out.short_label["previous"] == "Short name" and out.short_label["flow"] == "flow", "the short label falls back on the indicator")
# 25% growth: last year's step was 20, so 2.5 years to go on a straight line
ok(abs(out.recent_pace_per_year["rate"] - 20) < 1e-9 and out.arrival_year_straight_line["rate"] == 2028, "pace from a growth rate")
# 40% now, +3 points a year, 55% needed: five years, on time, and no compound estimate for a share
ok(out.arrival_date_straight_line["share"] == "2030-12-31" and pd.isna(out.arrival_year_compound["share"]), "share clock")
ok(out.status["done"] == "reached early" and out.reached_date["done"] == "2024-06-30", "a target that was already reached")
ok(out.years_late_external["moved"] == 5 and out.status["moved"] == "late" and pd.isna(out.latest_value["moved"]), "a target that moved, without a dated actual")
# official projections: 53 to 68 reaches 55 after 1.3 years, 46 to 57 after 8.2 years
ok(abs(out.arrival_year_projection_high["official"] - 2031.3) < 0.05 and abs(out.arrival_year_projection_low["official"] - 2038.2) < 0.05, "interpolation between projections")
ok(out.publishable["hidden"] == "no" and out.publishable["flow"] == "yes", "a clock with a non-public source is not public")

paths = B["build_clock_paths"](out.reset_index())
p = paths[paths.clock_id == "flow"].set_index(["path", "year"]).value
ok(p[("needed", 2030)] == 150 and p[("straight line", 2028)] == 130 and p[("straight line", 2040)] == 150, "paths follow the pace and stop at the target")
ok(abs(p[("compound", 2026)] - 100 * (1 + 10 / 90)) < 0.01, "compound path")

# the wind series file is in MW, the timeline in GW
text = pd.DataFrame(columns=["metric_id", "series_id", "period_end", "metric_name", "perspective", "geography", "market_segment", "value", "unit",
                             "scenario", "source_id", "publisher"], dtype=str)
wind = pd.DataFrame(dict(geo=["NL", "NL", "EU27_2020"], technology=["offshore", "onshore", "offshore"], year=[2024, 2024, 2024],
                         capacity_mw=[4747.5, 6954.8, 20688.6], flag=["", "", ""], source_id=["S1", "S1", "S2"]))
eur = pd.DataFrame(columns=["geo", "indicator", "year", "share_pct", "flag", "source_id"], dtype=str)
tl = B["build_timeline"](text, eur, wind, None, pd.DataFrame(dict(source_id=["S1"], publisher=["Tester"])), {"S1"}).set_index("series_id")
ok(len(tl) == 2 and tl.value["NL_OFFSHORE_WIND_GW"] == 4.7475 and tl.unit["NL_ONSHORE_WIND_GW"] == "GW", "wind capacity reaches the timeline in GW, public sources only")

# milestones and the 'before the data start' flag
countries = pd.DataFrame(dict(country="Testland", iso_code="TST", year=range(2010, 2021),
                              solar_share_elec=[0.2, 0.6, 1.1, 2, 3, 4, 5.5, 7, 9, 10.5, 12], wind_share_elec=[3, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7]))
ms = B["build_milestones"](countries, countries.iloc[0:0]).set_index("technology")
ok(ms.year_1pct["solar"] == 2012 and ms.year_5pct["solar"] == 2016 and ms.years_1_to_5pct["solar"] == 4 and ms.year_10pct["solar"] == 2019, "solar milestones")
ok(pd.isna(ms.year_1pct["wind"]) and "before the data start" in ms.note["wind"] and ms.year_5pct["wind"] == 2015, "wind was above 1% when the data start")

# sensitivity: a share that gains exactly one point a year
eur = pd.DataFrame(dict(geo="NL", year=range(2010, 2026), share_pct=[float(v) for v in range(10, 26)]))
mp = pd.DataFrame([dict(metric_id="MM122", value=30.0, period_end="2030-12-31")])
sens, hist = B["build_clock_sensitivity"](eur, mp)
ok(set(sens.pace_points_per_year) == {1.0} and set(sens.first_year_at_target) == {2030} and set(sens.share_in_target_year_pct) == {30.0}, "every window gives the same answer on a straight series")
ok(set(hist.first_year_at_target) == {2030}, "and so does every earlier reading")

# the clock calculation repeated on past data: solar adds exactly 2 TWh a year, wind doubles every year and then falls
past = pd.DataFrame(dict(country="Testland", iso_code="TST", year=range(2009, 2017), electricity_generation=100.0,
                         solar_electricity=[8.0, 10, 12, 14, 16, 18, 20, 22], wind_electricity=[1.0, 2, 4, 8, 16, 32, 64, 60]))
past["solar_share_elec"], past["wind_share_elec"] = past.solar_electricity, past.wind_electricity
cases, falling = B["build_backtest"](past, horizon=5, min_share=1.0, pace_years=1)
q = cases.set_index(["technology", "start_year"])
ok(q.actual_pct_of_straight_line[("solar", 2010)] == 100 and q.pace_multiple[("solar", 2010)] == 1, "steady additions match the straight line")
ok(q.actual_pct_of_compound[("wind", 2010)] == 100 and q.straight_line_twh[("wind", 2010)] == 7, "steady doubling matches compound growth")
ok(len(cases) == 4 and falling == {"solar": 0, "wind": 0}, "only years with a full five years of follow-up count")
cases, falling = B["build_backtest"](past.assign(wind_electricity=[9.0, 8, 7, 6, 5, 4, 3, 2]), horizon=5, min_share=1.0, pace_years=1)
ok(set(cases.technology) == {"solar"} and falling["wind"] == 2, "no case where generation had fallen")

print(f"All {passed} checks passed.")
