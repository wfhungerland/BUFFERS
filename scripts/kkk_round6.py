"""Panel points: AfD timing and size-weighted cuts.

1. Dismissal-protection cuts expected and observed from 2015 (AfD split, July 2015) and from 2017 (AfD enters the
   Bundestag), annual Firth logit fitted on 1968-2004 as in kkk_round5.py.
2. Size-weighted outcome: largest cut size in the year (0 none, 1 minor, 2 moderate, 3 major); Poisson model on the
   three-year rise in unemployment fitted on 1968-2004, predicted for 2005-26; for core cuts and for benefit cuts
   including minimum income support.
Run: python3 scripts/kkk_round6.py -> results/kkk_round6.md
"""
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
from reform_controls import firth  # noqa: E402


def main():
    it = r.items()
    s = r.series()
    c = it[it.direction.isin(["cut", "deregulation"])]
    L = ["# Panel points: AfD timing and size-weighted cuts", "", "## 1. Dismissal protection by start year", ""]
    yrs = set(c[c.area == "a"].year)
    y = pd.Series([int(t in yrs) for t in r.YEARS], index=r.YEARS)
    z = pd.concat([y.rename("y"), s.du3], axis=1).dropna()
    zp, zq = z.loc[:2004], z.loc[2005:]
    b, _, _ = firth(zp.y.values.astype(float), np.column_stack([np.ones(len(zp)), zp.du3]))
    p = pd.Series(1 / (1 + np.exp(-(b[0] + b[1] * zq.du3))), index=zq.index)
    for a in (2013, 2015, 2017):
        L.append(f"- {a}-2026: expected {p.loc[a:].sum():.2f}, observed {int(zq.y.loc[a:].sum())}")
    L += ["", "## 2. Size-weighted (largest cut size in the year, 0-3), Poisson on du3 fitted 1968-2004", ""]
    for lab, areas in (("core (a, b, c, e)", ["a", "b", "c", "e"]), ("benefits incl. minimum income support (b, c, e, g)", ["b", "c", "e", "g"])):
        m = c[c.area.isin(areas)].groupby("year")["size"].max()
        y = pd.Series([float(m.get(t, 0)) for t in r.YEARS], index=r.YEARS)
        z = pd.concat([y.rename("y"), s.du3], axis=1).dropna()
        zp, zq = z.loc[:2004], z.loc[2005:]
        g = sm.GLM(zp.y, sm.add_constant(zp.du3), family=sm.families.Poisson()).fit()
        pr = g.predict(sm.add_constant(zq.du3))
        L.append(f"- {lab}: coefficient {g.params['du3']:+.2f} ({g.bse['du3']:.2f}); mean 1968-2004 {zp.y.mean():.2f}; "
                 f"2005-26 expected {pr.sum():.1f}, observed {zq.y.sum():.0f} ({', '.join(f'{t}:{int(v)}' for t, v in zq.y[zq.y > 0].items())}); "
                 f"2013-26 expected {pr.loc[2013:].sum():.1f}, observed {zq.y.loc[2013:].sum():.0f}")
    open("results/kkk_round6.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
