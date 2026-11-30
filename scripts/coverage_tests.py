"""Direction and source of the coverage interaction (rising unemployment triggers liberalisation more where
collective-bargaining coverage is high).

1. Baseline: du3 x coverage(t-1), country + year FE.
2. Union density: add du3 x union density(t-1); is coverage just a proxy for union strength?
3. Older coverage: du3 x coverage(t-5).
4. Between or within: split coverage into the country mean and the deviation from it.
5. Reverse direction: does coverage fall after liberalisations? Event study, country + year FE.
Run: python3 scripts/coverage_tests.py -> results/coverage_tests.md
"""
import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "scripts")
import xc_analysis as xa  # noqa: E402


def main():
    d, _ = xa.build()
    c = pd.read_csv("data/raw/xc/CPDS_1960-2020_Update_2022.dta", sep="\t", encoding="latin-1")
    c = c[["iso", "year", "adjcov", "ud"]].rename(columns={"iso": "country"})
    # CPDS coverage is partly 5-yearly before 1995; interpolate within country
    c = c.sort_values(["country", "year"])
    c[["adjcov", "ud"]] = c.groupby("country")[["adjcov", "ud"]].transform(lambda s: s.interpolate(limit_area="inside"))
    d = d.merge(c, on=["country", "year"], how="left").sort_values(["country", "year"])
    g = d.groupby("country")
    d["cov_l"] = g.adjcov.shift(1)
    d["cov_l5"] = g.adjcov.shift(5)
    d["ud_l"] = g.ud.shift(1)
    d["cov_mean"] = g.cov_l.transform("mean")
    d["cov_dev"] = d.cov_l - d.cov_mean
    L = ["# Coverage interaction: direction and source", "",
         "Coefficients in pp; country + year fixed effects; s.e. clustered by country. Coverage and density in %.", ""]
    for name, y, a, b in (("IMF core liberalisation", "imf_core_lib", 1973, 2013), ("OECD EPL index falls", "epl_fall", 1986, 2020)):
        z0 = d[(d.year >= a) & (d.year <= b)]
        L += [f"## {name}", "", "| Model | du3 x coverage | du3 x other | N |", "|---|---|---|---|"]
        specs = [("1 baseline", "du3 + cov_l + du3:cov_l", "du3:cov_l", None),
                 ("2 with union density", "du3 + cov_l + du3:cov_l + ud_l + du3:ud_l", "du3:cov_l", "du3:ud_l"),
                 ("2b union density only", "du3 + ud_l + du3:ud_l", None, "du3:ud_l"),
                 ("3 coverage five years earlier", "du3 + cov_l5 + du3:cov_l5", "du3:cov_l5", None),
                 ("4 between (country mean) and within (deviation)", "du3 + cov_dev + du3:cov_mean + du3:cov_dev", "du3:cov_dev", "du3:cov_mean")]
        for lab, f, k1, k2 in specs:
            m, z = xa.lpm(z0, y, f, fe="C(country) + C(year)")
            s1 = f"{100 * m.params[k1]:+.3f} ({100 * m.bse[k1]:.3f})" if k1 else ""
            s2 = f"{k2}: {100 * m.params[k2]:+.3f} ({100 * m.bse[k2]:.3f})" if k2 else ""
            L.append(f"| {lab} | {s1} | {s2} | {len(z)} |")
        L.append("")
    # 5 reverse direction
    L += ["## 5. Coverage around liberalisation years (pp relative to t-1)", ""]
    for y, (a, b) in (("imf_core_lib", (1975, 2013)), ("epl_fall", (1987, 2016))):
        row = []
        for k in (-4, -2, 0, 2, 4, 6):
            dd = d.copy()
            dd["dep"] = dd.groupby("country").adjcov.shift(-k) - dd.groupby("country").adjcov.shift(1)
            z = dd[(dd.year >= a) & (dd.year <= b)].dropna(subset=["dep", y, "du3"])
            m = smf.ols(f"dep ~ {y} + du3 + C(country) + C(year)", data=z).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(z.country)[0]})
            row.append(f"k={k:+d}: {m.params[y]:+.2f} ({m.bse[y]:.2f})")
        L.append(f"- {y}: " + "; ".join(row))
    de = d[d.country == "DEU"].set_index("year")
    L += ["", "Germany, coverage / union density: " + ", ".join(f"{yy} {de.adjcov.get(yy):.0f}/{de.ud.get(yy):.0f}" for yy in (1980, 1990, 2000, 2005, 2010, 2018) if pd.notna(de.adjcov.get(yy)))]
    open("results/coverage_tests.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
