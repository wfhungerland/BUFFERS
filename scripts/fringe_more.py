"""Further checks of the radical-right effect on liberalisation of employment protection.

1. Fragmentation: does the radical-right effect survive the effective number of parties (CPDS effpar_ele),
   government type, left cabinet share and the unemployment level?
2. Leave one country out.
3. Before and after 2000.
4. Bundestag: speeches that mention dismissal protection (Kuendigungsschutz) and the AfD or populism, by year.
Run: python3 scripts/fringe_more.py -> results/fringe_more.md
"""
import glob
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
import xc_analysis as xa  # noqa: E402


def cpds():
    c = pd.read_csv("data/raw/xc/CPDS_1960-2020_Update_2022.dta", sep="\t", encoding="latin-1")
    fam = lambda pre: c[[k for k in c.columns if any(k == f"{pre}{i}" for i in range(1, 11))]].fillna(0).sum(axis=1)
    return pd.DataFrame({"country": c.iso, "year": c.year, "radright": fam("right"), "radleft": fam("leftsoc") + fam("comm") + fam("postcom"),
                         "effpar": c.effpar_ele, "govtype": c.gov_type})


def main():
    d, _ = xa.build()
    d = d.merge(cpds(), on=["country", "year"], how="left").sort_values(["country", "year"])
    g = d.groupby("country")
    for c in ("radright", "radleft", "effpar"):
        d[f"{c}_l"] = g[c].shift(1)
    d["u_l"] = g.u.shift(1)
    L = ["# Radical right: further checks", "", "pp per point of vote share (t-1); country + year FE; clustered s.e.", ""]
    outs = (("IMF core liberalisation", "imf_core_lib", 1973, 2013), ("OECD EPL index falls", "epl_fall", 1986, 2020))
    L += ["## 1. Controls", "", "| Outcome | Model | Radical right | Other | N |", "|---|---|---|---|---|"]
    for name, y, a, b in outs:
        z0 = d[(d.year >= a) & (d.year <= b)]
        for lab, f, other in (("du3 + radical right", "du3 + radright_l", None),
                              ("+ effective number of parties", "du3 + radright_l + effpar_l", "effpar_l"),
                              ("+ government type + left share + unemployment level", "du3 + radright_l + effpar_l + C(govtype) + left + u_l", "effpar_l")):
            m, z = xa.lpm(z0, y, f, fe="C(country) + C(year)")
            o = f"{other} {100 * m.params[other]:+.2f} ({100 * m.bse[other]:.2f})" if other else ""
            L.append(f"| {name} | {lab} | {100 * m.params['radright_l']:+.2f} ({100 * m.bse['radright_l']:.2f}) | {o} | {len(z)} |")
    L += ["", "## 2. Leave one country out (radical-right coefficient)", ""]
    for name, y, a, b in outs:
        z0 = d[(d.year >= a) & (d.year <= b)]
        est = {}
        for c in sorted(z0.country.unique()):
            m, _ = xa.lpm(z0[z0.country != c], y, "du3 + radright_l", fe="C(country) + C(year)")
            est[c] = 100 * m.params["radright_l"]
        lo, hi = min(est, key=est.get), max(est, key=est.get)
        L.append(f"- {name}: range {est[lo]:+.2f} (without {lo}) to {est[hi]:+.2f} (without {hi}); all negative: {all(v < 0 for v in est.values())}")
    L += ["", "## 3. Before and after 2000", ""]
    for name, y, a, b in outs:
        for lab, (aa, bb) in (("to 1999", (a, 1999)), ("from 2000", (2000, b))):
            z0 = d[(d.year >= aa) & (d.year <= bb)]
            m, z = xa.lpm(z0, y, "du3 + radright_l", fe="C(country) + C(year)")
            L.append(f"- {name}, {lab}: {100 * m.params['radright_l']:+.2f} ({100 * m.bse['radright_l']:.2f}), N {len(z)}, mean radical right {z.radright_l.mean():.1f} %")
    # 4 Bundestag
    files = glob.glob("data/raw/cppbt/txt/files/txt_protokoll-gesamt/*.txt")
    L += ["", f"## 4. Bundestag plenary records ({len(files)} files): paragraphs on dismissal protection", ""]
    if files:
        rows = []
        pk = re.compile(r"Kündigungsschutz", re.I)
        pa = re.compile(r"\bAfD\b|Populis|Rechtspopul|Rechtsextrem", re.I)
        for f in files:
            m = re.search(r"(19|20)\d\d", open(f, encoding="utf-8", errors="ignore").read(3000))
            yr = int(m.group()) if m else None
            if not yr or yr < 1990:
                continue
            txt = open(f, encoding="utf-8", errors="ignore").read()
            for par in re.split(r"\n\s*\n", txt):
                if pk.search(par):
                    rows.append((yr, bool(pa.search(par))))
        k = pd.DataFrame(rows, columns=["year", "afd"])
        t = k.groupby("year").agg(n=("afd", "size"), afd=("afd", "sum"))
        for a, b in ((1990, 2004), (2005, 2012), (2013, 2017), (2018, 2021), (2022, 2026)):
            q = t.loc[a:b]
            L.append(f"- {a}-{b}: paragraphs on dismissal protection {int(q.n.sum())}, of them mentioning the AfD or populism {int(q.afd.sum())} ({100 * q.afd.sum() / max(q.n.sum(), 1):.1f} %)")
    open("results/fringe_more.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
