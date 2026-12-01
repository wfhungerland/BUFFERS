"""Panel review round 3.

A. Election design, hardened: controls for the change in the output gap and in net migration over the window;
   without 2015-17; gains in bins; randomisation inference (gains reshuffled across elections within country);
   wild-cluster bootstrap (Rademacher, by country).
B. Coordinated vs liberal market economies (Hall and Soskice 2001): post-2005 interaction by group.
C. Fiscal space: long-term interest rate minus nominal GDP growth (r - g, AMECO) in the German annual model and
   in the panel.
D. Outlook 2026-28 and counterfactual 2022-25 under the 1968-2004 annual model and the all-years model with a
   post-2005 indicator.
Run: python3 scripts/panel_round3.py -> results/panel_round3.md
"""
import os
import re
import sys
import urllib.request

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, "scripts")
import election_design as ed  # noqa: E402
import reform_v3 as r  # noqa: E402
import xc_analysis as xa  # noqa: E402
from reform_controls import firth  # noqa: E402

RAW = "data/raw/xc"
ISO = ["AUS", "AUT", "BEL", "CAN", "DNK", "FIN", "FRA", "DEU", "GRC", "IRL", "ITA", "JPN", "NLD", "NZL", "NOR", "PRT",
       "ESP", "SWE", "CHE", "GBR", "USA", "D_W"]
LME = ["AUS", "CAN", "IRL", "NZL", "GBR", "USA"]
CME = ["AUT", "BEL", "DNK", "FIN", "DEU", "JPN", "NLD", "NOR", "SWE", "CHE"]
YEARS = list(range(1960, 2028))
NAMEMAP = {"Australia": "AUS", "Austria": "AUT", "Belgium": "BEL", "Canada": "CAN", "Denmark": "DNK", "Finland": "FIN",
           "France": "FRA", "Germany": "DEU", "West Germany": "D_W", "Greece": "GRC", "Ireland": "IRL", "Italy": "ITA",
           "Japan": "JPN", "Netherlands": "NLD", "New Zealand": "NZL", "Norway": "NOR", "Portugal": "PRT", "Spain": "ESP",
           "Sweden": "SWE", "Switzerland": "CHE", "United Kingdom": "GBR", "United States": "USA"}


def ameco(full):
    path = f"{RAW}/ameco_{full}_21c.html"
    if not os.path.exists(path):
        url = (f"https://ec.europa.eu/economy_finance/ameco/wq/series?fullVariable={full}&countries=" + ",".join(ISO)
               + "&years=" + ",".join(map(str, YEARS)) + "&lastYear=0&defaultCountries=0")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        with urllib.request.urlopen(req, timeout=180) as resp, open(path, "wb") as f:
            f.write(resp.read())
    rows = []
    for row in re.findall(r"<tr.*?</tr>", open(path, encoding="utf-8").read(), re.S):
        c = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        if c and c[0] in NAMEMAP:
            for y, v in zip(YEARS, c[3:]):
                if v not in ("", "NA"):
                    rows.append({"country": NAMEMAP[c[0]], "year": y, "value": float(v)})
    df = pd.DataFrame(rows)
    de = df[df.country == "DEU"]
    dw = df[(df.country == "D_W") & (df.year <= 1990)]
    df = pd.concat([df[~df.country.isin(["DEU", "D_W"])], dw.assign(country="DEU"), de[de.year >= 1991]])
    return df.set_index(["country", "year"]).value


def wild_boot(s, y, formula, term, B=499, seed=1):
    m = smf.ols(formula, data=s).fit()
    m0 = smf.ols(formula.replace(f" + {term}", ""), data=s).fit()  # restricted model (term = 0)
    cl = pd.factorize(s.country)[0]
    t_obs = smf.ols(formula, data=s).fit(cov_type="cluster", cov_kwds={"groups": cl}).tvalues[term]
    rng = np.random.default_rng(seed)
    ts = []
    G = cl.max() + 1
    for _ in range(B):
        w = rng.choice([-1.0, 1.0], G)[cl]
        ss = s.copy()
        ss[y] = m0.fittedvalues + m0.resid * w
        mb = smf.ols(formula, data=ss).fit(cov_type="cluster", cov_kwds={"groups": cl})
        ts.append(mb.tvalues[term])
    return m.params[term], (np.abs(ts) >= abs(t_obs)).mean()


def main():
    L = ["# Panel review round 3", ""]
    d, _ = xa.build()
    c = ed.cpds()
    gap = ameco("1.0.0.0.AVGDGP")
    mig = ameco("1.0.0.0.NETM")  # net migration, 1000 persons
    pop = ameco("1.0.0.0.NPTD")  # total population, 1000 persons
    ltr = ameco("1.1.0.0.ILN")  # long-term interest rate
    ngdp = ameco("1.0.0.0.UVGD")  # nominal GDP
    d = d.set_index(["country", "year"])
    d["gap"] = gap.reindex(d.index)
    d["migr"] = (mig / pop * 100).reindex(d.index)  # net migration, % of population
    gn = ngdp.groupby(level=0).pct_change() * 100
    d["rg"] = (ltr - gn).reindex(d.index)
    d = d.reset_index()
    # ---------- A. election design
    L += ["## A. Election design, hardened (pp per pp of radical-right gain)", ""]
    for name, y, a, b in (("IMF core liberalisation", "imf_core_lib", 1973, 2013), ("OECD index falls > 0.05", "epl_fall", 1986, 2020)):
        s = ed.stack(d, c, y, a, b, "rr")
        s = s.merge(d[["country", "year", "gap", "migr"]], on=["country", "year"], how="left")
        base = f"{y} ~ post + du3 + C(win) + C(year) + post:gain"
        cl = lambda z: {"groups": pd.factorize(z.country)[0]}
        res = []
        m = smf.ols(base, data=s).fit(cov_type="cluster", cov_kwds=cl(s))
        res.append(("baseline", m.params["post:gain"], m.bse["post:gain"], len(s)))
        s2 = s.dropna(subset=["gap", "migr"])
        m = smf.ols(base + " + gap + migr", data=s2).fit(cov_type="cluster", cov_kwds=cl(s2))
        res.append(("+ output gap and net migration (yearly)", m.params["post:gain"], m.bse["post:gain"], len(s2)))
        s3 = s[~s.year.between(2015, 2017)]
        m = smf.ols(base, data=s3).fit(cov_type="cluster", cov_kwds=cl(s3))
        res.append(("without 2015-17", m.params["post:gain"], m.bse["post:gain"], len(s3)))
        m = smf.ols(f"{y} ~ post + du3 + C(win) + post:gain", data=s).fit(cov_type="cluster", cov_kwds=cl(s))
        res.append(("without year fixed effects", m.params["post:gain"], m.bse["post:gain"], len(s)))
        for lab, bb, se, n in res:
            L.append(f"- {name}, {lab}: {100 * bb:+.2f} ({100 * se:.2f}), N {n}")
        # leave one country out
        est = {k: 100 * smf.ols(base, data=s[s.country != k]).fit().params["post:gain"] for k in sorted(s.country.unique())}
        lo, hi = min(est, key=est.get), max(est, key=est.get)
        L.append(f"- {name}, leave one country out: {est[lo]:+.2f} (without {lo}) to {est[hi]:+.2f} (without {hi})")
        # bins
        s["bin"] = pd.cut(s.gain, [-100, 0, 1, 3, 6, 100], labels=["loss", "0-1", "1-3", "3-6", ">6"], right=False)
        labs = {"b1": "0-1", "b2": "1-3", "b3": "3-6", "b4": ">6"}
        for k, bn in labs.items():
            s[k] = (s.bin == bn).astype(float) * s.post
        m = smf.ols(f"{y} ~ post + du3 + C(win) + C(year) + b1 + b2 + b3 + b4", data=s).fit(cov_type="cluster", cov_kwds=cl(s))
        L.append(f"- {name}, post-election change by gain bin (base: losses): " + "; ".join(
            f"{bn}: {100 * m.params[k]:+.1f} ({100 * m.bse[k]:.1f}), {s[s.bin == bn].win.nunique()} windows" for k, bn in labs.items()))
        # randomisation inference: reshuffle gains across elections within country
        obs = smf.ols(base, data=s).fit().params["post:gain"]
        rng = np.random.default_rng(7)
        wins = s[["win", "country", "gain"]].drop_duplicates("win")
        perm = []
        for _ in range(300):
            g2 = wins.copy()
            g2["gain"] = g2.groupby("country").gain.transform(lambda v: rng.permutation(v.values))
            sp = s.drop(columns="gain").merge(g2[["win", "gain"]], on="win")
            perm.append(smf.ols(base, data=sp).fit().params["post:gain"])
        L.append(f"- {name}, randomisation inference (300 within-country reshuffles): p = {(np.abs(perm) >= abs(obs)).mean():.3f}")
        bcoef, bp = wild_boot(s, y, f"{y} ~ post + du3 + C(win) + C(year) + post:gain", "post:gain", B=299)
        L.append(f"- {name}, wild-cluster bootstrap (299 draws, Rademacher, 21 clusters): p = {bp:.3f}")
    # ---------- B. CME vs LME
    L += ["", "## B. Post-2005 change in the response to unemployment, by variety of capitalism (pp per pp)", ""]
    for name, y, a, b in (("IMF core liberalisation", "imf_core_lib", 1973, 2013), ("OECD index falls > 0.05", "epl_fall", 1986, 2020)):
        for grp, members in (("coordinated", CME), ("liberal", LME), ("mediterranean", ["FRA", "GRC", "ITA", "PRT", "ESP"])):
            z0 = d[(d.year >= a) & (d.year <= b) & d.country.isin(members)]
            m, z = xa.lpm(z0, y, "du3 + du3:post2005")
            L.append(f"- {name}, {grp} ({z.country.nunique()} countries): du3 {100 * m.params['du3']:+.2f} ({100 * m.bse['du3']:.2f}); du3 x post-2005 {100 * m.params['du3:post2005']:+.2f} ({100 * m.bse['du3:post2005']:.2f}); N {len(z)}")
    # ---------- C. fiscal space
    L += ["", "## C. Fiscal space: r - g (long-term interest rate minus nominal GDP growth, pp)", ""]
    it = r.items()
    s = r.series()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    de = d[d.country == "DEU"].set_index("year")
    s["rg_l"] = de.rg.shift(1).reindex(s.index)
    s["rg_avg"] = de.rg.rolling(3).mean().shift(1).reindex(s.index)
    L.append("German r - g (3-year mean, t-1): " + ", ".join(f"{yy} {s.rg_avg.get(yy):+.1f}" for yy in (1975, 1985, 1995, 2003, 2010, 2016, 2021, 2025) if pd.notna(s.rg_avg.get(yy))))
    for cols in (["du3", "rg_avg"], ["du3", "rg_l"]):
        bb, se, n, k = r.fit(yc, s, cols)
        L.append("- German annual model: " + "; ".join(f"{cc} {bb[i + 1]:+.2f} ({se[i + 1]:.2f})" for i, cc in enumerate(cols)) + f" (N {n})")
    z = pd.concat([yc.rename("y"), s[["du3", "rg_avg"]]], axis=1).dropna()
    zp, zq = z.loc[:2004], z.loc[2005:]
    for cols in (["du3"], ["du3", "rg_avg"]):
        bb, _, _ = firth(zp.y.values.astype(float), np.column_stack([np.ones(len(zp))] + [zp[cc] for cc in cols]))
        p = 1 / (1 + np.exp(-(np.column_stack([np.ones(len(zq))] + [zq[cc] for cc in cols]) @ bb)))
        L.append(f"- Out of sample 2005-26, {' + '.join(cols)}: expected {p.sum():.2f}, observed {int(zq.y.sum())} (years {len(zq)})")
    g = d.groupby("country")
    d["rg_avg"] = g.rg.transform(lambda v: v.rolling(3).mean().shift(1))
    for name, y, a, b in (("IMF core liberalisation", "imf_core_lib", 1973, 2013), ("OECD index falls > 0.05", "epl_fall", 1986, 2020)):
        z0 = d[(d.year >= a) & (d.year <= b)]
        m, z = xa.lpm(z0, y, "du3 + rg_avg", fe="C(country) + C(year)")
        L.append(f"- Panel, {name}: du3 {100 * m.params['du3']:+.2f} ({100 * m.bse['du3']:.2f}); r - g {100 * m.params['rg_avg']:+.2f} ({100 * m.bse['rg_avg']:.2f}) per pp; N {len(z)}")
    # ---------- D. outlook
    L += ["", "## D. Outlook and counterfactual (expected core-cut years)", ""]
    dep = {}
    import okun_gap as og
    dep, _ = og.ba_rates()
    zz = pd.concat([yc.rename("y"), s.du3], axis=1).dropna()
    zz["post"] = (zz.index >= 2005).astype(float)
    b_pre, _, _ = firth(zz.loc[:2004].y.values.astype(float), np.column_stack([np.ones(len(zz.loc[:2004])), zz.loc[:2004].du3]))
    b_all, _, _ = firth(zz.y.values.astype(float), np.column_stack([np.ones(len(zz)), zz.du3, zz.post]))
    u25 = dep[2025]
    scen = {"flat at 2025 level": [u25, u25, u25], "+1 point by 2028": [u25 + 0.3, u25 + 0.7, u25 + 1.0],
            "+3 points by 2028 (1990s-size rise)": [u25 + 1.0, u25 + 2.0, u25 + 3.0]}
    for lab, path in scen.items():
        u = {**dep, 2026: path[0], 2027: path[1], 2028: path[2]}
        du = [u[t] - u[t - 3] for t in (2026, 2027, 2028)]
        p_pre = 1 / (1 + np.exp(-(b_pre[0] + b_pre[1] * np.array(du))))
        p_all = 1 / (1 + np.exp(-(b_all[0] + b_all[1] * np.array(du) + b_all[2])))
        L.append(f"- 2026-28, {lab} (du3 {', '.join(f'{x:+.1f}' for x in du)}): pre-2005 rule {p_pre.sum():.2f} cut years, P(at least one) {1 - np.prod(1 - p_pre):.2f}; "
                 f"post-2005 regime {p_all.sum():.2f}, P(at least one) {1 - np.prod(1 - p_all):.2f}")
    du_cf = [dep[2022] - dep[2019], 1.0 + 0.5, 3.0]  # illustrative: rise of 1, 2, 3 points over 2023-25
    cf = {2023: 1.0, 2024: 2.0, 2025: 3.0}
    p_cf = 1 / (1 + np.exp(-(b_pre[0] + b_pre[1] * np.array(list(cf.values())))))
    p_act = 1 / (1 + np.exp(-(b_pre[0] + b_pre[1] * np.array([s.du3.get(t) for t in cf]))))
    L.append(f"- Counterfactual 2023-25, three-year rise of 1, 2 and 3 points instead of actual ({', '.join(f'{s.du3.get(t):+.1f}' for t in cf)}): "
             f"pre-2005 rule expects {p_cf.sum():.2f} cut years instead of {p_act.sum():.2f}")
    open("results/panel_round3.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
