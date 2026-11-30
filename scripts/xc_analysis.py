"""Cross-country test: do cuts to core labour-market protection follow rising unemployment, and did the link weaken after 2005?

Outcomes (country-year):
- IMF reform database (Duval, Furceri and Miethe; copy from the replication files on Dataverse): +1 = liberalising
  reform, -1 = reversal. Core liberalisation = +1 in EPL for regular contracts or in unemployment benefits (overall or
  replacement rate), 1970-2013.
- OECD EPL index for regular contracts (version 1, 1985-2019+): a fall of more than 0.05 points.
- CWEP unemployment replacement rate (single, 100 % APW, share): a fall of more than 0.02 (2 points), 1971-2020.
Regressors: change in the unemployment rate over three years (Δu3, AMECO), change in gross debt over three years,
Maastricht years (1992-98, EMU entrants), cabinet share of left parties (CPDS). Linear probability models with country
and decade fixed effects and country-clustered standard errors; interaction with a post-2005 indicator; Germany alone.
Run: python3 scripts/xc_analysis.py  -> results/xc_analysis.md
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

CORE21 = "AUS AUT BEL CAN CHE DEU DNK ESP FIN FRA GBR GRC IRL ITA JPN NLD NOR NZL PRT SWE USA".split()


def wide(path, prefix=None):
    d = pd.read_csv(path, low_memory=False)
    d["value"] = pd.to_numeric(d.value, errors="coerce")
    if prefix:
        d = d[d.variable.str.startswith(prefix)]
    return d.pivot_table(index=["country", "year"], columns="variable", values="value", aggfunc="first")


def build():
    r = wide("coding/xc_reforms.csv")
    p = wide("coding/xc_panel.csv")
    d = p.join(r, how="outer").reset_index()
    d = d[d.country.isin(CORE21)].sort_values(["country", "year"])
    pc = [c for c in p.columns]
    ucol = "unemp_rate"
    debt = "gg_gross_debt"
    left = next((c for c in pc if "gov_left" in c.lower()), None)
    maas = next((c for c in pc if "maastricht" in c.lower()), None)
    g = d.groupby("country")
    d["u"] = d[ucol]
    d["du3"] = d.u - g.u.shift(3)
    d["du1"] = d.u - g.u.shift(1)
    d["ddebt3"] = d[debt] - g[debt].shift(3) if debt else np.nan
    d["left"] = d[left] / 100 if left else np.nan
    d["maastricht"] = d[maas].fillna(0) if maas else 0
    imf_core = d[["imf_reform_epl_regular", "imf_reform_ub_overall", "imf_reform_ub_replacement_rate"]]
    d["imf_core_lib"] = np.where(imf_core.notna().any(axis=1), (imf_core == 1).any(axis=1).astype(float), np.nan)
    d["imf_core_rev"] = np.where(imf_core.notna().any(axis=1), (imf_core == -1).any(axis=1).astype(float), np.nan)
    d["imf_temp_lib"] = np.where(d.imf_reform_epl_temporary.notna(), (d.imf_reform_epl_temporary == 1).astype(float), np.nan)
    e = d.get("oecd_epl_r_v1")
    d["epl_fall"] = np.where(e.notna() & g["oecd_epl_r_v1"].shift(1).notna(), ((e - g["oecd_epl_r_v1"].shift(1)) < -0.05).astype(float), np.nan)
    rr = d.get("cwed_ue_rr_single_100")
    d["rr_fall"] = np.where(rr.notna() & g["cwed_ue_rr_single_100"].shift(1).notna(), ((rr - g["cwed_ue_rr_single_100"].shift(1)) < -0.02).astype(float), np.nan)
    d["post2005"] = (d.year >= 2005).astype(int)
    d["decade"] = (d.year // 10) * 10
    d["deu"] = (d.country == "DEU").astype(int)
    return d, {"u": ucol, "debt": debt, "left": left, "maastricht": maas}


def lpm(d, y, x, fe="C(country) + C(decade)"):
    z = d.dropna(subset=[y] + [c.strip() for c in x.replace("*", "+").replace(":", "+").split("+") if c.strip() and "C(" not in c]).copy()
    m = smf.ols(f"{y} ~ {x} + {fe}", data=z).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(z.country)[0]})
    return m, z


def main():
    d, cols = build()
    L = ["# Cross-country test (21 OECD countries)", "", f"Columns used: {cols}.", ""]
    outs = {"IMF core liberalisation (EPL regular or UB)": ("imf_core_lib", (1973, 2013)),
            "IMF core reversal (tightening)": ("imf_core_rev", (1973, 2013)),
            "IMF temporary-contract liberalisation (margin)": ("imf_temp_lib", (1973, 2013)),
            "OECD EPL regular, fall > 0.05": ("epl_fall", (1986, 2025)),
            "CWEP replacement rate, fall > 2 pp": ("rr_fall", (1973, 2020))}
    L += ["## Linear probability models, country and decade fixed effects, clustered s.e. (coefficients × 100 = percentage points per pp of Δu3)", "",
          "| Outcome | Mean | Δu3 | Δu3 + debt + Maastricht + left | Δu3 × post-2005 | N |", "|---|---|---|---|---|---|"]
    for name, (y, (a, b)) in outs.items():
        z0 = d[(d.year >= a) & (d.year <= b)]
        m1, z1 = lpm(z0, y, "du3")
        try:
            m2, _ = lpm(z0, y, "du3 + ddebt3 + maastricht + left")
            c2 = f"{100 * m2.params['du3']:+.1f} ({100 * m2.bse['du3']:.1f})"
        except Exception as ex:  # noqa: BLE001
            c2 = "n/a"
        m3, _ = lpm(z0, y, "du3 + du3:post2005")
        c3 = f"{100 * m3.params['du3']:+.1f} ({100 * m3.bse['du3']:.1f}); × post {100 * m3.params['du3:post2005']:+.1f} ({100 * m3.bse['du3:post2005']:.1f})"
        L.append(f"| {name} | {z1[y].mean():.3f} | {100 * m1.params['du3']:+.1f} ({100 * m1.bse['du3']:.1f}) | {c2} | {c3} | {len(z1)} |")
    # Germany vs others, and post-2005 level shift
    L += ["", "## Germany against the others (IMF core liberalisation, 1973-2013)", ""]
    z0 = d[(d.year >= 1973) & (d.year <= 2013)]
    m, z = lpm(z0, "imf_core_lib", "du3 + du3:deu")
    L.append(f"- Δu3 {100 * m.params['du3']:+.1f} ({100 * m.bse['du3']:.1f}); additional for Germany {100 * m.params['du3:deu']:+.1f} ({100 * m.bse['du3:deu']:.1f}).")
    for c in ["DEU", "FRA", "ITA", "GBR", "SWE", "NLD", "ESP", "DNK"]:
        x = z[z.country == c]
        yrs = sorted(x[x.imf_core_lib == 1].year.astype(int))
        L.append(f"- {c}: core-liberalisation years {yrs}; mean Δu3 in those years {x[x.imf_core_lib == 1].du3.mean():+.2f}, other years {x[x.imf_core_lib == 0].du3.mean():+.2f}.")
    # frequency of core liberalisation by period
    L += ["", "## Share of country-years with a core liberalisation, by period (IMF)", ""]
    z = z0.dropna(subset=["imf_core_lib"])
    z["period"] = pd.cut(z.year, [1972, 1984, 1994, 2004, 2013], labels=["1973-84", "1985-94", "1995-2004", "2005-13"])
    t = z.groupby("period", observed=True).agg(share=("imf_core_lib", "mean"), du3=("du3", "mean"), n=("imf_core_lib", "size"))
    t_de = z[z.country == "DEU"].groupby("period", observed=True).agg(share=("imf_core_lib", "mean"))
    for i, r in t.iterrows():
        L.append(f"- {i}: all countries {100 * r.share:.1f} % (mean Δu3 {r.du3:+.2f}, N {int(r.n)}); Germany {100 * t_de.share.get(i, np.nan):.0f} %")
    # OECD EPL falls after 2005 by country
    L += ["", "## OECD EPL regular-contract index: countries with falls since 2005", ""]
    e = d[(d.year >= 2005) & (d.epl_fall == 1)]
    L.append(", ".join(f"{c} {sorted(g.year.astype(int))}" for c, g in e.groupby("country")) or "none")
    open("results/xc_analysis.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
