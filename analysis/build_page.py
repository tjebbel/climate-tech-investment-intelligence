"""Build the interactive page in English and Dutch from the public files.

Run from the repository root:
    python3 analysis/build_page.py           # write docs/index.html and docs/nl/index.html
    python3 analysis/build_page.py --check   # fail when a page is behind the data
Each page is one file without external scripts. Change the data,
analysis/page_template.html or analysis/page_text.json, never the pages themselves.
"""
from pathlib import Path
import base64
import json
import re
import sys

import pandas as pd

from build_public_datasets import OWID_SOURCE, tdec

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"
PAGES = {"en": ROOT / "docs" / "index.html", "nl": ROOT / "docs" / "nl" / "index.html"}
FONT = ROOT / "analysis" / "fonts" / "overpass-latin.woff2"      # SIL Open Font License, see OFL.txt beside it
METRICS = {"needs_all": "MM358", "needs_wind": "MM359", "needs_grid": "MM360", "invested": "MM356", "needed": "MM357",
           "queue": "MM310", "queue_new": "MM338", "queue_done": "MM339",
           "queue_before": "MM306", "queue_other": "MM379", "queue_mw": "MM311", "queue_mw_before": "MM307",
           "project_low": "MM201", "project_high": "MM202", "grid_low": "MM199", "grid_high": "MM200"}
CLOCK_FIELDS = ["clock_id", "perspective", "market_segment", "indicator", "short_label", "unit", "latest_value", "latest_date",
                "target_value", "target_year", "required_pace_per_year", "recent_pace_per_year", "recent_growth_pct",
                "arrival_year_straight_line", "arrival_year_compound", "arrival_year_earliest", "arrival_year_latest",
                "years_late_straight_line", "years_late_compound", "years_late_earliest", "years_late_latest",
                "external_note", "source_ids"]


def clean(value):
    if pd.isna(value):
        return None
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value.item() if hasattr(value, "item") else value


def read_data():
    clocks = pd.read_csv(OUT / "transition_clocks_public.csv")
    paths = pd.read_csv(OUT / "clock_paths_public.csv")
    experts = pd.read_csv(OUT / "expert_outlooks_public.csv")
    ceilings = pd.read_csv(OUT / "growth_ceiling_counts_public.csv")
    metrics = pd.read_csv(OUT / "market_metrics_public.csv").set_index("metric_id")
    sources = pd.read_csv(ROOT / "data" / "raw" / "source_register.csv").set_index("source_id")
    data = {"clocks": [{f: clean(getattr(r, f)) for f in CLOCK_FIELDS} for r in clocks.itertuples()],
            "paths": {}, "experts": {}, "counts": {}}
    for c in data["clocks"]:      # the date as calendar time, for the pace slider
        c["t0"] = round(tdec(c["latest_date"]), 4) if c["latest_date"] else None
    for (cid, kind), g in paths.groupby(["clock_id", "path"]):
        # x = 2025 is the end of 2025, so a reading from November 2026 sits just before 2026
        data["paths"].setdefault(cid, {})[kind] = [[clean(round(tdec(d) - 1, 3)), clean(v)] for d, v in zip(g.date, g.value)]
    for r in experts[experts.compare_clock_id.notna()].itertuples():
        data["experts"].setdefault(r.compare_clock_id, []).append({"id": r.outlook_id, "body": r.body, "text": r.statement, "link": clean(r.link)})
    for tech, bench in (("solar", "B07"), ("wind", "B06")):
        g = ceilings[(ceilings.technology == tech) & (ceilings.benchmark_id == bench) & ceilings.year.between(2005, 2024)]
        data["counts"][tech] = [[int(y), int(n)] for y, n in zip(g.year, g.countries_at_or_above)]
    cases = pd.read_csv(OUT / "method_backtest_public.csv")
    for c in data["clocks"]:      # how much faster, and how often countries sped up as much with solar or wind
        need, pace = c["required_pace_per_year"], c["recent_pace_per_year"]
        c["times"] = round(need / pace, 3) if need and pace else None
        alike = c.pop("market_segment") == "Renewable generation" and c["unit"] == "GW" and (c["times"] or 0) > 1.05
        c["chance"] = round(100 * float((cases.pace_multiple >= need / pace).mean())) if alike else None
    tests = pd.read_csv(OUT / "method_backtest_summary_public.csv").query("test == 'main'").set_index("technology")
    main_test = tests.loc["solar and wind"]
    bins = lambda s: s.clip(upper=255).floordiv(10).value_counts().reindex(range(26), fill_value=0).astype(int).tolist()   # the last bin is 250% and more
    data["past"] = {"n": int(main_test.cases), "countries": int(main_test.countries), "line": round(main_test.median_pct_of_straight_line),
                    "compound": round(main_test.median_pct_of_compound), "low": round(main_test.p10_pct_of_straight_line),
                    "high": round(main_test.p90_pct_of_straight_line), "solar": round(tests.median_pct_of_straight_line["solar"]),
                    "wind": round(tests.median_pct_of_straight_line["wind"]), "two": round(main_test.pace_doubled_pct),
                    "five": round(main_test.pace_times_five_pct), "first": int(cases.start_year.min()), "last": int(cases.end_year.max()),
                    "bins_line": bins(cases.actual_pct_of_straight_line), "bins_compound": bins(cases.actual_pct_of_compound)}
    now = clocks.set_index("clock_id")
    data["revisions"] = [dict(id=r.clock_id, line=[clean(r.straight_line_before), clean(now.arrival_year_straight_line[r.clock_id])],
                              compound=[clean(r.compound_before), clean(now.arrival_year_compound[r.clock_id])])
                         for r in pd.read_csv(ROOT / "data" / "raw" / "clock_revisions.csv").itertuples()]
    data["metrics"] = {k: clean(metrics.metric_value[v]) for k, v in METRICS.items()}
    used = {s for c in data["clocks"] for s in c["source_ids"].split(";")} | {metrics.source_id[v] for v in METRICS.values()} | {OWID_SOURCE}
    public = set(sources.index[sources.publicly_publishable == "yes"])
    assert used <= public, f"sources that are not publishable: {sorted(used - public)}"
    data["sources"] = {s: {"name": f"{sources.publisher[s]}: {sources.document_title[s]}", "url": sources.url[s]} for s in sorted(used)}
    return data


def render(data, text, template):
    data = json.loads(json.dumps(data))
    if text["lang"] == "nl":      # every clock and statement needs a translation, so that nothing stays in English unnoticed
        for c in data["clocks"]:
            c["short_label"], c["indicator"], note = text["clocks"][c["clock_id"]]
            assert (note is None) == (c["external_note"] is None), f"note of {c['clock_id']} is missing or extra in page_text.json"
            c["external_note"] = note
        for statements in data["experts"].values():
            for e in statements:
                e["text"] = text["experts_nl"][e["id"]]
    assert set(text["changes"]) == {r["id"] for r in data["revisions"]}, "page_text.json: changes do not match clock_revisions.csv"
    words = {k: v for k, v in text.items() if k not in ("clocks", "experts_nl")}
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    text = dict(text, font=base64.b64encode(FONT.read_bytes()).decode())
    page = template.replace("/*DATA*/null", dump(data)).replace("/*TEXT*/null", dump(words))
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: text[m.group(1)].replace("&", "&amp;").replace('"', "&quot;"), page)
    return page


def main():
    data = read_data()
    texts = json.loads((ROOT / "analysis" / "page_text.json").read_text(encoding="utf-8"))
    template = (ROOT / "analysis" / "page_template.html").read_text(encoding="utf-8")
    assert template.count("/*DATA*/null") == 1 and template.count("/*TEXT*/null") == 1
    for lang, target in PAGES.items():
        page, name = render(data, texts[lang], template), target.relative_to(ROOT)
        if "--check" in sys.argv:
            if not target.exists() or target.read_text(encoding="utf-8") != page:
                sys.exit(f"{name} is behind the data: run python3 analysis/build_page.py")
            print(f"{name} is up to date")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page, encoding="utf-8")
            print(f"{name}: {len(data['clocks'])} clocks, {sum(map(len, data['experts'].values()))} expert statements, {len(data['sources'])} sources")


if __name__ == "__main__":
    main()
