"""Robustness of the 'political cost' reading and of the feedback loop (cuts -> fringe votes -> fewer cuts).

A. Is the fringe effect specific to cuts?  Outcomes (OECD panel, 21 countries):
   cuts: IMF core liberalisation; fall of OECD regular-contract EPL index; fall of the unemployment-benefit
   replacement rate (CWEP) > 2 pp; fall of the sick-pay replacement rate (CWEP) > 2 pp; fall of the standard pension
   replacement rate (CWEP) > 2 pp.
   expansions / reversals: IMF core reversal (tightening); rise of the unemployment-benefit replacement rate > 2 pp.
B. Robustness of fringe -> fewer liberalisations: country + year FE; plus country-specific linear trends;
   plus lagged dependent variable; radical left and radical right separately.
C. Backlash: event study of the fringe vote share around liberalisation years (country + year FE),
   k = -4..+6, relative to k = -1; separately for radical left and radical right.
D. Germany: SPD, radical-left and radical-right vote shares at federal elections 1998-2025.
Run: python3 scripts/fringe_tests.py -> results/fringe_tests.md
"""
import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "scripts")
import xc_analysis as xa  # noqa: E402

ISO = {"Australia": "AUS", "Austria": "AUT", "Belgium": "BEL", "Canada": "CAN", "Denmark": "DNK", "Finland": "FIN", "France": "FRA",
       "Germany": "DEU", "Greece": "GRC", "Ireland": "IRL", "Italy": "ITA", "Japan": "JPN", "Netherlands": "NLD", "New Zealand": "NZL",
       "Norway": "NOR", "Portugal": "PRT", "Spain": "ESP", "Sweden": "SWE", "Switzerland": "CHE", "United Kingdom": "GBR", "United States": "USA"}


def cpds():
    c = pd.read_csv("data/raw/xc/CPDS_1960-2020_Update_2022.dta", sep="\t", encoding="latin-1")
    fam = lambda pre: c[[k for k in c.columns if any(k == f"{pre}{i}" for i in range(1, 11))]].fillna(0).sum(axis=1)
    return pd.DataFrame({"country": c.iso, "year": c.year, "radleft": fam("leftsoc") + fam("comm") + fam("postcom"),
                         "radright": fam("right"), "socdem": fam("social"), "elect": c.elect})


def cwep():
    w = pd.read_stata("data/raw/xc/cwed2022/CWEP_Global_2022_12.dta", convert_categoricals=False)
    cc = next(k for k in w.columns if k.upper() in ("COUNTRY", "COUNTRYNAME", "CNTRY"))
    yc = next(k for k in w.columns if k.upper() == "YEAR")
    w = w.rename(columns={cc: "cname", yc: "year"})
    w["country"] = w.cname.map(ISO).fillna(w.cname)
    return w[["country", "year", "UE_RR_S100", "SK_RR_S100", "SP_RR_S100"]]


def main():
    d, _ = xa.build()
    d = d.merge(cpds(), on=["country", "year"], how="left").merge(cwep(), on=["country", "year"], how="left")
    d = d.sort_values(["country", "year"])
    g = d.groupby("country")
    d["fringe"] = d.radleft + d.radright
    for c in ("fringe", "radleft", "radright"):
        d[f"{c}_l"] = g[c].shift(1)
    for v, lab in (("UE_RR_S100", "ue"), ("SK_RR_S100", "sk"), ("SP_RR_S100", "sp")):
        ch = d[v] - g[v].shift(1)
        d[f"{lab}_fall"] = np.where(ch.notna(), (ch < -0.02).astype(float), np.nan)
        d[f"{lab}_rise"] = np.where(ch.notna(), (ch > 0.02).astype(float), np.nan)
    d["trend"] = d.year - 1990
    L = ["# Fringe parties: specificity and feedback", ""]
    outs = [("IMF core liberalisation", "imf_core_lib", 1973, 2013), ("OECD EPL index falls", "epl_fall", 1986, 2020),
            ("UB replacement rate falls", "ue_fall", 1973, 2020), ("Sick-pay replacement rate falls", "sk_fall", 1973, 2020),
            ("Pension replacement rate falls", "sp_fall", 1973, 2020), ("IMF core reversal (tightening)", "imf_core_rev", 1973, 2013),
            ("UB replacement rate rises", "ue_rise", 1973, 2020)]
    L += ["## A. Which reforms does a strong fringe slow down? (pp per point of fringe vote; country + year FE)", "",
          "| Outcome | Mean (%) | du3 | Fringe vote (t-1) | N |", "|---|---|---|---|---|"]
    for name, y, a, b in outs:
        z0 = d[(d.year >= a) & (d.year <= b)]
        m, z = xa.lpm(z0, y, "du3 + fringe_l", fe="C(country) + C(year)")
        L.append(f"| {name} | {100 * z[y].mean():.1f} | {100 * m.params['du3']:+.2f} ({100 * m.bse['du3']:.2f}) | {100 * m.params['fringe_l']:+.2f} ({100 * m.bse['fringe_l']:.2f}) | {len(z)} |")
    L += ["", "## B. Robustness of fringe -> fewer liberalisations (pp per point)", "",
          "| Outcome | Specification | Fringe (t-1) | Radical left (t-1) | Radical right (t-1) | N |", "|---|---|---|---|---|---|"]
    for name, y, a, b in outs[:2]:
        z0 = d[(d.year >= a) & (d.year <= b)].copy()
        z0["ylag"] = z0.groupby("country")[y].shift(1)
        for lab, fe, extra in (("country + year FE", "C(country) + C(year)", ""),
                               ("+ country trends", "C(country) + C(year) + C(country):trend", ""),
                               ("+ lagged outcome", "C(country) + C(year)", " + ylag")):
            m1, z = xa.lpm(z0, y, "du3 + fringe_l" + extra, fe=fe)
            m2, _ = xa.lpm(z0, y, "du3 + radleft_l + radright_l" + extra, fe=fe)
            L.append(f"| {name} | {lab} | {100 * m1.params['fringe_l']:+.2f} ({100 * m1.bse['fringe_l']:.2f}) | "
                     f"{100 * m2.params['radleft_l']:+.2f} ({100 * m2.bse['radleft_l']:.2f}) | {100 * m2.params['radright_l']:+.2f} ({100 * m2.bse['radright_l']:.2f}) | {len(z)} |")
    # C. event study
    L += ["", "## C. Fringe vote share around liberalisation years (pp relative to k = -1; country + year FE; clustered s.e.)", ""]
    for y, (a, b) in (("imf_core_lib", (1975, 2013)), ("epl_fall", (1987, 2016))):
        for party in ("fringe", "radleft", "radright"):
            row = []
            for k in (-4, -2, 0, 2, 4, 6):
                dd = d.copy()
                dd["dep"] = dd.groupby("country")[party].shift(-k) - dd.groupby("country")[party].shift(1)
                z = dd[(dd.year >= a) & (dd.year <= b)].dropna(subset=["dep", y, "du3"])
                m = smf.ols(f"dep ~ {y} + du3 + C(country) + C(year)", data=z).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(z.country)[0]})
                row.append(f"k={k:+d}: {m.params[y]:+.2f} ({m.bse[y]:.2f})")
            L.append(f"- {y}, {party}: " + "; ".join(row))
    # D. Germany
    pol = pd.read_csv("coding/politics_annual.csv")
    e = pol[pol.federal_election_year == 1][["year", "radical_left_vote_share", "far_right_vote_share"]] if "federal_election_year" in pol else pol
    c = cpds()
    de = c[(c.country == "DEU") & (c.elect.notna())][["year", "socdem", "radleft", "radright"]]
    L += ["", "## D. Germany at federal elections (CPDS, % of votes)", ""] + [f"- {int(x.year)}: SPD {x.socdem:.1f}, radical left {x.radleft:.1f}, radical right {x.radright:.1f}" for _, x in de[de.year >= 1994].iterrows()]
    L += ["", "Germany from politics_annual (2021, 2025): " + "; ".join(f"{int(x.year)}: radical left {x.radical_left_vote_share}, radical right {x.far_right_vote_share}" for _, x in pol[pol.year.isin([2021, 2025])].iterrows())]
    open("results/fringe_tests.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
