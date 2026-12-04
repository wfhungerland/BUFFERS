"""Paper figures in the style of the Makrowolf monitor (see scripts/mw_style.py).

Run from repository root: python3 scripts/figures_mw.py
Output: figures/<name>.pdf and .png (latex/figures links to figures/).
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, "scripts")
import mw_style as s  # noqa: E402
import okun_gap as og  # noqa: E402
import reform_v3 as r  # noqa: E402

OUT = "figures"


def data_cuts():
    dep, _ = og.ba_rates()
    u = pd.Series(dep).sort_index()
    it = r.items()
    cut = it.direction.isin(["cut", "deregulation"])
    core = it[(it.target == "core") & cut].groupby("year")["size"].max()
    gmin = it[(it.area == "g") & cut].groupby("year")["size"].max()
    return u, core, gmin[gmin.index >= 2005]


def fig1_timeline():
    u, core, gmin_post = data_cuts()
    uu = u.loc[1965:2025]
    last = uu.index.max()
    fig, ax = plt.subplots(figsize=(s.W, 3.0))
    ax.axvspan(2004.5, 2026.4, color=s.BAND, lw=0, zorder=0)
    ax.plot(uu.index, uu.values, color=s.INK, lw=1.4, zorder=2)
    yv = lambda y: u.get(y, u.loc[last])  # noqa: E731
    for y in core.index:
        ax.plot(y, yv(y), "o", ms=6, color=s.INK, mec="white", mew=1.0, zorder=4)
    for y in gmin_post.index:
        ax.plot(min(y, last + 0.6), yv(y), "o", ms=6, color="white", mec=s.INK, mew=1.2, zorder=4)
    ax.set_xlim(1964, 2026.4)
    ax.set_ylim(0, 15)
    s.unit_ticks(ax, [0, 5, 10, 15], "%", fmt="{:g}")
    ax.set_xticks([1970, 1980, 1990, 2000, 2010, 2020])
    s.zero_line(ax)
    s.end_label(ax, last + 0.6, uu.loc[last], f"{uu.loc[last]:.1f}%", "Unemployment\nrate", s.INK, dx=2.5, dy=-1.5)
    s.period_note(ax, 1966, "Until 2003: core cut in 12 years, mostly after unemployment rose", y=1.015, ha="left")
    s.period_note(ax, 2005.3, "Since 2005: core cut once", y=1.015, ha="left")
    s.colour_legend(ax, [("dot", "Core cut", s.INK), ("open", "Cut to minimum income support", s.INK)], y=1.09)
    s.save(fig, f"{OUT}/fig1_timeline")
    plt.close(fig)


def fig2_oecd():
    import xc_analysis as xa
    d, _ = xa.build()
    bins = [-np.inf, -1, 0, 1, 2, np.inf]
    labels = ["below -1", "-1 to 0", "0 to 1", "1 to 2", "above 2"]
    fig, ax = plt.subplots(figsize=(s.W, 2.8))
    series = (("imf_core_lib", "IMF: liberalisation of dismissal protection or benefits, 1973-2013", s.INK, (1973, 2013)),
              ("epl_fall", "OECD: index for regular contracts falls by more than 0.05, 1986-2025", s.GREY, (1986, 2025)))
    ns = []
    for k, (col, lab, c, (a, b)) in enumerate(series):
        z = d[(d.year >= a) & (d.year <= b)].dropna(subset=[col, "du3"]).copy()
        z["bin"] = pd.cut(z.du3, bins, labels=labels)
        g = z.groupby("bin", observed=True)[col].agg(["mean", "count"])
        se = np.sqrt(g["mean"] * (1 - g["mean"]) / g["count"])
        x = np.arange(len(g)) + (k - 0.5) * 0.36
        ax.bar(x, 100 * g["mean"], width=0.34, color=c, zorder=2)
        ns.append(list(g["count"]))
        lo = np.minimum(196 * se, 100 * g["mean"])
        ax.errorbar(x, 100 * g["mean"], yerr=[lo, 196 * se], fmt="none", ecolor=s.TEXT, lw=0.7, capsize=2, zorder=3)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([f"{lab}\nn = {a} | {b}" for lab, a, b in zip(labels, *ns)])
    ax.set_xlabel("Change in the unemployment rate over the previous three years, percentage points\n"
                  "(n: country-years, IMF | OECD)", fontsize=8)
    ax.set_ylim(0, 22)
    s.unit_ticks(ax, [0, 5, 10, 15, 20], "%")
    s.zero_line(ax)
    s.colour_legend(ax, [("bar", series[0][1], s.INK)], y=1.1)
    s.colour_legend(ax, [("bar", series[1][1], s.GREY)], y=1.02)
    s.save(fig, f"{OUT}/fig2_oecd")
    plt.close(fig)


def fig3_salience():
    dep, _ = og.ba_rates()
    pb = pd.read_csv("results/politbarometer.csv", index_col=0)
    z = pd.DataFrame({"u": pd.Series(dep), "s": pb.unemployment}).dropna().loc[1986:2024]
    fig, ax = plt.subplots(figsize=(s.W, 3.0))
    pre, post = z[z.index < 2005], z[z.index >= 2005]
    m = np.polyfit(z.u, z.s, 1)
    xs = np.linspace(z.u.min() - 0.3, z.u.max() + 0.3, 10)
    ax.plot(xs, np.polyval(m, xs), color=s.GREY, lw=0.8, ls="--", zorder=1)
    ax.plot(pre.u, pre.s, "o", ms=5, color=s.INK, mec="white", mew=0.6, ls="", zorder=3)
    ax.plot(post.u, post.s, "o", ms=5, color="white", mec=s.INK, mew=1.0, ls="", zorder=3)
    for y in (1990, 1993, 1998, 2003, 2005, 2009, 2015, 2019, 2024):
        off = {1990: (-6, 4), 1993: (6, -8), 1998: (-6, 0), 2003: (6, -9), 2019: (-6, 6), 2024: (7, 5)}.get(y, (5, 2))
        ax.annotate(str(y), (z.u[y], z.s[y]), xytext=off, textcoords="offset points", fontsize=7, color=s.TEXT,
                    ha="right" if off[0] < 0 else "left", path_effects=s.halo(), zorder=4)
    ax.set_xlim(3, 14)
    ax.set_ylim(0, 95)
    s.unit_ticks(ax, [0, 20, 40, 60, 80], "%")
    s.unit_ticks(ax, [4, 6, 8, 10, 12, 14], "%", axis="x")
    ax.set_xlabel("Registered unemployment rate", fontsize=8)
    ax.set_ylabel("Name unemployment as a top problem", fontsize=8)
    s.zero_line(ax)
    s.colour_legend(ax, [("dot", "1986-2004", s.INK), ("open", "2005-2024", s.INK)], y=1.03)
    s.save(fig, f"{OUT}/fig3_salience")
    plt.close(fig)


def fig4_judgements():
    pb = pd.read_csv("results/politbarometer.csv", index_col=0)
    fig, ax = plt.subplots(figsize=(s.W, 2.9))
    for x0, x1 in ((1992, 1993), (2001, 2005), (2022, 2024)):
        ax.axvspan(x0, x1, color=s.BAND, zorder=0, lw=0)
    for col, lab, c, dy in (("own_net", "Own economic\nsituation", s.INK, 0), ("country_net", "Economic situation\nin Germany", s.GREY, 0)):
        ser = pb[col].dropna()
        ax.plot(ser.index, ser.values, color=c, lw=1.5 if c == s.INK else 1.3, zorder=2)
        s.end_label(ax, ser.index.max(), ser.iloc[-1], f"{ser.iloc[-1]:+.0f}", lab, c, dx=1.5, dy=dy)
    ax.plot([2024], [pb.own_net[2024]], "o", ms=5, color=s.INK, mec="white", mew=0.8, zorder=3)
    for y in (1993, 2003):
        ax.plot([y], [pb.own_net[y]], "o", ms=5, color=s.INK, mec="white", mew=0.8, zorder=3)
        ax.annotate(f"{pb.own_net[y]:+.0f}", (y, pb.own_net[y]), xytext=(0, 7), textcoords="offset points",
                    ha="center", fontsize=7.5, color=s.INK, fontweight="bold")
    ax.axvline(1990.5, color=s.GREY, lw=0.6, ls=":")
    s.period_note(ax, 1990.5, "West Germany | Germany", y=1.01)
    ax.set_xlim(1976, 2025.5)
    ax.set_ylim(-68, 80)
    s.unit_ticks(ax, [-60, -40, -20, 0, 20, 40, 60], "points", fmt="{:+g}")
    ax.set_yticklabels([lab.replace("+0", "0") for lab in [t.get_text() for t in ax.get_yticklabels()]])
    ax.set_xticks([1980, 1990, 2000, 2010, 2020])
    s.zero_line(ax)
    s.save(fig, f"{OUT}/fig4_judgements")
    plt.close(fig)


def fig5_parliament():
    dep, _ = og.ba_rates()
    pm = pd.read_csv("results/plenum_topics.csv", index_col=0)
    z = pd.DataFrame({"u": pd.Series(dep), "a": pm.unemployment}).loc[1950:2025].diff().dropna()
    fig, ax = plt.subplots(figsize=(s.W, 3.0))
    items = []
    for (a, b), filled, ls, lab in (((1951, 2002), True, "-", "1951-2002"), ((2003, 2025), False, "--", "2003-2025")):
        x = z.loc[a:b]
        m = np.polyfit(x.u, x.a, 1)
        ax.plot(x.u, x.a, "o", ms=4.5, ls="", color=s.INK if filled else "white", mec=s.INK, mew=0.6 if filled else 1.0, zorder=3)
        xs = np.linspace(x.u.min(), x.u.max(), 10)
        ax.plot(xs, np.polyval(m, xs), color=s.INK, lw=1.1, ls=ls, zorder=2)
        items.append(("dot" if filled else "open", f"{lab}: slope {m[0]:.0f}", s.INK))
    ax.axhline(0, color=s.INK, lw=0.6)
    ax.axvline(0, color=s.INK, lw=0.6)
    ax.set_xlabel("Change in the unemployment rate, percentage points", fontsize=8)
    ax.set_ylabel("Change in attention, mentions per million words", fontsize=8)
    s.colour_legend(ax, items, y=1.03)
    s.save(fig, f"{OUT}/fig5_parliament")
    plt.close(fig)


def figA1_speccurve():
    sc = pd.read_csv("results/reform_speccurve.csv")
    sc["z"] = sc.b / sc.se
    q = sc.sort_values("b").reset_index(drop=True)
    q.index = q.index + 1
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(s.W, 4.2), sharex=True, gridspec_kw={"height_ratios": [2.2, 1.6], "hspace": 0.1})
    ax.vlines(q.index, q.b - 1.96 * q.se, q.b + 1.96 * q.se, color="#d0d0d0", lw=1, zorder=1)
    sig = q.z > 1.96
    ax.plot(q.index[sig], q.b[sig], "o", ms=3, ls="", color=s.INK, zorder=3)
    ax.plot(q.index[~sig], q.b[~sig], "o", ms=3, ls="", color="white", mec=s.INK, mew=0.7, zorder=3)
    s.zero_line(ax)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", labelbottom=False)
    ax.set_ylabel("Coefficient on rising unemployment", fontsize=8)
    s.colour_legend(ax, [("dot", "p < 0.05", s.INK), ("open", "not significant at 5%", s.INK)], y=1.03)
    rows = [("controls", "none"), ("controls", "fiscal"), ("controls", "political"), ("controls", "both"),
            ("period", "pre2005"), ("measure", "dilo"), ("k", 1), ("k", 4)]
    labels = ["no controls", "fiscal controls", "political controls", "fiscal + political", "1968-2004 only", "ILO rate",
              "1-year change", "4-year change"]
    for i, (col, val) in enumerate(rows):
        m = q[col] == val
        bx.scatter(q.index[m], [i] * m.sum(), s=6, color=s.INK, marker="|", lw=0.8)
    bx.set_yticks(range(len(labels)))
    bx.set_yticklabels(labels, fontsize=7.5, color=s.TEXT)
    bx.invert_yaxis()
    bx.grid(False)
    bx.spines["bottom"].set_visible(False)
    bx.set_xlabel("Specifications, sorted by coefficient", fontsize=8)
    bx.set_xlim(0, len(q) + 1)
    s.save(fig, f"{OUT}/figA1_speccurve")
    plt.close(fig)


def figA2_topics():
    from plenum_topics import GROUPS
    pl = pd.read_csv("results/plenum_topics.csv", index_col=0).loc[1950:2025]
    ren = {"Economy as outcome": "Economic outcomes", "Labour against capital": "Labour versus capital",
           "Supply side and location": "Location, competitiveness,\nbureaucracy"}
    g = pd.DataFrame({ren.get(k, k): pl[v].sum(axis=1) for k, v in GROUPS.items()}).rolling(3, center=True, min_periods=2).mean()
    keep = {"Economic outcomes": (s.INK, "-"), "Labour versus capital": (s.GREY, "-"),
            "Location, competitiveness,\nbureaucracy": (s.INK, "--")}
    fig, ax = plt.subplots(figsize=(s.W, 2.8))
    for k, (c, ls) in keep.items():
        ax.plot(g.index, g[k], color=c, lw=1.4, ls=ls)
    s.end_labels(ax, [(g.index.max(), g[k].iloc[-1], f"{g[k].iloc[-1]:.0f}", k, c) for k, (c, ls) in keep.items()], gap=200)
    ax.set_xlim(1950, 2025.5)
    ax.set_xticks([1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020])
    ax.set_ylim(0, 900)
    s.unit_ticks(ax, [0, 200, 400, 600, 800], "per million words", fmt="{:,.0f}")
    s.zero_line(ax)
    s.save(fig, f"{OUT}/figA2_topics")
    plt.close(fig)


if __name__ == "__main__":
    for f in (fig1_timeline, fig2_oecd, fig3_salience, fig4_judgements, fig5_parliament, figA1_speccurve, figA2_topics):
        f()
