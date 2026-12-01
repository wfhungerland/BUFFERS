"""Referee round 4, finding 1: reversion in the election design.

Big radical-right gains follow elevated liberalisation before the election (backlash), so part of the post-election
fall may be a return to normal. Checks, for the IMF core indicator and falls of the OECD index:
a. window-level regression of the gain on the pre-election liberalisation rate (years -3..-1);
b. stacked design with post x pre-election rate (conditions on the outcome; bounds the reversion share);
c. only windows without any liberalisation in years -3..-1 (also conditions on the outcome);
d. post x liberalisation rate in years -6..-4, which lies outside the window and does not condition on its outcome;
e. only elections with no liberalisation in years -6..-1.
Run: python3 scripts/kkk_round4.py -> results/kkk_round4.md
"""
import sys

import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "scripts")
import election_design as ed  # noqa: E402
import xc_analysis as xa  # noqa: E402


def fit(f, z):
    z = z.reset_index(drop=True)
    return smf.ols(f, data=z).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(z.country)[0]})


def main():
    d, _ = xa.build()
    c = ed.cpds()
    L = ["# Referee round 4: reversion in the election design", "", "pp of annual probability per pp of radical-right gain; window and year FE; clustered s.e.", ""]
    for name, y, a, b in (("IMF core liberalisation", "imf_core_lib", 1973, 2013), ("OECD index falls > 0.05", "epl_fall", 1986, 2020)):
        s = ed.stack(d, c, y, a, b, "rr").dropna(subset=["gain"])
        s["prelib"] = s.win.map(s[s.post == 0].groupby("win")[y].mean())
        # liberalisation rate in years -6..-4 relative to the election
        dd = d.set_index(["country", "year"])[y]
        s["E"] = s.win.str[3:].astype(int)
        early = {w: pd.Series([dd.get((g, e + k)) for k in (-6, -5, -4)]).mean() for w, g, e in s[["win", "country", "E"]].drop_duplicates().itertuples(index=False)}
        s["early"] = s.win.map(early)
        f = f"{y} ~ post:gain + post + du3 + C(win) + C(year)"
        m0 = fit(f, s)
        sp = s.dropna(subset=["prelib"])
        w = sp.groupby("win").agg(gain=("gain", "first"), prelib=("prelib", "first"), country=("country", "first"), du=("du3", "mean"))
        mw = fit("gain ~ prelib + du", w)
        mb = fit(f.replace("post +", "post:prelib + post +"), sp)
        zc = sp[sp.prelib == 0]
        mc = fit(f, zc)
        se_ = s.dropna(subset=["early"])
        md = fit(f.replace("post +", "post:early + post +"), se_)
        ze = se_[(se_.early == 0) & (se_.win.map(s[s.post == 0].groupby("win")[y].sum()).fillna(0) == 0)]
        me = fit(f, ze)
        k = "post:gain"
        r = lambda m: f"{100 * m.params[k]:+.2f} ({100 * m.bse[k]:.2f})"
        big = s[s.gain >= 3]
        L += [f"## {name}", "",
              f"- baseline: {r(m0)}; windows {s.win.nunique()}",
              f"- big-gain windows (>= 3 points): before {100 * big[big.post == 0][y].mean():.1f} %, after {100 * big[big.post == 1][y].mean():.1f} %; "
              f"other windows before {100 * s[(s.gain < 3) & (s.post == 0)][y].mean():.1f} %, after {100 * s[(s.gain < 3) & (s.post == 1)][y].mean():.1f} %",
              f"- a. gain on pre-election rate (years -3..-1): {mw.params['prelib']:+.2f} ({mw.bse['prelib']:.2f}) points per unit; windows {len(w)}",
              f"- b. with post x pre-election rate: {r(mb)}",
              f"- c. windows without liberalisation in years -3..-1: {r(mc)}; windows {zc.win.nunique()} of {sp.win.nunique()}",
              f"- d. with post x rate in years -6..-4: {r(md)}; post x early {100 * md.params['post:early']:+.2f} ({100 * md.bse['post:early']:.2f}); windows {se_.win.nunique()}",
              f"- e. elections without liberalisation in years -6..-1: {r(me)}; windows {ze.win.nunique()}", ""]
    open("results/kkk_round4.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
