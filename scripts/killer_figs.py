"""Four candidate key figures that show the paper's argument at a glance.
Run from repository root: python3 scripts/killer_figs.py
Output: manuscript/killergrafik/k1..k4 (.pdf, .png)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
sys.path.insert(0, "scripts")
import okun_gap as og  # noqa: E402
import reform_v3 as r  # noqa: E402

BLUE, ORANGE, AQUA, GREY, INK, INK2, GRID = "#257de0", "#f47230", "#00b894", "#9a9a9a", "#191919", "#5a5a5a", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 9, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlesize": 10, "legend.frameon": False, "legend.fontsize": 8})
W = 6.3
OUT = "manuscript/killergrafik"

dep, _ = og.ba_rates()
u = pd.Series(dep).sort_index()
du3 = (u - u.shift(3)).dropna()
it = r.items()
cut = it.direction.isin(["cut", "deregulation"])
core = it[(it.target == "core") & cut].groupby("year")["size"].max()
gmin = it[(it.area == "g") & cut].groupby("year")["size"].max()
gmin_post = gmin[gmin.index >= 2005]
print("core years", list(core.index)); print("min income cut years since 2005", list(gmin_post.index))


def style(ax):
    ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True); ax.tick_params(length=2.5)


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.pdf", bbox_inches="tight")
    fig.savefig(f"{OUT}/{name}.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def title(fig, t, sub):
    fig.text(0.0, 1.0, t, fontsize=11, fontweight="bold", color=INK, ha="left", va="bottom")
    fig.text(0.0, 0.965, sub, fontsize=8.5, color=INK2, ha="left", va="bottom")


# K1: unemployment line plus two event rows
def k1():
    fig = plt.figure(figsize=(W, 3.9))
    gs = fig.add_gridspec(2, 1, height_ratios=[3, 1.05], hspace=0.08)
    ax, ev = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    uu = u.loc[1965:2025]
    for a in (ax, ev):
        a.axvspan(2004.5, 2026.8, color="#f4f4f4", lw=0, zorder=0)
        a.set_xlim(1964, 2027)
    ax.plot(uu.index, uu.values, color=BLUE, lw=2, zorder=3)
    ax.set_ylim(0, 14.5); ax.set_ylabel("Unemployment rate, %"); style(ax); ax.tick_params(labelbottom=False)
    ax.annotate("Unemployment rate", (1981, 12.8), color=INK, fontsize=8.5)
    ax.annotate("13.0 % (2005)", (2005, 13.0), (2008.2, 13.4), fontsize=8, color=INK2, va="center",
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    ax.annotate("Since 2005", (2005.5, 1.2), color=INK2, fontsize=8)
    sz = {1: 4, 2: 7, 3: 10}
    for y, s in core.items():
        ev.plot(y, 1, "o", ms=sz[int(s)], color=ORANGE, mec="white", mew=1, zorder=3)
    for y, s in gmin_post.items():
        ev.plot(y, 0, "s", ms=sz[int(s)], color=AQUA, mec="white", mew=1, zorder=3)
    ev.set_ylim(-0.7, 1.7); ev.set_yticks([1, 0])
    ev.set_yticklabels(["Cuts to core\nprotection", "Cuts to minimum\nincome support"], fontsize=8)
    ev.spines["left"].set_visible(False); ev.tick_params(axis="y", length=0)
    ev.annotate("12 years in 1977–2003", (1990, 1.38), fontsize=8, color=INK2, ha="center")
    ev.annotate("1 since 2005", (2015.5, 1.38), fontsize=8, color=INK2, ha="center")
    ev.annotate("5 since 2005", (2015.5, -0.62), fontsize=8, color=INK2, ha="center")
    title(fig, "Germany cut core protection when unemployment rose; after 2005 the cuts moved",
          "Registered unemployment rate and years with cuts (marker size: largest cut in the year), 1965–2026")
    fig.text(0, -0.02, "Core: dismissal protection, unemployment benefit, sick pay, short-time work. Sources: Federal Employment Agency; own coding.",
             fontsize=7, color=INK2)
    save(fig, "k1_timeline_two_rows")


# K2: expected versus observed after 2005
def k2():
    fig, ax = plt.subplots(figsize=(W, 3.3))
    rows = [("Cuts for people\nin work", [("Expected if unemployment had\nmoved as before 2005", 7.3, GREY),
                           ("Expected, given how\nunemployment actually moved", 4.7, BLUE), ("Observed", 1, ORANGE)]),
            ("Benefit cuts incl.\nbasic income support", [("Expected", 4.8, BLUE), ("Observed", 5, AQUA)])]
    y = 0; ticks = []; labels = []
    for grp, bars in rows:
        ax.text(-0.15, y, grp.replace("\n", " "), va="center", ha="right", fontsize=8.5, color=INK, fontweight="bold")
        y -= 0.85
        for lab, v, c in bars:
            ax.barh(y, v, height=0.72, color=c, edgecolor="white", lw=2)
            ax.text(v + 0.12, y, f"{v:g}", va="center", fontsize=8.5, color=INK)
            ax.text(-0.15, y, lab, va="center", ha="right", fontsize=7.5, color=INK2)
            y -= 1
        y -= 0.6
    ax.set_yticks([]); ax.set_xlim(0, 8.2); ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.7); ax.set_axisbelow(True)
    ax.set_xlabel("Years with a cut, 2005–26")
    ax.annotate("Low unemployment explains\n2.6 of the 6.3 missing years", (1.6, -2.85), fontsize=7.5, color=INK2, va="center")
    title(fig, "After 2005, cuts for people in work went missing; benefit cuts moved",
          "Years with a cut in 2005–26: what the pre-2005 pattern predicts, and what happened")
    fig.text(0, -0.10, "Annual penalised-likelihood logits on the three-year change in unemployment. Source: own coding and calculation.",
             fontsize=7, color=INK2)
    fig.subplots_adjust(left=0.37)
    save(fig, "k2_expected_observed")


# K3: the trigger and its disappearance
def k3():
    bins = [-10, 0, 1, 2, 10]; names = ["fell", "rose 0–1", "rose 1–2", "rose 2+"]
    d = pd.DataFrame({"du": du3}); d = d.loc[1968:2025]
    d["bin"] = pd.cut(d.du, bins, labels=names, right=False)
    d["cut"] = d.index.isin(core.index)
    pre, post = d.loc[:2004], d.loc[2005:]
    p = pre.groupby("bin", observed=False)["cut"].mean() * 100
    n = pre.groupby("bin", observed=False).size()
    sh_pre = pre.bin.value_counts(normalize=True).reindex(names) * 100
    sh_post = post.bin.value_counts(normalize=True).reindex(names) * 100
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(W, 4.2), sharex=True, gridspec_kw={"hspace": 0.35})
    x = np.arange(4)
    a1.bar(x, p.values, width=0.55, color=ORANGE, edgecolor="white", lw=2)
    for i, (v, k) in enumerate(zip(p.values, n.values)):
        a1.text(i, v + 2, f"{v:.0f} %", ha="center", fontsize=8.5); a1.text(i, -9, f"n = {k}", ha="center", fontsize=7, color=INK2)
    a1.set_ylim(0, 75); a1.set_ylabel("Years with a cut, %"); style(a1)
    a1.set_title("Until 2004: the more unemployment had risen, the likelier a cut for people in work", loc="left", color=INK, fontsize=9)
    w = 0.36
    a2.bar(x - w / 2 - 0.01, sh_pre.values, width=w, color=BLUE, edgecolor="white", lw=2, label="1968–2004")
    a2.bar(x + w / 2 + 0.01, sh_post.values, width=w, color=AQUA, edgecolor="white", lw=2, label="2005–2025")
    for i in range(4):
        a2.text(i - w / 2, sh_pre.values[i] + 1.5, f"{sh_pre.values[i]:.0f}", ha="center", fontsize=7.5)
        a2.text(i + w / 2, sh_post.values[i] + 1.5, f"{sh_post.values[i]:.0f}", ha="center", fontsize=7.5)
    a2.set_ylim(0, 85); a2.set_ylabel("Share of years, %"); style(a2); a2.legend(loc="upper right", ncol=2)
    a2.set_title("After 2005 the trigger rarely fired: unemployment mostly fell", loc="left", color=INK, fontsize=9)
    a2.set_xticks(x); a2.set_xticklabels([f"Unemployment {s}" for s in names[:1]] + [f"{s} pts" for s in names[1:]])
    a2.set_xlabel("Change in the unemployment rate over the previous three years")
    title(fig, "Rising unemployment triggered cuts for people in work, and the trigger disappeared",
          "Germany; cuts to dismissal protection, unemployment benefit, sick pay or short-time work")
    save(fig, "k3_trigger")


# K4: three small multiples on one time axis
def k4():
    pb = pd.read_csv("results/politbarometer.csv").set_index("year")["unemployment"].dropna()
    fig, axs = plt.subplots(3, 1, figsize=(W, 5.0), sharex=True, gridspec_kw={"hspace": 0.45, "height_ratios": [1, 1, 1]})
    for a in axs:
        a.axvspan(2004.5, 2026.8, color="#f4f4f4", lw=0, zorder=0); a.set_xlim(1964, 2027); style(a)
    uu = u.loc[1965:2025]
    axs[0].plot(uu.index, uu.values, color=BLUE, lw=2); axs[0].set_ylim(0, 14.5)
    axs[0].set_title("1  Unemployment rate, %", loc="left", fontsize=9, color=INK)
    axs[1].plot(pb.index, pb.values, color=BLUE, lw=2); axs[1].set_ylim(0, 100)
    axs[1].set_title("2  Share naming unemployment a top problem, %", loc="left", fontsize=9, color=INK)
    axs[1].annotate(f"{pb.loc[2005]:.0f} % (2005)", (2005, pb.loc[2005]), (1991, 88), fontsize=7.5, color=INK2,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    axs[1].annotate(f"{pb.loc[2024]:.0f} % (2024)", (2024, pb.loc[2024]), (2012, 40), fontsize=7.5, color=INK2,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    yrs = np.arange(1965, 2027)
    cy = pd.Series(yrs).isin(core.index).values.astype(int)
    gy = pd.Series(yrs).isin(gmin_post.index).values.astype(int)
    axs[2].bar(yrs, cy, width=0.8, color=ORANGE, edgecolor="white", lw=0.5, label="For people in work")
    axs[2].bar(yrs, gy, width=0.8, bottom=cy, color=AQUA, edgecolor="white", lw=0.5, label="Basic income support (from 2005)")
    axs[2].set_ylim(0, 1.6); axs[2].set_yticks([]); axs[2].legend(loc="upper left", ncol=2)
    axs[2].set_title("3  Years with cuts", loc="left", fontsize=9, color=INK)
    title(fig, "Unemployment fell, voters stopped worrying, cuts for people in work stopped",
          "Germany, 1965–2026; shaded: since 2005")
    fig.text(0, 0.03, "Sources: Federal Employment Agency; Forschungsgruppe Wahlen, Politbarometer (from 1986, West Germany until 1990); own coding.",
             fontsize=7, color=INK2)
    save(fig, "k4_three_panels")


for f in (k1, k2, k3, k4):
    f()


# K1b: one panel, cuts sit on the unemployment line, plain labels
def k1b(paper=False):
    from matplotlib.lines import Line2D
    from matplotlib.transforms import blended_transform_factory as btf
    fig, ax = plt.subplots(figsize=(W, 3.6))
    uu = u.loc[1965:2025]
    ax.axvspan(2004.5, 2026.8, color="#f1f1f1", lw=0, zorder=0)
    ax.plot(uu.index, uu.values, color=BLUE, lw=2.2, zorder=2)
    yv = lambda y: u.get(y, u.loc[2025])  # noqa: E731
    for y in core.index:
        ax.plot(y, yv(y), "o", ms=8, color=ORANGE, mec="white", mew=1.5, zorder=4)
    for y in gmin_post.index:
        ax.plot(min(y, 2025.6), yv(y), "s", ms=8, color=AQUA, mec="white", mew=1.5, zorder=4)
    ax.set_xlim(1964, 2027); ax.set_ylim(0, 14); style(ax)
    ax.set_ylabel("Unemployment rate, %")
    ax.text(1966, 9.8, "Unemployment rate", color=BLUE, fontsize=8.5, fontweight="bold")
    tr = btf(ax.transData, ax.transAxes)
    ax.text(1966, 1.17, "Until 2003: unemployment climbs", transform=tr, fontsize=8.5, color=INK, fontweight="bold")
    ax.text(1966, 1.13, ("12 years with core cuts,\nmostly right after a rise" if paper else
                         "12 years with cuts for people in work,\nmostly right after a rise"), transform=tr,
            fontsize=8, color=INK2, va="top")
    ax.text(2005, 1.17, "Since 2005: unemployment falls", transform=tr, fontsize=8.5, color=INK, fontweight="bold")
    ax.text(2005, 1.13, ("1 narrow core cut;\n5 years with cuts to minimum income support" if paper else
                         "1 small cut for people in work;\n5 years with cuts to basic income support"),
            transform=tr, fontsize=8, color=INK2, va="top")
    h = [Line2D([], [], marker="o", ls="", ms=8, color=ORANGE, mec="white", mew=1.5),
         Line2D([], [], marker="s", ls="", ms=8, color=AQUA, mec="white", mew=1.5)]
    labs = (["Core cut (dismissal protection, unemployment\nbenefit, sick pay, short-time work)", "Cut to minimum income support"]
            if paper else ["Cut for people in work (dismissal protection,\nunemployment benefit, sick pay, short-time work)",
                           "Cut to basic income support\nfor the long-term unemployed"])
    ax.legend(h, labs,
              loc="upper left", bbox_to_anchor=(0, -0.1), ncol=2, fontsize=7.5, handletextpad=0.4, columnspacing=1.5)
    if paper:
        fig.savefig("latex/figures/fig1_timeline.pdf", bbox_inches="tight")
        fig.savefig("latex/figures/fig1_timeline.png", dpi=200, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        return
    fig.text(0.0, 1.16, "When unemployment rose, Germany cut workers' protections.", fontsize=11, fontweight="bold",
             color=INK, ha="left", va="bottom")
    fig.text(0.0, 1.10, "Once unemployment was defeated, those cuts stopped.", fontsize=11, fontweight="bold",
             color=INK, ha="left", va="bottom")
    fig.text(0, -0.17, "Registered unemployment rate (West Germany until 1990). Markers: years in which the Bundestag passed a cut. "
             "Sources: Federal Employment Agency; own coding.", fontsize=7, color=INK2)
    save(fig, "k1_timeline_two_rows")


k1b()
k1b(paper=True)
