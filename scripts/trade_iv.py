"""Trade channel, referee round 4, finding 2: net exposure and a shift-share instrument.

Measures (country-year):
- net imports from China in percent of GDP: (imports from China - exports to China) / GDP;
- gross imports from China in percent of GDP.
Regressor: three-year change. Instrument (in the spirit of Autor, Dorn and Hanson 2013 and Dauth et al. 2014):
predicted three-year change in imports from China in percent of GDP,
    Z_it = sum_k (M_ik,base / GDP_i,base) * (dM_china,k,-i over t-3..t / M_world,k,-i,base),
where k are HS 2-digit chapters, -i are the other 20 countries and base is the mean of 1988-92 (first years available).
Outcomes: IMF core liberalisation (1991-2013), fall of the OECD index by more than 0.05 (1991-2020).
Panel LPM with country and year fixed effects, rise in unemployment as control, s.e. clustered by country.
Effects are also reported per standard deviation of the regressor (within country and year).
Run: python3 scripts/trade_iv.py -> results/trade_iv.md (needs coding/china_trade_hs2.csv, coding/wdi_gdp_lf.csv)
"""
import sys

import numpy as np
import pandas as pd
from linearmodels.iv import IV2SLS

sys.path.insert(0, "scripts")
import xc_analysis as xa  # noqa: E402


def build_trade():
    t = pd.read_csv("coding/china_trade_hs2.csv", dtype={"chapter": str})
    w = pd.read_csv("coding/wdi_gdp_lf.csv")
    mc = t[(t.flow == "M") & (t.partner == 156)].pivot_table(index=["country", "year"], columns="chapter", values="value_usd", aggfunc="sum").fillna(0)
    mw = t[(t.flow == "M") & (t.partner == 0)].pivot_table(index=["country", "year"], columns="chapter", values="value_usd", aggfunc="sum").fillna(0)
    xc = t[(t.flow == "X") & (t.partner == 156)].groupby(["country", "year"]).value_usd.sum()
    cols = sorted(set(mc.columns) | set(mw.columns))
    mc, mw = mc.reindex(columns=cols, fill_value=0), mw.reindex(columns=cols, fill_value=0)
    idx = mw.index.union(mc.index)
    mc, mw = mc.reindex(idx, fill_value=0), mw.reindex(idx, fill_value=0)
    a = pd.DataFrame(index=idx)
    a["m_china"] = mc.sum(axis=1)
    a["x_china"] = xc.reindex(idx).fillna(0)
    a = a.reset_index().merge(w, on=["country", "year"], how="left")
    a["gross"] = 100 * a.m_china / a.gdp_usd
    a["net"] = 100 * (a.m_china - a.x_china) / a.gdp_usd
    # shift-share instrument
    base = lambda df: df[(df.index.get_level_values("year") >= 1988) & (df.index.get_level_values("year") <= 1992)].groupby(level="country").mean()
    mw_b = base(mw)
    gdp_b = a[(a.year >= 1988) & (a.year <= 1992)].groupby("country").gdp_usd.mean()
    tot_mc = mc.groupby(level="year").sum()
    tot_mw_b = mw_b.sum()
    countries = sorted(a.country.unique())
    Z = []
    for c in countries:
        if c not in mw_b.index or pd.isna(gdp_b.get(c)):
            continue
        oth_mc = tot_mc - mc.xs(c, level="country").reindex(tot_mc.index, fill_value=0)
        oth_mw_b = tot_mw_b - mw_b.loc[c]
        weight = mw_b.loc[c] / gdp_b[c]
        for y in tot_mc.index:
            if y - 3 not in tot_mc.index:
                continue
            g = (oth_mc.loc[y] - oth_mc.loc[y - 3]) / oth_mw_b.replace(0, np.nan)
            Z.append({"country": c, "year": y, "z": 100 * float((weight * g.fillna(0)).sum())})
    a = a.merge(pd.DataFrame(Z), on=["country", "year"], how="left").sort_values(["country", "year"])
    g = a.groupby("country")
    for v in ("gross", "net"):
        a[f"d{v}"] = a[v] - g[v].shift(3)
    return a


def sd_within(z, v):
    r = z[v] - z.groupby("country")[v].transform("mean")
    r = r - z.groupby("year")[v].transform("mean") + z[v].mean()
    return r.std()


def main():
    d, _ = xa.build()
    a = build_trade()
    d = d.merge(a[["country", "year", "gross", "net", "dgross", "dnet", "z"]], on=["country", "year"], how="left")
    ci = pd.read_csv("coding/china_imports.csv")
    ci["cs"] = 100 * ci.imports_china_usd / ci.imports_world_usd
    d = d.merge(ci[["country", "year", "cs"]], on=["country", "year"], how="left").sort_values(["country", "year"])
    d["dcs3"] = d.cs - d.groupby("country").cs.shift(3)
    L = ["# Trade channel: net exposure and shift-share instrument", ""]
    de = a[a.country == "DEU"].set_index("year")
    L.append("Germany, imports from China in % of GDP (gross / net of exports to China): " + "; ".join(
        f"{y} {de.gross.get(y):.2f} / {de.net.get(y):+.2f}" for y in (1995, 2000, 2005, 2008, 2010, 2013, 2015, 2020, 2024) if y in de.index))
    L.append("Mean of gross / net in the panel 2005: " + f"{a[a.year == 2005].gross.mean():.2f} / {a[a.year == 2005].net.mean():+.2f}")
    L.append("")
    for name, y, lo, hi in (("IMF core liberalisation", "imf_core_lib", 1991, 2013), ("OECD index falls > 0.05", "epl_fall", 1991, 2020)):
        z0 = d[(d.year >= lo) & (d.year <= hi)].dropna(subset=[y, "du3"]).copy()
        L += [f"## {name}, {lo}-{hi}; mean {100 * z0[y].mean():.1f} %", ""]
        for v, lab in (("dcs3", "3-year change in China import share (pp)"), ("dgross", "3-year change in gross imports from China, % GDP"),
                       ("dnet", "3-year change in net imports from China, % GDP")):
            z = z0.dropna(subset=[v]).copy()
            z = z.set_index(["country", "year"], drop=False)
            fe = pd.get_dummies(z.country, prefix="c", drop_first=True).astype(float).join(pd.get_dummies(z.year, prefix="y", drop_first=True).astype(float))
            X = pd.concat([pd.Series(1.0, index=z.index, name="const"), z[["du3"]], fe], axis=1)
            m = IV2SLS(z[y], pd.concat([X, z[[v]]], axis=1), None, None).fit(cov_type="clustered", clusters=pd.factorize(z.country)[0])
            sd = sd_within(z.reset_index(drop=True), v)
            L.append(f"- OLS, {lab}: {100 * m.params[v]:+.2f} ({100 * m.std_errors[v]:.2f}) pp per unit; per within-SD ({sd:.2f}): {100 * m.params[v] * sd:+.2f} pp; N {len(z)}")
            if v in ("dgross", "dnet"):
                zz = z.dropna(subset=["z"])
                fe2 = fe.loc[zz.index]
                fe2 = fe2.loc[:, fe2.sum() > 0]
                X2 = pd.concat([pd.Series(1.0, index=zz.index, name="const"), zz[["du3"]], fe2], axis=1)
                fs = IV2SLS(zz[v], pd.concat([X2, zz[["z"]]], axis=1), None, None).fit(cov_type="clustered", clusters=pd.factorize(zz.country)[0])
                iv = IV2SLS(zz[y], X2, zz[[v]], zz[["z"]]).fit(cov_type="clustered", clusters=pd.factorize(zz.country)[0])
                rf = IV2SLS(zz[y], pd.concat([X2, zz[["z"]]], axis=1), None, None).fit(cov_type="clustered", clusters=pd.factorize(zz.country)[0])
                L.append(f"  - first stage: instrument {fs.params['z']:+.2f} ({fs.std_errors['z']:.2f}), F {(fs.params['z'] / fs.std_errors['z']) ** 2:.1f}; "
                         f"2SLS {100 * iv.params[v]:+.2f} ({100 * iv.std_errors[v]:.2f}); reduced form {100 * rf.params['z']:+.2f} ({100 * rf.std_errors['z']:.2f}); N {len(zz)}")
        L.append("")
    open("results/trade_iv.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
