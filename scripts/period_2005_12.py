"""The shortfall in 2005-12 and 2013-26 separately, and what German legislation did instead.
1. Expected core-cut years by sub-period (annual model fitted 1968-2004) and P(observed or fewer).
2. Direction and stated motive of labour-market and pension laws by period.
3. Law-level Firth logits: cut, fairness motive, budget motive on du3 and period dummies.
Run: python3 scripts/period_2005_12.py -> results/period_2005_12.md
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
from reform_controls import firth  # noqa: E402


def pb(ps, k):
    d = np.array([1.0])
    for q in ps:
        d = np.convolve(d, [1 - q, q])
    return d[:k + 1].sum()


def main():
    it = r.items()
    s = r.series()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    z = pd.concat([yc.rename("y"), s.du3], axis=1).dropna()
    zp, zq = z.loc[:2004], z.loc[2005:]
    b, _, _ = firth(zp.y.values.astype(float), np.column_stack([np.ones(len(zp)), zp.du3]))
    p = pd.Series(1 / (1 + np.exp(-(b[0] + b[1] * zq.du3))), index=zq.index)
    L = ["# 2005-12 and 2013-26", "", "## 1. Expected and observed core-cut years", ""]
    for a, c in ((2005, 2012), (2013, 2026), (2005, 2026)):
        q = p.loc[a:c]
        k = int(zq.y.loc[a:c].sum())
        L.append(f"- {a}-{c}: expected {q.sum():.2f}, observed {k}, P(observed or fewer) {pb(q.values, k):.3f}")
    x = it[it.target.isin(["core", "margin", "pension"]) & (it.year >= 1968)].copy()
    x["per"] = pd.cut(x.year, [1967, 1989, 2004, 2012, 2026], labels=["1968-89", "1990-2004", "2005-12", "2013-26"])
    x["dirg"] = x.direction.map({"cut": "cut or deregulation", "deregulation": "cut or deregulation", "expansion": "expansion or re-regulation",
                                 "re-regulation": "expansion or re-regulation", "mixed": "mixed"})
    L += ["", "## 2. Laws on the core, the margin and pensions by period (shares)", "", "Direction:", "",
          pd.crosstab(x.per, x.dirg, normalize="index").round(2).to_string(), "", "First stated motive:", "",
          pd.crosstab(x.per, x.motive.str.split("/").str[0], normalize="index").round(2).to_string(), "",
          "Laws per period: " + ", ".join(f"{k} {v}" for k, v in x.per.value_counts().sort_index().items())]
    x["cut"] = x.direction.isin(["cut", "deregulation"]).astype(float)
    x["fair"] = x.motive.str.startswith("fairness").astype(float)
    x["budget"] = x.motive.str.startswith("budget").astype(float)
    x["du3"] = x.year.map(s.du3)
    x["p0512"] = x.year.between(2005, 2012).astype(float)
    x["p1326"] = x.year.between(2013, 2026).astype(float)
    zz = x.dropna(subset=["du3"])
    L += ["", "## 3. Law-level Firth logits (base period 1968-2004)", ""]
    for y in ("cut", "fair", "budget"):
        bb, se, _ = firth(zz[y].values, np.column_stack([np.ones(len(zz)), zz.du3, zz.p0512, zz.p1326]))
        L.append(f"- {y}: du3 {bb[1]:+.2f} ({se[1]:.2f}); 2005-12 {bb[2]:+.2f} ({se[2]:.2f}); 2013-26 {bb[3]:+.2f} ({se[3]:.2f}); N {len(zz)}")
    open("results/period_2005_12.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
