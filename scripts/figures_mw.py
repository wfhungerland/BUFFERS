"""Paper figures in the style of the Makrowolf monitor (see scripts/mw_style.py).

Run from repository root: python3 scripts/figures_mw.py
Output: figures/<name>.pdf and .png (latex/figures links to figures/).
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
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
    ax.plot(uu.index, uu.values, color=s.BLUE, lw=1.6, zorder=2)
    yv = lambda y: u.get(y, u.loc[last])  # noqa: E731
    for y in core.index:
        ax.plot(y, yv(y), "o", ms=5.5, color=s.PINK, mec="white", mew=0.8, zorder=4)
    for y in gmin_post.index:
        ax.plot(min(y, last + 0.6), yv(y), "o", ms=5.5, color=s.PURPLE, mec="white", mew=0.8, zorder=4)
    ax.set_xlim(1964, 2026.4)
    ax.set_ylim(0, 15)
    s.unit_ticks(ax, [0, 5, 10, 15], "%", fmt="{:g}")
    ax.set_xticks([1970, 1980, 1990, 2000, 2010, 2020])
    s.zero_line(ax)
    s.end_label(ax, last + 0.6, uu.loc[last], f"{uu.loc[last]:.1f}%", "Unemployment\nrate", s.BLUE, dx=2.5, dy=-1.5)
    s.period_note(ax, 1966, "Until 2003: core cut in 12 years, mostly after unemployment rose", y=1.015, ha="left")
    s.period_note(ax, 2005.3, "Since 2005: core cut once", y=1.015, ha="left")
    s.colour_legend(ax, [("dot", "Core cut", s.PINK), ("dot", "Cut to minimum income support", s.PURPLE)], y=1.09)
    s.save(fig, f"{OUT}/fig1_timeline")
    plt.close(fig)


if __name__ == "__main__":
    fig1_timeline()
