"""Did cuts become rarer where unemployment was defeated? Cross-country test, 21 OECD countries.

Defeat: fall of the country's mean unemployment rate from 1995-2004 to 2015-19 (AMECO), in percentage points.
"Defeated" countries: a fall of 1.5 points or more.
1. Difference in differences: outcome on post-2005 x fall (and on post-2005 x defeated), with the three-year change in
   unemployment as control, country and year fixed effects, standard errors clustered by country (linear probability).
   Also without Greece and without the four euro-crisis programme or market-pressure countries (GRC, PRT, IRL, ESP).
2. Expected against observed events after 2005: model fitted on years before 2005 (country fixed effects, change in
   unemployment), predicted for 2005 onwards with the actual changes in unemployment; Poisson probability of the
   observed count or fewer.
Run from repository root: python3 scripts/xc_defeat.py -> results/xc_defeat.md
"""
import sys
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import poisson

sys.path.insert(0, "scripts")
import xc_analysis as xa  # noqa: E402

warnings.filterwarnings("ignore")
OUTCOMES = {"epl_fall": ("OECD index for regular contracts falls by more than 0.05", 1986, 2025),
            "rr_fall": ("Replacement rate falls by more than 2 points", 1973, 2020),
            "imf_core_lib": ("IMF: liberalisation, core", 1973, 2013)}
CRISIS = ["GRC", "PRT", "IRL", "ESP"]


def panel():
    d, _ = xa.build()
    a = d[(d.year >= 1995) & (d.year <= 2004)].groupby("country").u.mean()
    b = d[(d.year >= 2015) & (d.year <= 2019)].groupby("country").u.mean()
    fall = a - b
    d["fall"] = d.country.map(fall)
    d["post"] = (d.year >= 2005).astype(int)
    d["postfall"] = d.post * d.fall
    d["defeat"] = (d.fall >= 1.5).astype(int)
    d["postdef"] = d.post * d.defeat
    return d, fall


def did(d, y, x, a, b):
    z = d[(d.year >= a) & (d.year <= b)].dropna(subset=[y, "du3"])
    m = smf.ols(f"{y} ~ {x} + du3 + C(country) + C(year)", data=z).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(z.country)[0]})
    return 100 * m.params[x], 100 * m.bse[x], len(z)


def expected(d, y, a, b):
    z = d[(d.year >= a) & (d.year <= b)].dropna(subset=[y, "du3"])
    zp, zq = z[z.year < 2005], z[z.year >= 2005]
    m = smf.ols(f"{y} ~ du3 + C(country)", data=zp).fit()
    zq = zq.assign(e=m.predict(zq).clip(lower=0))
    out = {}
    for g, lab in ((1, "defeated"), (0, "other")):
        q = zq[zq.defeat == g]
        o, e = int(q[y].sum()), q.e.sum()
        out[lab] = (o, e, poisson.cdf(o, e))
    return out


def main():
    d, fall = panel()
    dfc = sorted(fall[fall >= 1.5].index, key=lambda c: -fall[c])
    L = ["# Did cuts become rarer where unemployment was defeated? (21 OECD countries)", "",
         "Fall of mean unemployment, 1995-2004 to 2015-19 (pp): " + ", ".join(f"{c} {fall[c]:.1f}" for c in fall.sort_values(ascending=False).index),
         f"Defeated (fall of 1.5 points or more): {', '.join(dfc)}.", "",
         "## 1. Difference in differences (percentage points; s.e. clustered by country)", "",
         "| Outcome | Years | Post-2005 x fall | without Greece | without GRC, PRT, IRL, ESP | Post-2005 x defeated | N |",
         "|---|---|---|---|---|---|---|"]
    rows = {}
    for y, (lab, a, b) in OUTCOMES.items():
        r1 = did(d, y, "postfall", a, b)
        r2 = did(d[d.country != "GRC"], y, "postfall", a, b)
        r3 = did(d[~d.country.isin(CRISIS)], y, "postfall", a, b)
        r4 = did(d, y, "postdef", a, b)
        rows[y] = (r1, r2, r3, r4)
        L.append(f"| {lab} | {a}-{b} | {r1[0]:+.2f} ({r1[1]:.2f}) | {r2[0]:+.2f} ({r2[1]:.2f}) | {r3[0]:+.2f} ({r3[1]:.2f}) | {r4[0]:+.2f} ({r4[1]:.2f}) | {r1[2]} |")
    L += ["", "## 2. Events since 2005: observed against expected from the model fitted before 2005", "",
          "| Outcome | Group | Observed | Expected | P(observed or fewer) |", "|---|---|---|---|---|"]
    exps = {}
    for y, (lab, a, b) in OUTCOMES.items():
        ex = expected(d, y, a, b)
        exps[y] = ex
        for g, (o, e, p) in ex.items():
            L.append(f"| {lab} | {g} | {o} | {e:.1f} | {p:.3f} |")
    open("results/xc_defeat.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return fall, dfc, rows, exps


if __name__ == "__main__":
    main()
