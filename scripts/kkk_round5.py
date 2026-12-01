"""Referee round 5, finding 1: split the German shortfall into dismissal protection and benefit cuts.

Outcomes per year: cut or deregulation of dismissal protection (area a); cut of unemployment benefit, sick pay or
short-time work (areas b, c, e). Annual Firth logit on the three-year rise in unemployment, fitted on 1968-2004,
predicted for 2005-12 and 2013-26 with the actual rise in unemployment.
Run: python3 scripts/kkk_round5.py -> results/kkk_round5.md
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
from reform_controls import firth  # noqa: E402


def main():
    it = r.items()
    s = r.series()
    cut = it[(it.target == "core") & it.direction.isin(["cut", "deregulation"])]
    L = ["# Referee round 5: dismissal protection versus benefit cuts", ""]
    for lab, areas in (("all core", ["a", "b", "c", "e"]), ("dismissal protection (a)", ["a"]), ("benefits, sick pay, short-time work (b, c, e)", ["b", "c", "e"])):
        yrs = set(cut[cut.area.isin(areas)].year)
        y = pd.Series([int(t in yrs) for t in r.YEARS], index=r.YEARS)
        z = pd.concat([y.rename("y"), s.du3], axis=1).dropna()
        zp, zq = z.loc[:2004], z.loc[2005:]
        b, se, _ = firth(zp.y.values.astype(float), np.column_stack([np.ones(len(zp)), zp.du3]))
        p = pd.Series(1 / (1 + np.exp(-(b[0] + b[1] * zq.du3))), index=zq.index)
        L.append(f"## {lab}: cut years 1968-2004 {int(zp.y.sum())} ({sorted(t for t in yrs if t <= 2004)}); coefficient {b[1]:+.2f} ({se[1]:.2f})")
        for a, c in ((2005, 2012), (2013, 2026), (2005, 2026)):
            L.append(f"- {a}-{c}: expected {p.loc[a:c].sum():.2f}, observed {int(zq.y.loc[a:c].sum())}")
        L.append("")
    # Panel point (Boeri): after Hartz IV most unemployed receive minimum income support (area g); count its cuts too.
    L += ["## Benefits for the unemployed including minimum income support (b, c, e, g)", ""]
    def run(lab, c):
        yrs = set(c.year)
        y = pd.Series([int(t in yrs) for t in r.YEARS], index=r.YEARS)
        z = pd.concat([y.rename("y"), s.du3], axis=1).dropna()
        zp, zq = z.loc[:2004], z.loc[2005:]
        b, se, _ = firth(zp.y.values.astype(float), np.column_stack([np.ones(len(zp)), zp.du3]))
        p = pd.Series(1 / (1 + np.exp(-(b[0] + b[1] * zq.du3))), index=zq.index)
        bb, ss, _ = firth(z.y.values.astype(float), np.column_stack([np.ones(len(z)), z.du3, (z.index >= 2005).astype(float)]))
        L.append(f"- {lab}: cut years 1968-2004 {int(zp.y.sum())}; coefficient {b[1]:+.2f} ({se[1]:.2f}); 2005-26 expected {p.sum():.2f}, observed {int(zq.y.sum())} "
                 f"{sorted(t for t in yrs if t >= 2005)}; 2013-26 expected {p.loc[2013:].sum():.2f}, observed {int(zq.y.loc[2013:].sum())}; "
                 f"odds ratio post-2005 (all years) {np.exp(bb[2]):.2f} (z {bb[2] / ss[2]:.2f})")
    B = ["b", "c", "e", "g"]
    allc = it[it.direction.isin(["cut", "deregulation"])]
    run("minimum income support only (g)", allc[allc.area == "g"])
    run("b, c, e, g", allc[allc.area.isin(B)])
    run("b, c, e, g, moderate or major", allc[allc.area.isin(B) & (allc["size"] >= 2)])
    run("b, c, e, g, without the 2016 exclusion of EU citizens", allc[allc.area.isin(B) & ~allc.law.str.contains("EU-B")])
    run("b, c, e, g, without 2026", allc[allc.area.isin(B) & (allc.year < 2026)])
    L.append("- rise in unemployment (3 years) in the post-2005 minimum-income cut years: " + ", ".join(f"{t} {s.du3[t]:+.1f}" for t in sorted(set(allc[allc.area == 'g'].year)) if t >= 2005))
    L.append("")
    open("results/kkk_round5.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
