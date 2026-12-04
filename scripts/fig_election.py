"""Figure: liberalisation around general elections, by radical-right gain (event study, stacked windows).
Run: python3 scripts/fig_election.py -> figures/fig_election.pdf/png
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402

sys.path.insert(0, "scripts")
import election_design as ed  # noqa: E402
import xc_analysis as xa  # noqa: E402

BLUE, ORANGE, INK2 = "#257de0", "#f47230", "#555a63"


def coefs(d, c, y, a, b):
    s = ed.stack(d, c, y, a, b, "rr")
    ks = (-3, -2, 1, 2, 3)
    for k in ks:
        s[f"g{k + 3}"] = s.gain * (s.rel == k)
    m = smf.ols(f"{y} ~ " + " + ".join(f"g{k + 3}" for k in ks) + " + C(rel) + du3 + C(win) + C(year)", data=s).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(s.country)[0]})
    out = {-1: (0.0, 0.0)}
    for k in ks:
        out[k] = (100 * m.params[f"g{k + 3}"], 100 * 1.96 * m.bse[f"g{k + 3}"])
    return dict(sorted(out.items()))


def main():
    d, _ = xa.build()
    c = ed.cpds()
    import mw_style as st
    fig, ax = plt.subplots(figsize=(st.W, 2.7))
    items = []
    for (lab, y, a, b), filled, ls, off in ((("IMF core liberalisation", "imf_core_lib", 1973, 2013), True, "-", -0.08),
                                            (("OECD index falls", "epl_fall", 1986, 2020), False, "--", 0.08)):
        r = coefs(d, c, y, a, b)
        xs = [k + off for k in r]
        ax.errorbar(xs, [v[0] for v in r.values()], yerr=[v[1] for v in r.values()], fmt="o", ls=ls, color=st.INK,
                    mfc=st.INK if filled else "white", mec=st.INK, ms=4.5, lw=1.1, elinewidth=0.8, capsize=2)
        items.append(("dot" if filled else "open", lab, st.INK))
    ax.axvline(0, color=st.INK, lw=0.6, ls=":")
    st.period_note(ax, 0, "Election", y=1.01)
    st.zero_line(ax)
    ax.set_xticks([-3, -2, -1, 1, 2, 3])
    ax.set_xticklabels(["-3", "-2", "-1 (base)", "+1", "+2", "+3 years"])
    ax.set_xlabel("Years relative to the election (election year omitted)", fontsize=8)
    ax.set_ylabel("Change in liberalisation probability per point\nof radical-right gain, percentage points", fontsize=8)
    st.colour_legend(ax, items, y=1.1)
    st.save(fig, "figures/fig_election")

if __name__ == "__main__":
    main()
