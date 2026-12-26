#!/usr/bin/env python3
"""Draw the three overview figures of the README from the public datasets.

Usage (from the repository root):
    python3 analysis/make_figures.py
Reads data/processed and writes figures/*.png. Needs pandas and matplotlib.
Titles describe what is drawn; the findings are in the README captions, because the figures are redrawn when the data change.
"""
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data" / "processed", ROOT / "figures"
INK, GREY, RULE = "#1A1A1A", "#6B6B6B", "#D9D9D9"
ORANGE, BLUE = "#C1550A", "#1F5FA8"
STYLE = {"font.size": 11, "axes.titlesize": 11, "axes.labelsize": 11, "legend.fontsize": 10, "xtick.labelsize": 9, "ytick.labelsize": 9,
         "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titleweight": "normal",
         "legend.frameon": False, "xtick.direction": "out", "ytick.direction": "out", "savefig.dpi": 200, "savefig.bbox": "tight"}
LAST_YEAR_ON_AXIS = 2047    # later arrival years are drawn at the right edge with the year written next to them


def clock_delays(data=DATA):
    """One row per public clock: the target year and every estimate of the year in which the target is reached."""
    plt.rcParams.update(STYLE)
    c = pd.read_csv(data / "transition_clocks_public.csv")
    rows = []
    for r in c.itertuples():
        est = []
        if isinstance(r.reached_date, str) and r.reached_date:
            est.append(("reached", int(r.reached_date[:4])))
        for kind, v in (("straight", r.arrival_year_straight_line), ("compound", r.arrival_year_compound), ("other", r.arrival_year_external),
                        ("other", r.arrival_year_projection_high), ("other", r.arrival_year_projection_low)):
            if pd.notna(v):
                est.append((kind, int(v)))
        rows.append((r.short_label, int(r.target_year), est))
    rows.sort(key=lambda t: (max([y for _, y in t[2]], default=9999), t[1]))
    marks = {"straight": dict(marker="o", ms=7, mfc=ORANGE, mec=ORANGE), "compound": dict(marker="D", ms=6, mfc=BLUE, mec=BLUE),
             "other": dict(marker="s", ms=6.5, mfc="white", mec=INK, mew=1.3), "reached": dict(marker="*", ms=12, mfc=INK, mec=INK)}
    edge = LAST_YEAR_ON_AXIS + 1.5
    fig, ax = plt.subplots(figsize=(7.08, 0.33 * len(rows) + 1.7), layout="constrained")
    for i, (label, target, est) in enumerate(rows):
        xs = [y if y <= LAST_YEAR_ON_AXIS else edge for _, y in est]
        if xs:
            ax.plot([min(xs + [target]), max(xs + [target])], [i, i], color=RULE, lw=2, zorder=1, solid_capstyle="butt")
        else:
            ax.text(target + 0.8, i, "no recent pace known", color=GREY, fontsize=10, va="center")
        ax.plot([target], [i], ls="none", marker="|", ms=14, mew=2.2, color=INK, zorder=4)
        late = [str(y) if y <= 2100 else "after 2100" for _, y in est if y > LAST_YEAR_ON_AXIS]
        for (kind, y), x in zip(est, xs):
            ax.plot([x], [i], ls="none", zorder=3, **marks[kind])
        if late:
            ax.text(edge + 0.9, i, " / ".join(late), color=INK, fontsize=10, va="center")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_ylim(len(rows) - 0.4, -0.6)
    first = min(min([t] + [y for _, y in e]) for _, t, e in rows)
    ax.set_xlim(first - 1.5, edge + 7.5)
    ax.set_xticks(range(2025, LAST_YEAR_ON_AXIS, 5))
    ax.grid(axis="x", color=RULE, lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    fig.suptitle("Target year and the year each target is reached at the recent pace", x=0.02, ha="left", fontsize=11)
    handles = [Line2D([], [], ls="none", marker="|", ms=12, mew=2.2, color=INK, label="Target year"),
               Line2D([], [], ls="none", label="Reached if the latest yearly amount continues", **marks["straight"]),
               Line2D([], [], ls="none", label="Reached if the latest growth rate continues", **marks["compound"]),
               Line2D([], [], ls="none", label="Year from another source or official projection", **marks["other"]),
               Line2D([], [], ls="none", label="Already reached", **marks["reached"])]
    fig.legend(handles=handles, loc="outside lower center", ncols=2)
    return fig


def growth_ceilings(data=DATA):
    """Per year: the number of countries whose solar or wind growth is at or above each ceiling from the literature."""
    plt.rcParams.update(STYLE)
    c = pd.read_csv(data / "growth_ceiling_counts_public.csv")
    c = c[c.year >= 2010]
    c = c[c.countries_with_data >= 0.9 * c.groupby("technology").countries_with_data.transform("max")]   # drop years that are not yet complete
    ramps = {"solar": ("#C97B1A", "#4A2800"), "wind": ("#4A8CC7", "#0B2E52")}
    tops = {t: c[c.technology == t].countries_at_or_above.max() * 1.1 + 1 for t in ("solar", "wind")}
    fig, axes = plt.subplots(2, 1, figsize=(7.08, 5.8), sharex=True, layout="constrained", gridspec_kw={"height_ratios": [tops["solar"] + 1, tops["wind"] + 1]})
    for ax, tech in zip(axes, ("solar", "wind")):
        d = c[c.technology == tech]
        levels = sorted(d.threshold.unique())
        cmap = LinearSegmentedColormap.from_list(tech, ramps[tech])
        ends = []
        for j, lv in enumerate(levels):
            s = d[d.threshold == lv].sort_values("year")
            col = cmap(j / max(1, len(levels) - 1))
            ax.plot(s.year, s.countries_at_or_above, color=col, lw=1.8, marker="o", ms=3.5)
            ends.append([float(s.countries_at_or_above.iloc[-1]), f"{lv:g}% or more", col])
        gap, at = 0.075 * tops[tech], None
        for e in sorted(ends, key=lambda e: e[0]):          # keep the labels at the line ends apart
            at = e[0] if at is None else max(e[0], at + gap)
            ax.text(d.year.max() + 0.35, at, e[1], color=e[2], fontsize=11, va="center")
        n = int(d.countries_with_data.max())
        ax.set_title(f"{tech.capitalize()} (of {n} countries)")
        ax.set_ylim(-1, tops[tech])
        ax.yaxis.set_major_locator(MultipleLocator(5))
        ax.grid(axis="y", color=RULE, lw=0.6)
        ax.set_axisbelow(True)
        ax.set_xlim(2009.5, d.year.max() + 3.6)
        ax.set_xticks(range(2010, int(d.year.max()) + 1, 2))
    axes[0].text(2010, tops["solar"] * 0.93, "Level: generation added per year as percent\nof all generation, three-year mean", color=GREY, fontsize=10, va="top")
    fig.supylabel("Number of countries at or above the level", fontsize=11)
    fig.suptitle("Countries adding solar or wind at or above growth ceilings from the literature", x=0.02, ha="left", fontsize=11)
    return fig


def lead_times(data=DATA):
    """Lead times on one scale of years: ranges as bars, single values as dots, a change over time as an arrow."""
    plt.rcParams.update(STYLE)
    d = pd.read_csv(data / "lead_times_public.csv")
    d["end"] = d.item.str.extract(r"\((low|high) end\)$")[0].fillna("")
    d["base"] = d.item.str.replace(r" \((low|high) end\)$", "", regex=True)
    rows = []
    for (base, where), g in d.groupby(["base", "where"], sort=False):
        place = where.split(" (")[0]
        label = base[:1].upper() + base[1:] + ("" if place == "Global" or place in base else f", {place}")
        g = g.sort_values("period")
        shape = "range" if set(g.end) == {"low", "high"} else ("trend" if len(g) > 1 else "single")
        rows.append(dict(label=textwrap.fill(label, 44), kind=g.kind.iloc[0], shape=shape, values=list(g.value_years), periods=[str(p) for p in g.period]))
    rows.sort(key=lambda r: max(r["values"]))
    look = {"official source": dict(color=BLUE, marker="o", ms=7), "academic": dict(color=ORANGE, marker="D", ms=6.5)}
    fig, ax = plt.subplots(figsize=(7.08, 0.44 * len(rows) + 1.4), layout="constrained")
    for i, r in enumerate(rows):
        k, v = look[r["kind"]], r["values"]
        if r["shape"] == "range":
            ax.plot([min(v), max(v)], [i, i], color=k["color"], lw=5, solid_capstyle="butt", zorder=2)
        elif r["shape"] == "trend":
            ax.annotate("", xy=(v[-1], i), xytext=(v[0], i), arrowprops=dict(arrowstyle="-|>", color=k["color"], lw=1.6, shrinkA=4, shrinkB=4), zorder=2)
            ax.plot(v, [i] * len(v), ls="none", zorder=3, mfc=k["color"], mec=k["color"], marker=k["marker"], ms=k["ms"] - 2)
            ax.text(v[0], i - 0.34, r["periods"][0], color=GREY, fontsize=10, ha="center", va="bottom")
            ax.text(v[-1], i - 0.34, r["periods"][-1], color=GREY, fontsize=10, ha="center", va="bottom")
        else:
            ax.plot([0, v[0]], [i, i], color=RULE, lw=1.4, zorder=1)
            ax.plot(v, [i], ls="none", zorder=3, mfc=k["color"], mec=k["color"], marker=k["marker"], ms=k["ms"])
    ax.set_yticks(range(len(rows)), [r["label"] for r in rows])
    ax.set_ylim(len(rows) - 0.4, -0.8)
    ax.set_xlim(0, max(max(r["values"]) for r in rows) + 1)
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.grid(axis="x", color=RULE, lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Years")
    ax.set_title("Lead times in official sources and in the literature")
    handles = [Line2D([], [], color=BLUE, lw=5, label="Official source: range from low to high"),
               Line2D([], [], ls="none", mfc=BLUE, mec=BLUE, marker="o", ms=7, label="Official source: single value"),
               Line2D([], [], ls="none", mfc=ORANGE, mec=ORANGE, marker="D", ms=6.5, label="Academic study: average")]
    fig.legend(handles=handles, loc="outside lower center", ncols=2)
    return fig


FIGURES = {"clock_delays.png": clock_delays, "growth_ceilings.png": growth_ceilings, "lead_times.png": lead_times}


def main():
    OUT.mkdir(exist_ok=True)
    for name, draw in FIGURES.items():
        fig = draw()
        fig.savefig(OUT / name)
        plt.close(fig)
        print("wrote", OUT / name)


if __name__ == "__main__":
    main()
