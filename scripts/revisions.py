"""Checks requested by the panel review (Dec 2026).

1. Unemployment-insurance fund balance (BA) as fiscal trigger.
2. Placebo: future rise in unemployment.
3. Sensitivity of the 'share explained' by low unemployment after 2005.
4. Window choice: legislative lag.
5. OECD panel: post-2005 without programme countries; euro interaction; EPL thresholds.
6. IMF German entries against own coding.
Run: python3 scripts/revisions.py -> results/revisions.md
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
import xc_analysis as xa  # noqa: E402
from reform_controls import firth  # noqa: E402

YEARS = r.YEARS


def ba_series():
    b = pd.read_csv("coding/ba_budget.csv")
    num = lambda c: pd.to_numeric(b[c].astype(str).str.extract(r"(-?\d+\.?\d*)")[0], errors="coerce")
    b["bal"] = num("balance_eur_bn")
    b["exp"] = num("expenditure_eur_bn")
    b = b.drop_duplicates("year").set_index("year")
    share = (b.bal / b.exp).dropna()
    bal = b.bal.dropna()
    out = pd.DataFrame(index=YEARS)
    # mean of the available values in t-1 and t-2 (fills single gaps)
    out["ba_bal"] = [np.nanmean([share.get(t - 1, np.nan), share.get(t - 2, np.nan)]) if any(k in share.index for k in (t - 1, t - 2)) else np.nan for t in YEARS]
    out["ba_def"] = [float(any(bal.get(k, 0) < 0 for k in (t - 1, t - 2))) if any(k in bal.index for k in (t - 1, t - 2)) else np.nan for t in YEARS]
    return out


def oos(y, s, cols, pre_end=2004, drop=()):
    z = pd.concat([y.rename("y"), s[cols]], axis=1).drop(index=[d for d in drop if d in y.index])
    zp = z.loc[:pre_end].dropna()
    X = np.column_stack([np.ones(len(zp))] + [zp[c].values for c in cols])
    b, se, _ = firth(zp.y.values.astype(float), X)
    zq = z.loc[pre_end + 1:].dropna()
    f = lambda Z: 1 / (1 + np.exp(-(np.column_stack([np.ones(len(Z))] + [Z[c].values for c in cols]) @ b)))
    e_act = f(zq).sum()
    e_hi = f(zp).mean() * len(zq)  # post-2005 years with the pre-2005 distribution of the regressors
    k = int(zq.y.sum())
    share = (e_hi - e_act) / (e_hi - k) if e_hi > k else np.nan
    return e_act, e_hi, k, share, len(zq)


def main():
    it = r.items()
    s = r.series().join(ba_series())
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    L = ["# Revisions after panel review", ""]
    # 1 fund balance
    L += ["## 1. Unemployment-insurance fund (BA) balance", "",
          "ba_bal: mean balance as share of expenditure in t-1 and t-2; ba_def: deficit in t-1 or t-2.", ""]
    for cols in (["ba_bal"], ["ba_def"], ["du3", "ba_bal"], ["du3", "ba_def"], ["du3", "ba_def", "ddebt3", "maastricht"]):
        b, se, n, k = r.fit(yc, s, cols)
        L.append("- " + "; ".join(f"{c} {b[i + 1]:+.2f} ({se[i + 1]:.2f})" for i, c in enumerate(cols)) + f" (N {n}, cut years {k})")
    z = pd.concat([yc.rename("y"), s[["du3", "ba_def"]]], axis=1).dropna()
    z["rise"] = z.du3 > 0
    L += ["", "Cross-tab of cut years (share of years with a core cut):", ""]
    for rise in (True, False):
        for dfc in (1.0, 0.0):
            q = z[(z.rise == rise) & (z.ba_def == dfc)]
            L.append(f"- unemployment {'rose' if rise else 'did not rise'}, fund {'in deficit' if dfc else 'not in deficit'}: {int(q.y.sum())} of {len(q)}")
    # 2 placebo
    s["du3_lead"] = s.du3.shift(-3)
    L += ["", "## 2. Placebo: rise in unemployment over the next three years", ""]
    for cols in (["du3_lead"], ["du3", "du3_lead"]):
        b, se, n, k = r.fit(yc, s, cols)
        L.append("- " + "; ".join(f"{c} {b[i + 1]:+.2f} ({se[i + 1]:.2f})" for i, c in enumerate(cols)) + f" (N {n}, cut years {k})")
    # 3 sensitivity of share explained
    L += ["", "## 3. Out of sample 2005-26: expected cut years and share of the gap explained by low unemployment", "",
          "Share = (E_pre - E_actual) / (E_pre - observed); E_pre: expected cut years if 2005-26 had the pre-2005 distribution of regressors.", "",
          "| Variant | E actual | E pre-2005 conditions | Observed | Share explained | Years |", "|---|---|---|---|---|---|"]
    it_h = it.copy()
    hz = it_h.id == "v3-2003-04"  # Hartz IV, counted as a core cut in its year of implementation (2005), as in the IMF data
    it_h.loc[hz, ["target", "direction", "year"]] = ["core", "cut", 2005]
    yh = r.outcome(it_h, "core", ["cut", "deregulation"])
    variants = [("Baseline: du3", yc, ["du3"], ()), ("du3 + fiscal controls", yc, ["du3", "ddebt3", "duic3", "maastricht"], ()),
                ("du3 + fund deficit", yc, ["du3", "ba_def"], ()), ("du2", yc, ["du2"], ()), ("du4", yc, ["du4"], ()),
                ("ILO rate, 3 years", yc, ["dilo3"], ()), ("Hartz IV as core cut in 2005", yh, ["du3"], ()),
                ("Without 1986 and 2019", yc, ["du3"], (1986, 2019)),
                ("Moderate or major cuts", r.outcome(it, "core", ["cut", "deregulation"], min_size=2), ["du3"], ())]
    for name, y, cols, drop in variants:
        e, eh, k, sh, n = oos(y, s, cols, drop=drop)
        L.append(f"| {name} | {e:.1f} | {eh:.1f} | {k} | {sh:.2f} | {n} |")
    L.append(f"\nHartz IV items recoded: {int(hz.sum())}")
    # 4 legislative lag
    L += ["", "## 4. Window choice", ""]
    for k_ in (1, 2, 3, 4):
        b, se, n, k = r.fit(yc, s, [f"du{k_}"])
        L.append(f"- du{k_}: {b[1]:+.2f} ({se[1]:.2f}); z {b[1] / se[1]:.2f}")
    # 5 panel
    d, _ = xa.build()
    prog = ["GRC", "PRT", "IRL", "ESP"]
    euro = {"AUT": 1999, "BEL": 1999, "FIN": 1999, "FRA": 1999, "DEU": 1999, "IRL": 1999, "ITA": 1999, "NLD": 1999, "PRT": 1999, "ESP": 1999, "GRC": 2001}
    d["euro"] = [int(c in euro and y >= euro[c]) for c, y in zip(d.country, d.year)]
    e = d["oecd_epl_r_v1"]; g = d.groupby("country")["oecd_epl_r_v1"].shift(1)
    d["epl_fall_any"] = np.where(e.notna() & g.notna(), ((e - g) < -1e-9).astype(float), np.nan)
    d["epl_fall_10"] = np.where(e.notna() & g.notna(), ((e - g) < -0.10).astype(float), np.nan)
    L += ["", "## 5. OECD panel (percentage points; clustered s.e.)", "",
          "| Outcome | Sample | du3 | du3 × post-2005 | du3 × euro | N |", "|---|---|---|---|---|---|"]
    outs = {"IMF core liberalisation": ("imf_core_lib", (1973, 2013)), "IMF temporary contracts": ("imf_temp_lib", (1973, 2013)),
            "OECD index falls > 0.05": ("epl_fall", (1986, 2025)), "OECD index falls > 0.10": ("epl_fall_10", (1986, 2025)),
            "OECD index falls, any": ("epl_fall_any", (1986, 2025))}
    for name, (y, (a, bnd)) in outs.items():
        for lab, z0 in (("all 21", d), ("without GRC, PRT, IRL, ESP", d[~d.country.isin(prog)])):
            z0 = z0[(z0.year >= a) & (z0.year <= bnd)]
            m, z = xa.lpm(z0, y, "du3 + du3:post2005")
            m2, _ = xa.lpm(z0, y, "du3 + du3:euro")
            L.append(f"| {name} | {lab} | {100 * m.params['du3']:+.1f} ({100 * m.bse['du3']:.1f}) | {100 * m.params['du3:post2005']:+.1f} ({100 * m.bse['du3:post2005']:.1f}) | "
                     f"{100 * m2.params['du3:euro']:+.1f} ({100 * m2.bse['du3:euro']:.1f}) | {len(z)} |")
    # 6 IMF vs own coding for Germany
    de = d[(d.country == "DEU") & (d.year.between(1973, 2013))]
    imf_years = sorted(de[de.imf_core_lib == 1].year.astype(int))
    own = sorted(t for t in YEARS if yc.get(t, 0) == 1 and 1973 <= t <= 2013)
    L += ["", "## 6. Germany: IMF core liberalisations against own core-cut years (1973-2013)", "",
          f"- IMF: {imf_years}", f"- Own coding (year of passage): {own}",
          f"- IMF years within one year of an own cut year: {sum(any(abs(a - o) <= 1 for o in own) for a in imf_years)} of {len(imf_years)}"]
    open("results/revisions.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
