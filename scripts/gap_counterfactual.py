"""Apply OECD-panel estimates to Germany: how much do falling bargaining coverage and rising fringe-party votes
lower Germany's expected liberalisations after 2005?
Panel LPM, country and year fixed effects, clustered s.e.:  y = b1 du3 + b2 cov + b3 du3*cov + b4 fringe.
Counterfactual for Germany, 2005-end: predicted sum with actual cov and fringe minus predicted sum with cov and fringe
held at their 2004 values (du3 actual in both). Parametric 90 % interval from the clustered covariance.
Run: python3 scripts/gap_counterfactual.py -> results/gap_counterfactual.md
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
import xc_analysis as xa  # noqa: E402


def cpds():
    c = pd.read_csv("data/raw/xc/CPDS_1960-2020_Update_2022.dta", sep="\t", encoding="latin-1")
    fam = lambda pre: c[[k for k in c.columns if any(k == f"{pre}{i}" for i in range(1, 11))]].fillna(0).sum(axis=1)
    out = pd.DataFrame({"country": c.iso, "year": c.year, "adjcov": c.adjcov,
                        "fringe": fam("leftsoc") + fam("comm") + fam("postcom") + fam("right")})
    return out


def main():
    d, _ = xa.build()
    d = d.merge(cpds(), on=["country", "year"], how="left")
    g = d.groupby("country")
    d["cov_l"] = g.adjcov.shift(1)
    d["fr_l"] = g.fringe.shift(1)
    L = ["# Panel counterfactual for Germany", ""]
    rng = np.random.default_rng(3)
    for name, y, (a, b) in (("IMF core liberalisation", "imf_core_lib", (1973, 2013)), ("OECD index falls > 0.05", "epl_fall", (1986, 2020))):
        for fe, lab in (("C(country) + C(decade)", "country + decade FE"), ("C(country) + C(year)", "country + year FE")):
            z0 = d[(d.year >= a) & (d.year <= b)]
            m, z = xa.lpm(z0, y, "du3 + cov_l + du3:cov_l + fr_l", fe=fe)
            k = ["du3", "cov_l", "du3:cov_l", "fr_l"]
            bb = m.params[k].values
            V = m.cov_params().loc[k, k].values
            de = z[(z.country == "DEU") & (z.year >= 2005)]
            base = d[(d.country == "DEU") & (d.year == 2004)].iloc[0]
            cov0, fr0 = base.cov_l, base.fr_l
            X1 = np.column_stack([de.du3, de.cov_l, de.du3 * de.cov_l, de.fr_l])
            X0 = np.column_stack([de.du3, np.full(len(de), cov0), de.du3 * cov0, np.full(len(de), fr0)])
            diff = lambda bv: ((X0 - X1) @ bv).sum()
            draws = np.array([diff(rng.multivariate_normal(bb, V)) for _ in range(5000)])
            parts = {"coverage": ((X0[:, 1:3] - X1[:, 1:3]) @ bb[1:3]).sum(), "fringe": ((X0[:, 3] - X1[:, 3]) * bb[3]).sum()}
            fitted = m.fittedvalues.loc[de.index].sum()
            L += [f"## {name}, {lab}, {a}-{b}", "",
                  "Coefficients (pp): " + "; ".join(f"{kk} {100 * v:+.2f} ({100 * np.sqrt(V[i, i]):.2f})" for i, (kk, v) in enumerate(zip(k, bb))),
                  f"Germany 2004: coverage {cov0:.0f} %, fringe vote {fr0:.1f} %; German years in sample since 2005: {len(de)} ({int(de.year.min())}-{int(de.year.max())})",
                  f"Effect of 1 pp rise in unemployment at coverage 85 %: {100 * (bb[0] + bb[2] * 85):+.2f} pp; at 55 %: {100 * (bb[0] + bb[2] * 55):+.2f} pp",
                  f"Fitted German liberalisation-years since 2005 (actual): {fitted:.2f}; observed {int(de[y].sum())}",
                  f"Reduction in expected liberalisation-years caused by coverage and fringe changes since 2004: {diff(bb):.2f} "
                  f"(90 % interval {np.percentile(draws, 5):.2f} to {np.percentile(draws, 95):.2f}); of which coverage {parts['coverage']:.2f}, fringe {parts['fringe']:.2f}",
                  f"Expected with 2004 coverage and fringe: {fitted + diff(bb):.2f}", ""]
    # backlash: do liberalisations raise fringe votes over the next four years?
    import statsmodels.formula.api as smf
    d["dfr_f"] = g.fringe.shift(-4) - d.fringe
    d["lib_prev3"] = g.imf_core_lib.transform(lambda x: x.shift(1).rolling(3, min_periods=1).max())
    L += ["## Backlash and pre-emption", ""]
    for y in ("imf_core_lib", "epl_fall"):
        z = d.dropna(subset=["dfr_f", y, "du3"])
        z = z[(z.year >= 1975) & (z.year <= 2016)]
        m = smf.ols(f"dfr_f ~ {y} + du3 + C(country) + C(year)", data=z).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(z.country)[0]})
        L.append(f"- {y} -> change in fringe vote share over the next four years: {m.params[y]:+.2f} pp ({m.bse[y]:.2f}), N {len(z)}")
    for y, (a, b) in (("imf_core_lib", (1973, 2013)), ("epl_fall", (1986, 2020))):
        z0 = d[(d.year >= a) & (d.year <= b)]
        m, z = xa.lpm(z0, y, "du3 + fr_l + lib_prev3", fe="C(country) + C(year)")
        L.append(f"- {y} ~ du3 + fringe + liberalisation in previous 3 years (country + year FE): fringe {100 * m.params['fr_l']:+.2f} ({100 * m.bse['fr_l']:.2f}) pp")
    # calibration: translate the panel fringe effect into the German annual model
    sys.path.insert(0, "scripts")
    import reform_v3 as r
    from reform_controls import firth
    it = r.items(); s = r.series(); yc = r.outcome(it, "core", ["cut", "deregulation"])
    pol = pd.read_csv("coding/politics_annual.csv").set_index("year")
    fr = pol.far_right_vote_share.fillna(0) + pol.radical_left_vote_share.fillna(0)
    z = pd.concat([yc.rename("y"), s.du3], axis=1).dropna(); zp, zq = z.loc[:2004], z.loc[2005:]
    bl, _, _ = firth(zp.y.values.astype(float), np.column_stack([np.ones(len(zp)), zp.du3]))
    lin = bl[0] + bl[1] * zq.du3.values
    e0 = (1 / (1 + np.exp(-lin))).sum()
    dfr = fr.reindex(zq.index).values - fr.get(2004)
    L += ["", "## Calibration: panel fringe effect applied to the German annual model (back-of-envelope)", "",
          f"German radical-left plus radical-right vote share: 2004 {fr.get(2004):.1f} %, mean 2005-26 {np.nanmean(fr.reindex(zq.index)):.1f} %, 2025 {fr.get(2025):.1f} %",
          f"Expected core-cut years 2005-26, unemployment model: {e0:.2f}; observed {int(zq.y.sum())}"]
    for lab, slope, pm in (("IMF indicator (-0.24 pp, mean 6.1 %)", -0.24, 0.061), ("OECD index (-0.31 pp, mean 4.1 %)", -0.31, 0.041)):
        ls = slope / 100 / (pm * (1 - pm))
        e1 = (1 / (1 + np.exp(-(lin + ls * dfr)))).sum()
        L.append(f"- {lab}: logit slope {ls:+.3f} per point; expected {e1:.2f}; share of remaining gap closed {(e0 - e1) / (e0 - zq.y.sum()):.2f}")
    open("results/gap_counterfactual.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
