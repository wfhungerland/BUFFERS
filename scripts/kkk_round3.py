"""Referee round 3.

1. Election design on other outcomes: falls of the benefit, pension and sick-pay replacement rates (CWEP, > 2 pp),
   and the two components of the IMF core indicator (regular employment protection; unemployment benefits).
2. Election design with controls for government: yearly left cabinet share; and without windows after which a
   radical-right party joined or supported the government.
3. One primary test per candidate explanation, with Holm and Benjamini-Hochberg adjustment.
Run: python3 scripts/kkk_round3.py -> results/kkk_round3.md
"""
import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

sys.path.insert(0, "scripts")
import election_design as ed  # noqa: E402
import fringe_tests as ft  # noqa: E402
import reform_v3 as r  # noqa: E402
import xc_analysis as xa  # noqa: E402
from reform_controls import firth  # noqa: E402

# elections after which a radical-right party entered government or a formal support arrangement (own list)
RR_GOV = {("AUT", 1999), ("AUT", 2017), ("NLD", 2002), ("NLD", 2010), ("ITA", 1994), ("ITA", 2001), ("ITA", 2008),
          ("ITA", 2018), ("DNK", 2001), ("DNK", 2005), ("DNK", 2007), ("DNK", 2015), ("NOR", 2013), ("NOR", 2017),
          ("FIN", 2015), ("GRC", 2015)}


def est(s, y, extra=""):
    m = smf.ols(f"{y} ~ post:gain + post + du3{extra} + C(win) + C(year)", data=s).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(s.country)[0]})
    return m.params["post:gain"], m.bse["post:gain"], len(s), s.win.nunique()


def main():
    d, _ = xa.build()
    w = ft.cwep()
    d = d.merge(w, on=["country", "year"], how="left").sort_values(["country", "year"])
    g = d.groupby("country")
    for v, lab in (("UE_RR_S100", "ue"), ("SK_RR_S100", "sk"), ("SP_RR_S100", "sp")):
        ch = d[v] - g[v].shift(1)
        d[f"{lab}_fall"] = np.where(ch.notna(), (ch < -0.02).astype(float), np.nan)
    d["imf_epl_lib"] = np.where(d.imf_reform_epl_regular.notna(), (d.imf_reform_epl_regular == 1).astype(float), np.nan)
    ub = d[["imf_reform_ub_overall", "imf_reform_ub_replacement_rate"]]
    d["imf_ub_lib"] = np.where(ub.notna().any(axis=1), (ub == 1).any(axis=1).astype(float), np.nan)
    c = ed.cpds()
    L = ["# Referee round 3", "", "## 1. Election design by outcome (pp per pp of radical-right gain)", ""]
    for name, y, a, b in (("IMF core (EPL regular or UB)", "imf_core_lib", 1973, 2013), ("IMF: EPL regular contracts", "imf_epl_lib", 1973, 2013),
                          ("IMF: unemployment benefits", "imf_ub_lib", 1973, 2013), ("OECD index falls > 0.05", "epl_fall", 1986, 2020),
                          ("CWEP benefit replacement rate falls", "ue_fall", 1973, 2020), ("CWEP pension replacement rate falls", "sp_fall", 1973, 2020),
                          ("CWEP sick-pay replacement rate falls", "sk_fall", 1973, 2020)):
        s = ed.stack(d, c, y, a, b, "rr")
        bb, se, n, k = est(s, y)
        L.append(f"- {name}: {100 * bb:+.2f} ({100 * se:.2f}); mean {100 * s[y].mean():.1f} %; windows {k}, obs {n}")
    L += ["", "## 2. Government controls", ""]
    for name, y, a, b in (("IMF core", "imf_core_lib", 1973, 2013), ("OECD index falls", "epl_fall", 1986, 2020)):
        s = ed.stack(d, c, y, a, b, "rr").merge(d[["country", "year", "left"]], on=["country", "year"], how="left")
        s1 = s.dropna(subset=["left"])
        bb, se, n, k = est(s1, y, " + left")
        L.append(f"- {name}, + left cabinet share (yearly): {100 * bb:+.2f} ({100 * se:.2f}), obs {n}")
        s["E"] = s.win.str[3:].astype(int)
        s2 = s[~s.apply(lambda x: (x.country, x.E) in RR_GOV, axis=1)]
        bb, se, n, k = est(s2, y)
        L.append(f"- {name}, without windows after which the radical right joined or supported government: {100 * bb:+.2f} ({100 * se:.2f}), windows {k}")
    # 3. primary tests
    rows = []
    rows.append(("Low unemployment (monthly predetermined logit)", 2 * stats.norm.sf(3.13)))
    it = r.items(); s = r.series()
    x = it[it.target.isin(["core", "margin", "pension"]) & (it.year >= 1968)].copy()
    x["cut"] = x.direction.isin(["cut", "deregulation"]).astype(float)
    x["du3"] = x.year.map(s.du3); x["post"] = (x.year >= 2005).astype(float)
    zz = x.dropna(subset=["du3"])
    bb, se, _ = firth(zz.cut.values, np.column_stack([np.ones(len(zz)), zz.du3, zz.post]))
    rows.append(("Post-Hartz correction (share of cutting laws after 2005)", 2 * stats.norm.sf(abs(bb[2] / se[2]))))
    rows.append(("Radical right (election design, OECD index, randomisation inference)", 0.010))
    rows.append(("Bargaining coverage (OECD index interaction)", 2 * stats.norm.sf(0.029 / 0.008)))
    rows.append(("Labour scarcity (German annual model)", 2 * stats.norm.sf(0.571 / 0.738)))
    yc = r.outcome(it, "core", ["cut", "deregulation"]); ym = r.outcome(it, "margin", ["cut", "deregulation"])
    zm = pd.concat([ym.rename("m")], axis=1)
    pre, post = zm.loc[1968:2004].m, zm.loc[2005:2026].m
    rows.append(("Shift to the margin (Fisher test of margin-cut years)", stats.fisher_exact([[int(pre.sum()), len(pre) - int(pre.sum())], [int(post.sum()), len(post) - int(post.sum())]])[1]))
    rows.append(("Left Party veto (radical-left share, panel)", 2 * stats.norm.sf(0.05 / 0.17)))
    rows.append(("Fiscal space (r - g, German annual model)", 2 * stats.norm.sf(0.06 / 0.12)))
    rows.append(("Coordinated-market equilibrium (CME minus LME interaction, OECD index)", 2 * stats.norm.sf(abs(-0.29 + 0.32) / np.hypot(0.92, 0.40))))
    rows.append(("Trade compensation (3-year rise in China import share, IMF indicator; scripts/trade_tests.py)", 2 * stats.norm.sf(3.40 / 1.46)))
    df = pd.DataFrame(rows, columns=["test", "p"])
    m = len(df)
    order = df.p.sort_values().index
    holm = pd.Series(index=df.index, dtype=float); bh = pd.Series(index=df.index, dtype=float)
    prev = 0
    for i, ix in enumerate(order):
        prev = max(prev, min(1, (m - i) * df.p[ix])); holm[ix] = prev
    ranks = df.p.rank(method="first")
    bhr = (df.p * m / ranks).clip(upper=1)
    bh[order] = np.minimum.accumulate(bhr[order][::-1])[::-1]
    df["holm"] = holm; df["bh"] = bh
    L += ["", "## 3. Primary tests of the ten testable candidates", "", "| Candidate | p | Holm | Benjamini-Hochberg |", "|---|---|---|---|"]
    for _, rr in df.iterrows():
        L.append(f"| {rr.test} | {rr.p:.3f} | {rr.holm:.3f} | {rr.bh:.3f} |")
    open("results/kkk_round3.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
