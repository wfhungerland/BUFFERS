"""Trade channel (comments of trade economists).

China import share = imports from China / total imports (UN Comtrade, HS, from 1988), percent.
1. Election design with the change in the China import share over the window (yearly control), and with
   post x gain x high exposure split.
2. Compensation hypothesis (Rodrik 1998): do liberalisations become rarer when the China import share rises?
   Panel LPM with country and year FE, 1991-2013 (IMF) and 1991-2020 (OECD index).
3. Does the China shock predict radical-right gains at elections (first stage of the concern)?
4. Germany: China import share and its change, selected years.
Run: python3 scripts/trade_tests.py -> results/trade_tests.md
"""
import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "scripts")
import election_design as ed  # noqa: E402
import xc_analysis as xa  # noqa: E402


def main():
    d, _ = xa.build()
    ci = pd.read_csv("coding/china_imports.csv")
    ci["cs"] = 100 * ci.imports_china_usd / ci.imports_world_usd
    d = d.merge(ci[["country", "year", "cs"]], on=["country", "year"], how="left").sort_values(["country", "year"])
    g = d.groupby("country")
    d["dcs3"] = d.cs - g.cs.shift(3)
    d["cs_l"] = g.cs.shift(1)
    c = ed.cpds()
    L = ["# Trade channel", "", "China import share: imports from China in percent of total imports (UN Comtrade).", ""]
    de = d[d.country == "DEU"].set_index("year")
    L.append("Germany, China import share: " + ", ".join(f"{y} {de.cs.get(y):.1f}" for y in (1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024) if pd.notna(de.cs.get(y))))
    L += ["", "## 1. Election design with China exposure (pp per pp of radical-right gain)", ""]
    for name, y, a, b in (("IMF core liberalisation", "imf_core_lib", 1991, 2013), ("OECD index falls > 0.05", "epl_fall", 1991, 2020)):
        s = ed.stack(d, c, y, a, b, "rr").merge(d[["country", "year", "dcs3", "cs"]], on=["country", "year"], how="left")
        s = s.dropna(subset=["dcs3"])
        cl = {"groups": pd.factorize(s.country)[0]}
        m0 = smf.ols(f"{y} ~ post:gain + post + du3 + C(win) + C(year)", data=s).fit(cov_type="cluster", cov_kwds=cl)
        m1 = smf.ols(f"{y} ~ post:gain + post + du3 + dcs3 + C(win) + C(year)", data=s).fit(cov_type="cluster", cov_kwds=cl)
        L.append(f"- {name}, 1991 on: without trade control {100 * m0.params['post:gain']:+.2f} ({100 * m0.bse['post:gain']:.2f}); "
                 f"with 3-year change in China import share {100 * m1.params['post:gain']:+.2f} ({100 * m1.bse['post:gain']:.2f}); "
                 f"China change {100 * m1.params['dcs3']:+.2f} ({100 * m1.bse['dcs3']:.2f}) pp per pp; windows {s.win.nunique()}, obs {len(s)}")
        # window-level exposure: change in China share over the window
        wexp = s.groupby("win").apply(lambda z: z.loc[z.rel == 3, "cs"].mean() - z.loc[z.rel == -3, "cs"].mean())
        s["wx"] = s.win.map(wexp)
        s2 = s.dropna(subset=["wx"])
        m2 = smf.ols(f"{y} ~ post:gain + post:wx + post + du3 + C(win) + C(year)", data=s2).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(s2.country)[0]})
        L.append(f"  - with post x change in China share over the window: gain {100 * m2.params['post:gain']:+.2f} ({100 * m2.bse['post:gain']:.2f}); "
                 f"China {100 * m2.params['post:wx']:+.2f} ({100 * m2.bse['post:wx']:.2f}); windows {s2.win.nunique()}")
    L += ["", "## 2. Compensation hypothesis: liberalisation and the China import share (pp per pp; country and year FE)", ""]
    for name, y, a, b in (("IMF core liberalisation", "imf_core_lib", 1991, 2013), ("OECD index falls > 0.05", "epl_fall", 1991, 2020)):
        z0 = d[(d.year >= a) & (d.year <= b)]
        for f in ("du3 + dcs3", "du3 + cs_l"):
            m, z = xa.lpm(z0, y, f, fe="C(country) + C(year)")
            k = f.split(" + ")[1]
            L.append(f"- {name}: {f}: du3 {100 * m.params['du3']:+.2f} ({100 * m.bse['du3']:.2f}); {k} {100 * m.params[k]:+.2f} ({100 * m.bse[k]:.2f}); N {len(z)}")
    L += ["", "## 3. China exposure and radical-right gains at elections", ""]
    rows = []
    for ctry, gg in c.sort_values("year").groupby("country"):
        gg = gg.set_index("year")
        for E in gg[gg.elect.notna()].index:
            if E - 1 in gg.index:
                rows.append({"country": ctry, "year": E, "gain": gg.loc[E, "rr"] - gg.loc[E - 1, "rr"]})
    e = pd.DataFrame(rows).merge(d[["country", "year", "dcs3", "du3"]], on=["country", "year"], how="inner").dropna()
    e = e[e.year >= 1991]
    m = smf.ols("gain ~ dcs3 + du3 + C(country) + C(year)", data=e).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(e.country)[0]})
    L.append(f"- Radical-right gain on 3-year change in China import share: {m.params['dcs3']:+.2f} ({m.bse['dcs3']:.2f}) points per pp; rise in unemployment {m.params['du3']:+.2f} ({m.bse['du3']:.2f}); elections {len(e)}")
    open("results/trade_tests.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
