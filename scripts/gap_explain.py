"""What explains the post-2005 gap in German core cuts beyond low unemployment? Six candidates.

1. Fund buffer: deficits of the unemployment-insurance fund (BA) financed by the federal budget before 2005,
   by the fund's own reserve after 2005.
2. Reversal: core expansions (short-time work) respond to rising unemployment after 2005.
3. Labour scarcity: ratio of registered vacancies to registered unemployed (OECD).
4. Drift: collective-bargaining coverage (CPDS/ICTWSS) and liberalisation in the OECD panel.
5. Political cost: vote shares of radical-left and radical-right parties (Germany; OECD panel via CPDS).
6. Substitution towards the margin: rate of margin cuts before and after 2005.
For German candidates with an annual series, the share of the remaining gap (after the unemployment model)
that adding the candidate closes is computed out of sample (model fitted on 1968-2004, predicted for 2005-26).
Run: python3 scripts/gap_explain.py -> results/gap_explain.md
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
import xc_analysis as xa  # noqa: E402
from reform_controls import firth  # noqa: E402


def num(x):
    return pd.to_numeric(pd.Series(x).astype(str).str.extract(r"(-?\d+\.?\d*)")[0], errors="coerce").values


def oos(y, s, cols, cut=2004):
    z = pd.concat([y.rename("y"), s[cols]], axis=1).dropna()
    zp, zq = z.loc[:cut], z.loc[cut + 1:]
    X = np.column_stack([np.ones(len(zp))] + [zp[c].values for c in cols])
    b, se, _ = firth(zp.y.values.astype(float), X)
    p = 1 / (1 + np.exp(-(np.column_stack([np.ones(len(zq))] + [zq[c].values for c in cols]) @ b)))
    return p.sum(), int(zq.y.sum()), len(zq), b, se


def main():
    it = r.items()
    s = r.series()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    ye = r.outcome(it, "core", ["expansion"])
    ym = r.outcome(it, "margin", ["cut", "deregulation"])
    L = ["# Explaining the post-2005 gap", ""]

    # 1 fund buffer
    b = pd.read_csv("coding/ba_budget.csv").drop_duplicates("year").set_index("year")
    bal = pd.Series(num(b.balance_eur_bn), index=b.index)
    fed = pd.Series(num(b.federal_subsidy_or_loan_eur_bn), index=b.index)
    fed[2010] = 5.2  # one-off federal grant; amount implied by the deficit (8.1) minus the remaining reserve (2.9)
    fis = pd.read_csv("coding/fiscal_annual.csv")
    res = fis[fis.variable == "ba_reserve_general"].set_index("year").value.astype(float)
    L += ["## 1. Who paid for the fund's deficits", "", "| Period | Deficit years | Sum of deficits (bn EUR) | Federal money (bn EUR) | Share federal |", "|---|---|---|---|---|"]
    for a, z in ((1975, 2005), (2006, 2025)):
        d = bal.loc[a:z]
        dy = d[d < 0]
        f = fed.reindex(dy.index).fillna(0)
        L.append(f"| {a}-{z} | {len(dy)} | {-dy.sum():.1f} | {f.sum():.1f} | {100 * f.sum() / -dy.sum():.0f} % |")
    L.append(f"\nFund reserve (bn EUR, end of year): 2007 {res.get(2007)}, 2008 {res.get(2008)}, 2009 {res.get(2009)}, 2019 {res.get(2019)}, 2020 {res.get(2020)}")
    s["fed_hit"] = [float(any(fed.get(k, 0) > 0.1 for k in (t - 1, t - 2))) for t in s.index]
    s["res_lag"] = [res.get(t - 1, 0.0 if t <= 2006 else np.nan) for t in s.index]

    # 3 vacancies
    v = pd.read_csv("data/raw/oecd/vacancies_annual.csv")
    v = v[v.REF_AREA == "DEU"].pivot_table(index="TIME_PERIOD", columns="MEASURE", values="OBS_VALUE")
    vu = (v.VAC_U / v.REG_UNE)
    s["vu_lag"] = [vu.get(t - 1, np.nan) for t in s.index]
    L.append(f"\nVacancies per registered unemployed (Germany): " + ", ".join(f"{y} {vu.get(y):.2f}" for y in (1970, 1980, 1990, 2000, 2005, 2010, 2015, 2019, 2022, 2025) if y in vu.index))

    # 5 political cost (Germany)
    pol = pd.read_csv("coding/politics_annual.csv").set_index("year")
    s["fringe"] = (pol.far_right_vote_share.fillna(0) + pol.radical_left_vote_share.fillna(0)).reindex(s.index)
    s["radleft"] = pol.radical_left_vote_share.reindex(s.index)

    # German models: which candidate closes the gap?
    L += ["", "## German annual models (Firth logit): fitted 1968-2004, predicted 2005-26", "",
          "| Model | Coefficient on candidate (s.e.), full period | Expected 2005-26 | Observed | Share of remaining gap closed |", "|---|---|---|---|---|"]
    e0, k0, n0, _, _ = oos(yc, s, ["du3"])
    L.append(f"| du3 only | | {e0:.1f} | {k0} | (baseline) |")
    for name, c in (("fund drawn on federal budget (t-1, t-2)", "fed_hit"), ("vacancies per unemployed (t-1)", "vu_lag"),
                    ("radical-left plus radical-right vote share", "fringe"), ("radical-left vote share", "radleft")):
        bb, se, n, k = r.fit(yc, s, ["du3", c])
        try:
            e, k, n, b2, se2 = oos(yc, s, ["du3", c])
            L.append(f"| du3 + {name} | {bb[2]:+.3f} ({se[2]:.3f}) | {e:.1f} | {k} | {(e0 - e) / (e0 - k):+.2f} |")
        except Exception as ex:  # noqa: BLE001
            L.append(f"| du3 + {name} | {bb[2]:+.3f} ({se[2]:.3f}) | n/a ({ex}) | | |")
    # 2 reversal: expansions
    s["post"] = (s.index >= 2005).astype(float)
    s["du3_post"] = s.du3 * s.post
    L += ["", "## 2. Core expansions and rising unemployment", ""]
    for cols in (["du3"], ["du3", "post", "du3_post"]):
        bb, se, n, k = r.fit(ye, s, cols)
        L.append("- expansions: " + "; ".join(f"{c} {bb[i + 1]:+.2f} ({se[i + 1]:.2f})" for i, c in enumerate(cols)) + f" (N {n}, events {k})")
    for cols in (["du3", "post", "du3_post"],):
        bb, se, n, k = r.fit(yc, s, cols)
        L.append("- cuts: " + "; ".join(f"{c} {bb[i + 1]:+.2f} ({se[i + 1]:.2f})" for i, c in enumerate(cols)) + f" (N {n}, events {k})")
    z = pd.concat([yc.rename("cut"), ye.rename("exp"), s.du3], axis=1).dropna()
    for a, bnd in ((1968, 2004), (2005, 2026)):
        q = z.loc[a:bnd]
        up = q[q.du3 >= 0.5]
        L.append(f"- {a}-{bnd}: years with du3 >= 0.5: {len(up)}; with a core cut {int(up.cut.sum())}, with a core expansion {int(up.exp.sum())}")
    ex = it[(it.target == "core") & (it.direction == "expansion") & (it.year >= 2005)][["year", "law", "size"]]
    L += ["", "Core expansions since 2005:", ""] + [f"- {x.year} {x.law} (size {x.size})" for _, x in ex.iterrows()]
    # 6 margin
    zm = pd.concat([ym.rename("m"), yc.rename("c")], axis=1)
    L += ["", "## 6. Margin cuts before and after 2005", ""]
    for a, bnd in ((1968, 2004), (2005, 2026)):
        q = zm.loc[a:bnd]
        L.append(f"- {a}-{bnd}: margin-cut years {int(q.m.sum())} of {len(q)} ({100 * q.m.mean():.0f} %); core-cut years {int(q.c.sum())} ({100 * q.c.mean():.0f} %)")
    mm = it[(it.target == "margin") & it.direction.isin(["cut", "deregulation"])]
    for a, bnd in ((1968, 2004), (2005, 2026)):
        q = mm[(mm.year >= a) & (mm.year <= bnd)]
        L.append(f"- {a}-{bnd}: margin cuts {len(q)} laws, of them major {int((q['size'] == 3).sum())}")

    # 4 + 5 OECD panel
    d, _ = xa.build()
    c = pd.read_csv("data/raw/xc/CPDS_1960-2020_Update_2022.dta", sep="\t", encoding="latin-1")
    fam = lambda pre: c[[k for k in c.columns if any(k == f"{pre}{i}" for i in range(1, 11))]].fillna(0).sum(axis=1)
    c["radleft"] = fam("leftsoc") + fam("comm") + fam("postcom")
    c["radright"] = fam("right")
    c = c[["iso", "year", "adjcov", "ud", "radleft", "radright"]].rename(columns={"iso": "country"})
    d = d.merge(c, on=["country", "year"], how="left")
    g = d.groupby("country")
    for col in ("adjcov", "ud", "radleft", "radright"):
        d[f"{col}_l"] = g[col].shift(1)
    d["dcov5"] = d.adjcov_l - g.adjcov.shift(6)
    d["fringe_l"] = d.radleft_l + d.radright_l
    vv = pd.read_csv("data/raw/oecd/vacancies_annual.csv").pivot_table(index=["REF_AREA", "TIME_PERIOD"], columns="MEASURE", values="OBS_VALUE").reset_index()
    vv["vu"] = vv.VAC_U / vv.REG_UNE
    d = d.merge(vv[["REF_AREA", "TIME_PERIOD", "vu"]].rename(columns={"REF_AREA": "country", "TIME_PERIOD": "year"}), on=["country", "year"], how="left")
    d["vu_l"] = d.groupby("country").vu.shift(1)
    L += ["", "## 4-5. OECD panel (percentage points; country and decade fixed effects; clustered s.e.)", "",
          "| Outcome | Candidate | du3 | Candidate | du3 x candidate | N |", "|---|---|---|---|---|---|"]
    outs = {"IMF core liberalisation": ("imf_core_lib", (1973, 2013)), "OECD index falls > 0.05": ("epl_fall", (1986, 2020))}
    cands = {"bargaining coverage (t-1, %)": "adjcov_l", "change in coverage over 5 years (pp)": "dcov5",
             "radical left + right vote share (t-1, %)": "fringe_l", "radical-right vote share (t-1, %)": "radright_l",
             "vacancies per unemployed (t-1)": "vu_l"}
    for on, (y, (a, bnd)) in outs.items():
        z0 = d[(d.year >= a) & (d.year <= bnd)]
        for cn, cv in cands.items():
            try:
                m, z = xa.lpm(z0, y, f"du3 + {cv} + du3:{cv}")
                L.append(f"| {on} | {cn} | {100 * m.params['du3']:+.1f} ({100 * m.bse['du3']:.1f}) | {100 * m.params[cv]:+.2f} ({100 * m.bse[cv]:.2f}) | "
                         f"{100 * m.params[f'du3:{cv}']:+.2f} ({100 * m.bse[f'du3:{cv}']:.2f}) | {len(z)} ({z.country.nunique()} countries) |")
            except Exception as ex:  # noqa: BLE001
                L.append(f"| {on} | {cn} | error {ex} | | | |")
    de = d[d.country == "DEU"].set_index("year")
    L.append("\nGermany: bargaining coverage " + ", ".join(f"{y} {de.adjcov.get(y):.0f}" for y in (1980, 1995, 2005, 2015, 2018) if pd.notna(de.adjcov.get(y))))
    open("results/gap_explain.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
