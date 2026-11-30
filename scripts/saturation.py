"""Test of the saturation hypothesis: was there little left to cut in Germany after the Hartz reforms?

1. Levels: Germany against the OECD median and rank, 1985-2019, for the OECD EPL index for regular contracts
   (version 1), the CWEP unemployment replacement rate (single, 100 % APW), benefit duration (weeks, worker aged 40)
   and the CWEP unemployment generosity score.
2. Panel (21 countries): do core liberalisations depend on how much protection there is to cut (lagged EPL level,
   lagged replacement rate) and on recent cuts (core liberalisation in the previous three years), given Δu3?
   Linear probability, country and decade fixed effects, clustered s.e. Outcomes: IMF core liberalisation (1973-2013),
   fall in the OECD regular-contract index (1986-2025).
3. Germany: core cuts (systematic coding) with Δu3 and a refractory indicator (core cut in the previous three years);
   expected core-cut years 2005-26 from a 1968-2004 fit, with and without the refractory term.
Run: python3 scripts/saturation.py -> results/saturation.md
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
import xc_analysis as xa  # noqa: E402
from reform_controls import firth  # noqa: E402


def main():
    d, _ = xa.build()
    L = ["# Saturation test", "", "## 1. Germany against the OECD (median of 21 countries; rank = number of countries above Germany)", "",
         "| Measure | 1985 | 1995 | 2004 | 2010 | 2019 |", "|---|---|---|---|---|---|"]
    names = {"oecd_epl_r_v1": "EPL regular contracts (0-6)", "cwed_ue_rr_single_100": "UI replacement rate (share)",
             "cwed_ue_dur_weeks_40": "UI duration, weeks (age 40)", "cwed_ue_generosity": "CWEP UI generosity score"}
    for v, lab in names.items():
        x = d.pivot_table(index="year", columns="country", values=v)
        cells = []
        for y in (1985, 1995, 2004, 2010, 2019):
            if y in x.index and not np.isnan(x.loc[y].get("DEU", np.nan)):
                cells.append(f"DEU {x.loc[y, 'DEU']:.2f} / median {x.loc[y].median():.2f} / {int((x.loc[y] > x.loc[y, 'DEU']).sum())} above")
            else:
                cells.append("")
        L.append(f"| {lab} | " + " | ".join(cells) + " |")
    g = d.groupby("country")
    d["epl_lag"] = g["oecd_epl_r_v1"].shift(1)
    d["rr_lag"] = g["cwed_ue_rr_single_100"].shift(1)
    d["recent"] = g["imf_core_lib"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).max())
    d["recent_epl"] = g["epl_fall"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).max())
    L += ["", "## 2. Panel: room to cut and recent cuts (percentage points; clustered s.e.)", "",
          "| Outcome | Δu3 | Lagged EPL level (per point) | Lagged replacement rate (per 0.1) | Cut in previous 3 years | N |", "|---|---|---|---|---|---|"]
    for name, y, rec, (a, b) in (("IMF core liberalisation", "imf_core_lib", "recent", (1986, 2013)),
                                 ("OECD regular EPL falls", "epl_fall", "recent_epl", (1986, 2020))):
        z0 = d[(d.year >= a) & (d.year <= b)].copy()
        z0["rr10"] = z0.rr_lag * 10
        m, z = xa.lpm(z0, y, f"du3 + epl_lag + rr10 + {rec}")
        L.append(f"| {name} | {100 * m.params['du3']:+.1f} ({100 * m.bse['du3']:.1f}) | {100 * m.params['epl_lag']:+.1f} ({100 * m.bse['epl_lag']:.1f}) | "
                 f"{100 * m.params['rr10']:+.1f} ({100 * m.bse['rr10']:.1f}) | {100 * m.params[rec]:+.1f} ({100 * m.bse[rec]:.1f}) | {len(z)} |")
        # predicted German probabilities 2005-13/20 from the panel model vs observed
        de = z[(z.country == "DEU") & (z.year >= 2005)]
        if len(de):
            L.append(f"|  | German years {int(de.year.min())}-{int(de.year.max())}: fitted probability sum {m.fittedvalues.loc[de.index].sum():.2f}, observed {int(de[y].sum())} |  |  |  |  |")
    # Germany: refractory term
    it = r.items(); s = r.series()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    s["recent"] = yc.shift(1).rolling(3, min_periods=1).max()
    s["recent5"] = yc.shift(1).rolling(5, min_periods=1).sum()
    L += ["", "## 3. Germany: refractory periods after cut clusters (Firth logit, 1968-2026)", ""]
    for cols in (["du3"], ["du3", "recent"], ["du3", "recent5"]):
        b, se, n, k = r.fit(yc, s, cols)
        L.append("- " + "; ".join(f"{c} {b[i + 1]:+.2f} ({se[i + 1]:.2f})" for i, c in enumerate(cols)) + f" (N {n}, cut years {k})")
    z = pd.concat([yc.rename("y"), s[["du3", "recent"]]], axis=1)
    pre = z.loc[:2004].dropna()
    for cols in (["du3"], ["du3", "recent"]):
        X = np.column_stack([np.ones(len(pre))] + [pre[c].values for c in cols])
        b, se, _ = firth(pre.y.values.astype(float), X)
        post = z.loc[2005:].dropna()
        p = 1 / (1 + np.exp(-(np.column_stack([np.ones(len(post))] + [post[c].values for c in cols]) @ b)))
        L.append(f"- Out of sample 2005-26 with {', '.join(cols)}: expected {p.sum():.1f} core-cut years, observed {int(post.y.sum())}.")
    open("results/saturation.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
