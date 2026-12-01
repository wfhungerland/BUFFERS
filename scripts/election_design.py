"""Election-level design for the radical-right association (referee round 2, finding 3).

Vote shares jump at elections. For each general election in the 21 OECD countries (CPDS election dates), take the
three calendar years before and the three after the election year (the election year itself is dropped, since
reforms that year may fall on either side). Stacked difference-in-differences:
    lib = b * post x gain + post + du3 + window fixed effects + calendar-year fixed effects,
where gain is the change in the radical-right vote share at that election (pp), and the window fixed effects absorb
the level of each window, including the pre-election vote share. Standard errors clustered by country.
Event-study version: gain interacted with each relative year (-3..+3, base -1).
Outcomes: IMF core liberalisation (1973-2013), fall of the OECD regular-contract index by more than 0.05 (1986-2020).
Placebo: gain in the radical-left vote share.
Run: python3 scripts/election_design.py -> results/election_design.md
"""
import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "scripts")
import xc_analysis as xa  # noqa: E402


def cpds():
    c = pd.read_csv("data/raw/xc/CPDS_1960-2020_Update_2022.dta", sep="\t", encoding="latin-1")
    fam = lambda pre: c[[k for k in c.columns if any(k == f"{pre}{i}" for i in range(1, 11))]].fillna(0).sum(axis=1)
    return pd.DataFrame({"country": c.iso, "year": c.year, "elect": c.elect,
                         "rr": fam("right"), "rl": fam("leftsoc") + fam("comm") + fam("postcom")})


def stack(d, c, y, a, b, party):
    rows = []
    for ctry, g in c.sort_values("year").groupby("country"):
        g = g.set_index("year")
        el = g[g.elect.notna()]
        for E in el.index:
            if E - 1 not in g.index:
                continue
            gain = g.loc[E, party] - g.loc[E - 1, party]
            for k in (-3, -2, -1, 1, 2, 3):
                rows.append({"country": ctry, "year": E + k, "rel": k, "win": f"{ctry}{E}", "gain": gain, "pre_share": g.loc[E - 1, party]})
    s = pd.DataFrame(rows).merge(d[["country", "year", y, "du3"]], on=["country", "year"], how="inner")
    s = s[(s.year >= a) & (s.year <= b)].dropna(subset=[y, "du3"])
    s["post"] = (s.rel > 0).astype(float)
    return s


def main():
    d, _ = xa.build()
    c = cpds()
    L = ["# Election-level design", "", "pp of annual probability per pp of vote-share gain at the election; window and year FE; clustered s.e.", ""]
    for name, y, a, b in (("IMF core liberalisation", "imf_core_lib", 1973, 2013), ("OECD index falls > 0.05", "epl_fall", 1986, 2020)):
        for party, lab in (("rr", "radical right"), ("rl", "radical left (placebo)")):
            s = stack(d, c, y, a, b, party)
            m = smf.ols(f"{y} ~ post:gain + post + du3 + C(win) + C(year)", data=s).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(s.country)[0]})
            L.append(f"- {name}, {lab}: post x gain {100 * m.params['post:gain']:+.2f} ({100 * m.bse['post:gain']:.2f}); "
                     f"windows {s.win.nunique()}, obs {len(s)}, mean gain {s.gain.mean():+.2f}, sd {s.gain.std():.2f}")
            if party == "rr":
                for k in (-3, -2, 1, 2, 3):
                    s[f"g{k + 3}"] = s.gain * (s.rel == k)
                f = " + ".join(f"g{k + 3}" for k in (-3, -2, 1, 2, 3))
                m2 = smf.ols(f"{y} ~ {f} + C(rel) + du3 + C(win) + C(year)", data=s).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(s.country)[0]})
                L.append("  - event study (base year -1): " + "; ".join(f"{k:+d}: {100 * m2.params[f'g{k + 3}']:+.2f} ({100 * m2.bse[f'g{k + 3}']:.2f})" for k in (-3, -2, 1, 2, 3)))
                big = s[s.gain >= 3]
                L.append(f"  - windows with a radical-right gain of 3 points or more: {big.win.nunique()}; mean outcome before {100 * big[big.post == 0][y].mean():.1f} %, after {100 * big[big.post == 1][y].mean():.1f} %; "
                         f"other windows before {100 * s[(s.gain < 3) & (s.post == 0)][y].mean():.1f} %, after {100 * s[(s.gain < 3) & (s.post == 1)][y].mean():.1f} %")
    open("results/election_design.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
