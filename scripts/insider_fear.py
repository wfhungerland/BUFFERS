"""Insider channel: do employed respondents fear for their own job when unemployment rises, and do core cuts follow that fear?

Politbarometer ZA2391 v17 (local only, not redistributed): v71 own job at risk (1 own, 3 own and family; 4 safe),
asked of employed respondents 1989-2024 (1977 one wave); v64 employment status (1 full-time, 2 part-time, 3 short-time
work); v74 union member in household (1 self, 3 self and others). Weights dwght, else pwght. West Germany only until 1990;
from 1991 all of Germany.
Writes results/insider_fear.csv (annual aggregates only) and results/insider_fear.md.
"""
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402

F = "data/raw/gesis/ZA2391_v17-0-0.dta"


def main():
    d = pd.read_stata(F, columns=["intyear", "dwght", "pwght", "v64", "v71", "v74", "v33", "v34"], convert_categoricals=False)
    d["w"] = np.where(d.dwght > 0, d.dwght, d.pwght)
    e = d[d.v64.isin([1, 2, 3]) & d.v71.isin([1, 2, 3, 4])].copy()
    e["fear"] = e.v71.isin([1, 3]).astype(float)
    e["union"] = e.v74.isin([1, 3])
    p = d[d.v64.isin([1, 2, 3]) & ((d.v33 > 0) | (d.v34 > 0))].copy()
    p["union"] = p.v74.isin([1, 3])
    p["u_prob"] = (p.v33.isin([14, 90]) | p.v34.isin([14, 90])).astype(float)
    wm = lambda g, c: (g[c] * g.w).sum() / g.w.sum()
    rows = []
    for y, g in e.groupby("intyear"):
        if y < 1989:
            continue
        q = p[p.intyear == y]
        rows.append({"year": int(y), "n": len(g), "fear_employed": 100 * wm(g, "fear"),
                     "fear_union": 100 * wm(g[g.union], "fear") if g.union.sum() > 30 else np.nan,
                     "fear_nonunion": 100 * wm(g[~g.union], "fear"),
                     "uprob_employed_union": 100 * wm(q[q.union], "u_prob") if q.union.sum() > 30 else np.nan,
                     "uprob_employed_nonunion": 100 * wm(q[~q.union], "u_prob") if (~q.union).sum() > 30 else np.nan})
    a = pd.DataFrame(rows).set_index("year")
    a.round(2).to_csv("results/insider_fear.csv")
    s = r.series()
    import okun_gap as og  # noqa: E402
    dep, _ = og.ba_rates()
    a["u"] = [dep.get(t, np.nan) for t in a.index]
    a["du1"] = [dep.get(t, np.nan) - dep.get(t - 1, np.nan) for t in a.index]
    a["du3"] = s.du3.reindex(a.index)
    L = ["# Insider fear (Politbarometer, employed respondents, 1989-2024)", "",
         "Share of employed respondents saying their own job is at risk (%), selected years:", ""]
    for y in (1993, 1997, 2003, 2005, 2008, 2009, 2015, 2019, 2023, 2024):
        if y in a.index:
            x = a.loc[y]
            L.append(f"- {y}: all employed {x.fear_employed:.1f}; union members {x.fear_union:.1f}; non-members {x.fear_nonunion:.1f}; unemployment {x.u:.1f}")
    L += ["", "## OLS of fear on unemployment (HAC s.e., 2 lags)", ""]
    for yv in ("fear_employed", "fear_union", "uprob_employed_union", "uprob_employed_nonunion"):
        for xs in (["u"], ["u", "du1"], ["u", "du3"]):
            z = a[[yv] + xs].dropna()
            m = sm.OLS(z[yv], sm.add_constant(z[xs])).fit(cov_type="HAC", cov_kwds={"maxlags": 2})
            L.append(f"- {yv} ~ {' + '.join(xs)}: " + "; ".join(f"{c} {m.params[c]:+.2f} ({m.bse[c]:.2f})" for c in xs) + f"; N {len(z)}, R2 {m.rsquared:.2f}")
    # do core cuts follow fear?
    it = r.items()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    a["fear_lag"] = a.fear_employed.shift(1)
    a["dfear2"] = a.fear_employed.shift(1) - a.fear_employed.shift(3)
    ss = s.join(a[["fear_lag", "dfear2"]])
    L += ["", "## Core cuts and lagged fear (Firth logit, 1990-2024)", ""]
    for cols in (["fear_lag"], ["dfear2"], ["du3", "fear_lag"]):
        b, se, n, k = r.fit(yc.loc[1990:2024], ss.loc[1990:2024], cols)
        L.append("- " + "; ".join(f"{c} {b[i + 1]:+.3f} ({se[i + 1]:.3f})" for i, c in enumerate(cols)) + f" (N {n}, cut years {k})")
    open("results/insider_fear.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
