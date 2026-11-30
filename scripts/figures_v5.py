"""Figures for the paper, version 5 (PDF for LaTeX, PNG for preview).

fig1_timeline: registered unemployment rate in Germany 1965-2025 with the years of enacted core cuts.
fig2_oecd: share of country-years with a core liberalisation, by the rise in unemployment over three years (21 OECD countries).
fig3_salience: unemployment named as a top problem against the unemployment rate, 1986-2024.
fig4_judgements: own and national economic situation, net balance, 1977-2024.
fig5_parliament: annual change in parliamentary attention to unemployment against the change in the unemployment rate,
                 1951-2002 and 2003-2025, with fitted lines.
figA1_speccurve, figA2_topics: appendix.
Run from repository root: python3 scripts/figures_v5.py
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
import okun_gap as og  # noqa: E402
import reform_v3 as r  # noqa: E402

BLUE, ORANGE, GREY, INK, INK2, GRID = "#257de0", "#f47230", "#9a9a9a", "#191919", "#5a5a5a", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 9, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlesize": 9, "legend.frameon": False, "legend.fontsize": 8})
W = 6.3  # inches, text width


def style(ax):
    ax.grid(axis="y", color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=2.5)


def save(fig, name):
    fig.savefig(f"figures/{name}.pdf", bbox_inches="tight")
    fig.savefig(f"figures/{name}.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig1():
    dep, _ = og.ba_rates()
    u = pd.Series(dep).sort_index().loc[1965:2025]
    it = r.items()
    core = it[(it.target == "core") & (it.direction.isin(["cut", "deregulation"]))]
    yrs = core.groupby("year")["size"].max()
    fig, ax = plt.subplots(figsize=(W, 2.9))
    ax.plot(u.index, u.values, color=BLUE, lw=1.8)
    top = 14.3
    for y, sz in yrs.items():
        ax.vlines(y, 0, top, color=ORANGE, lw=0.6 + 0.5 * sz, alpha=0.35 + 0.15 * sz, zorder=0)
    ax.set_ylim(0, 15)
    ax.set_xlim(1964, 2027)
    ax.set_ylabel("Registered unemployment rate (%)")
    style(ax)
    ax.annotate("Unemployment rate", (2009.5, 9.6), color=BLUE, fontsize=8, ha="left")
    ax.annotate("Orange lines: years with a cut to core\nlabour-market protection (width: size)", (1964.8, 13.4),
                color=ORANGE, fontsize=8, ha="left", va="center", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    ax.annotate("2019: narrow rule\nfor bank risk-takers", (2019, 5.0), xytext=(2008.5, 2.0), fontsize=7, color=INK2,
                arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.6})
    save(fig, "fig1_timeline")


def fig2():
    import xc_analysis as xa
    d, _ = xa.build()
    bins = [-np.inf, -1, 0, 1, 2, np.inf]
    labels = ["below -1", "-1 to 0", "0 to 1", "1 to 2", "above 2"]
    fig, ax = plt.subplots(figsize=(W, 2.7))
    for k, (col, lab, colr, (a, b)) in enumerate((("imf_core_lib", "Liberalisation of dismissal protection or benefits (IMF, 1973-2013)", BLUE, (1973, 2013)),
                                                   ("epl_fall", "Fall in the OECD protection index, regular contracts (1986-2025)", ORANGE, (1986, 2025)))):
        z = d[(d.year >= a) & (d.year <= b)].dropna(subset=[col, "du3"]).copy()
        z["bin"] = pd.cut(z.du3, bins, labels=labels)
        g = z.groupby("bin", observed=True)[col].agg(["mean", "count"])
        se = np.sqrt(g["mean"] * (1 - g["mean"]) / g["count"])
        x = np.arange(len(g)) + (k - 0.5) * 0.36
        ax.bar(x, 100 * g["mean"], width=0.34, color=colr, label=lab)
        lo = np.minimum(196 * se, 100 * g["mean"])
        ax.errorbar(x, 100 * g["mean"], yerr=[lo, 196 * se], fmt="none", ecolor=INK2, lw=0.7, capsize=2)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_xlabel("Change in the unemployment rate over the previous three years (percentage points)")
    ax.set_ylabel("Share of country-years (%)")
    ax.set_ylim(0, 22)
    ax.legend(loc="upper left")
    style(ax)
    save(fig, "fig2_oecd")


def fig3():
    dep, _ = og.ba_rates()
    pb = pd.read_csv("results/politbarometer.csv", index_col=0)
    z = pd.DataFrame({"u": pd.Series(dep), "s": pb.unemployment}).dropna().loc[1986:2024]
    fig, ax = plt.subplots(figsize=(W, 3.0))
    pre, post = z[z.index < 2005], z[z.index >= 2005]
    ax.scatter(pre.u, pre.s, s=14, color=BLUE, label="1986-2004")
    ax.scatter(post.u, post.s, s=14, color=ORANGE, label="2005-2024")
    m = np.polyfit(z.u, z.s, 1)
    xs = np.linspace(z.u.min() - 0.3, z.u.max() + 0.3, 10)
    ax.plot(xs, np.polyval(m, xs), color=GREY, lw=0.8, ls="--", zorder=0)
    for y in (1990, 1993, 1998, 2003, 2005, 2009, 2015, 2019, 2024):
        ax.annotate(str(y), (z.u[y], z.s[y]), xytext=(4, 2), textcoords="offset points", fontsize=7, color=INK2)
    ax.set_xlabel("Registered unemployment rate (%)")
    ax.set_ylabel("Name unemployment as a top problem (%)")
    ax.set_ylim(0, 95)
    ax.legend(loc="upper left")
    style(ax)
    save(fig, "fig3_salience")


def fig4():
    pb = pd.read_csv("results/politbarometer.csv", index_col=0)
    fig, ax = plt.subplots(figsize=(W, 2.9))
    for col, lab, c in (("own_net", "Own economic situation", ORANGE), ("country_net", "Economic situation in Germany", BLUE)):
        s = pb[col].dropna()
        ax.plot(s.index, s.values, color=c, lw=1.6)
        ax.annotate(lab, (s.index.max() + 0.6, s.iloc[-1]), fontsize=8, color=c, va="center")
    ax.axhline(0, color=INK2, lw=0.6)
    ax.axvline(1990.5, color=GREY, lw=0.6, ls=":")
    ax.annotate("West Germany | Germany", (1990.5, 74), ha="center", fontsize=7, color=INK2)
    for y in (1982, 1993, 2003, 2024):
        ax.plot([y, y], [pb.country_net[y], pb.own_net[y]], color=GREY, lw=0.6, ls="-", zorder=0)
    ax.annotate("2024: own +49,\ncountry -26", (2024, -26), xytext=(2011, -52), fontsize=7, color=INK2,
                arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.6})
    ax.annotate("2003: own +32,\ncountry -59", (2003, -59), xytext=(2005.5, -64), fontsize=7, color=INK2,
                arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.6})
    ax.set_xlim(1976, 2040)
    ax.set_ylim(-68, 80)
    ax.set_xticks([1980, 1990, 2000, 2010, 2020])
    ax.spines["bottom"].set_bounds(1976, 2025)
    ax.set_ylabel("Share good minus share bad (points)")
    style(ax)
    save(fig, "fig4_judgements")


def fig5():
    dep, _ = og.ba_rates()
    pm = pd.read_csv("results/plenum_topics.csv", index_col=0)
    z = pd.DataFrame({"u": pd.Series(dep), "a": pm.unemployment}).loc[1950:2025].diff().dropna()
    fig, ax = plt.subplots(figsize=(W, 3.0))
    for (a, b), c, lab in (((1951, 2002), BLUE, "1951-2002"), ((2003, 2025), ORANGE, "2003-2025")):
        x = z.loc[a:b]
        m = np.polyfit(x.u, x.a, 1)
        ax.scatter(x.u, x.a, s=12, color=c, label=f"{lab}: slope {m[0]:.0f}")
        xs = np.linspace(x.u.min(), x.u.max(), 10)
        ax.plot(xs, np.polyval(m, xs), color=c, lw=1.2)
    ax.axhline(0, color=INK2, lw=0.5)
    ax.axvline(0, color=INK2, lw=0.5)
    ax.set_xlabel("Change in the unemployment rate (percentage points)")
    ax.set_ylabel("Change in attention\n(mentions per million words)")
    ax.legend(loc="upper left")
    style(ax)
    save(fig, "fig5_parliament")


def figA1():
    sc = pd.read_csv("results/reform_speccurve.csv")
    sc["z"] = sc.b / sc.se
    q = sc.sort_values("b").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(W, 2.6))
    ax.vlines(q.index, q.b - 1.96 * q.se, q.b + 1.96 * q.se, color=GRID, lw=1)
    colors = [BLUE if v > 1.96 else "#9fc3ef" if v > 1.645 else GREY for v in q.z]
    ax.scatter(q.index, q.b, c=colors, s=7, zorder=3)
    ax.axhline(0, color=INK2, lw=0.6)
    ax.set_xlabel("192 specifications, sorted by estimate")
    ax.set_ylabel("Effect of rising unemployment\n(logit coefficient)")
    style(ax)
    save(fig, "figA1_speccurve")


def figA2():
    from plenum_topics import GROUPS
    pl = pd.read_csv("results/plenum_topics.csv", index_col=0).loc[1950:2025]
    g = pd.DataFrame({k: pl[v].sum(axis=1) for k, v in GROUPS.items()}).rolling(3, center=True, min_periods=2).mean()
    keep = {"Economy as outcome": BLUE, "Labour against capital": "#00b894", "Supply side and location": ORANGE}
    fig, ax = plt.subplots(figsize=(W, 2.8))
    for k, c in keep.items():
        ax.plot(g.index, g[k], color=c, lw=1.4)
        ax.annotate(k, (2025.5, g[k].iloc[-1]), fontsize=8, color=c, va="center")
    ax.set_xlim(1950, 2042)
    ax.set_xticks([1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020])
    ax.spines["bottom"].set_bounds(1950, 2025)
    ax.set_ylabel("Mentions per million words\n(3-year mean)")
    style(ax)
    save(fig, "figA2_topics")


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5, figA1, figA2):
        f()
