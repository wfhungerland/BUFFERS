"""Checks after the panel review of 8 December 2026.

1. Leave-one-cluster-out: annual model without 1981-83, 1992-97 or 2002-03.
2. Reverse causality from Hartz: share of the shortfall explained by low unemployment, evaluated from 2009 or 2013 only.
3. Placebo: monthly model for pension cuts.
4. Fund financing: core cuts after deficits covered by federal money against deficits covered by the fund's reserves.
5. Wild cluster bootstrap for the cross-country defeat test (scripts/xc_defeat.py).
6. Event study around national unemployment peaks, 21 OECD countries.
Run from repository root: python3 scripts/review_round7.py -> results/review_round7.md
"""
import re
import sys
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import yaml

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
import timing_monthly as tm  # noqa: E402
import xc_defeat as xd  # noqa: E402
from reform_controls import firth  # noqa: E402
from revisions import ba_series  # noqa: E402

warnings.filterwarnings("ignore")
L = ["# Checks after the panel review (8 December 2026)", ""]


def oos_from(y, s, cols, start, pre_end=2004):
    z = pd.concat([y.rename("y"), s[cols]], axis=1)
    zp = z.loc[:pre_end].dropna()
    X = np.column_stack([np.ones(len(zp))] + [zp[c].values for c in cols])
    b, _, _ = firth(zp.y.values.astype(float), X)
    zq = z.loc[start:].dropna()
    f = lambda Z: 1 / (1 + np.exp(-(np.column_stack([np.ones(len(Z))] + [Z[c].values for c in cols]) @ b)))  # noqa: E731
    e_act, e_hi, k = f(zq).sum(), f(zp).mean() * len(zq), int(zq.y.sum())
    return e_act, e_hi, k, (e_hi - e_act) / (e_hi - k) if e_hi > k else np.nan


def part1_2():
    it = r.items()
    s = r.series()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    L.extend(["## 1. Leave one cluster out (annual Firth logit, du3)", "", "| Sample | du3 | s.e. | z | Cut years |", "|---|---|---|---|---|"])
    for lab, drop in (("All years", []), ("Without 1981-83", range(1981, 1984)), ("Without 1992-97", range(1992, 1998)),
                      ("Without 2002-03", range(2002, 2004)), ("Without all three clusters", list(range(1981, 1984)) + list(range(1992, 1998)) + list(range(2002, 2004)))):
        ss = s.drop(index=[d for d in drop if d in s.index])
        b, se, n, k = r.fit(yc.drop(index=[d for d in drop if d in yc.index]), ss, ["du3"])
        L.append(f"| {lab} | {b[1]:+.2f} | {se[1]:.2f} | {b[1] / se[1]:.2f} | {k} |")
    L.extend(["", "## 2. Share explained by low unemployment, evaluated from a later start (annual, du3; model fitted on 1968-2004)", "",
              "| Evaluation years | E actual | E pre-2005 conditions | Observed | Share |", "|---|---|---|---|---|"])
    for start in (2005, 2009, 2013):
        e, eh, k, sh = oos_from(yc, s, ["du3"], start)
        L.append(f"| {start}-2026 | {e:.1f} | {eh:.1f} | {k} | {sh:.2f} |")


def part3():
    west, de = tm.monthly()
    raw = yaml.safe_load(open("coding/reform_coding_v3.yaml"))["items"]
    it = r.items().set_index("id")
    months = pd.period_range("1968-01", de.index.max(), freq="M")
    L.extend(["", "## 3. Monthly model by target (Firth logit on u(m-1) - u(m-13))", "", "| Target | Coefficient | s.e. | Events |", "|---|---|---|---|"])
    d12 = pd.Series([tm.change(west, de, m, 12) for m in months], index=months)
    for lab, tgt in (("Core cuts", "core"), ("Pension cuts (placebo)", "pension"), ("Margin cuts", "margin")):
        ev = set()
        for x in raw:
            if x["id"] in it.index and it.loc[x["id"], "target"] == tgt and it.loc[x["id"], "direction"] in ("cut", "deregulation"):
                dt = str(x.get("bundestag_passed", ""))
                if len(dt) >= 7 and dt[:4].isdigit():
                    ev.add(pd.Period(dt[:7], "M"))
        z = pd.DataFrame({"y": [int(m in ev) for m in months], "x": d12.values}, index=months).dropna()
        b, se, _ = firth(z.y.values.astype(float), np.column_stack([np.ones(len(z)), z.x.values]))
        L.append(f"| {lab} | {b[1]:+.2f} | {se[1]:.2f} | {int(z.y.sum())} |")


def part4():
    b = pd.read_csv("coding/ba_budget.csv")
    b["bal"] = pd.to_numeric(b.balance_eur_bn.astype(str).str.extract(r"(-?\d+\.?\d*)")[0], errors="coerce")
    fed = b.federal_subsidy_or_loan_eur_bn.astype(str)
    b["fed"] = [float(m.group(1)) if (m := re.match(r"\s*(\d+\.?\d*)", v)) else
                (1.0 if ("grant" in v or "loan" in v) else (0.0 if v.strip().startswith("0") or "none" in v else np.nan)) for v in fed]
    b = b.drop_duplicates("year").set_index("year")
    it = r.items()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    rows = []
    for t in range(1968, 2027):
        prev = [k for k in (t - 1, t - 2) if k in b.index]
        if not prev:
            continue
        deficit = any(b.bal.get(k, 0) < 0 for k in prev)
        federal = any((b.fed.get(k) or 0) > 0 for k in prev)
        rows.append((t, deficit, federal, int(yc.get(t, 0))))
    z = pd.DataFrame(rows, columns=["year", "deficit", "federal", "cut"]).set_index("year")
    L.extend(["", "## 4. Fund deficits by financing (deficit or federal money in t-1 or t-2) and core cuts in t", "",
              "| Group | Years | Core-cut years | Share |", "|---|---|---|---|"])
    for lab, q in (("Deficit covered at least partly by federal money", z[z.deficit & z.federal]),
                   ("Deficit without federal money (reserves)", z[z.deficit & ~z.federal]),
                   ("No deficit", z[~z.deficit])):
        L.append(f"| {lab} | {len(q)} | {int(q.cut.sum())} | {q.cut.mean():.2f} |")
    for lab, q in (("before 2005", z.loc[:2004]), ("since 2005", z.loc[2005:])):
        q1 = q[q.deficit & q.federal]
        L.append(f"| Federal money, {lab} | {len(q1)} | {int(q1.cut.sum())} | {q1.cut.mean() if len(q1) else np.nan:.2f} |")
    fy = z[z.deficit & z.federal].loc[2005:].index.tolist()
    ry = z[z.deficit & ~z.federal].index.tolist()
    L.append(f"\nYears since 2005 after a deficit with federal money: {fy}")
    L.append(f"Years after a deficit without federal money: {ry}")


def wild_boot(d, y, a, bnd, reps=1999, seed=7):
    z = d[(d.year >= a) & (d.year <= bnd)].dropna(subset=[y, "du3"]).copy()
    f_full = f"{y} ~ postfall + du3 + C(country) + C(year)"
    f_r = f"{y} ~ du3 + C(country) + C(year)"
    g = pd.factorize(z.country)[0]
    m = smf.ols(f_full, data=z).fit(cov_type="cluster", cov_kwds={"groups": g})
    t0 = m.params["postfall"] / m.bse["postfall"]
    mr = smf.ols(f_r, data=z).fit()
    fit_r, res_r = mr.fittedvalues.values, mr.resid.values
    rng = np.random.default_rng(seed)
    G = g.max() + 1
    ts = []
    for _ in range(reps):
        w = rng.choice([-1.0, 1.0], size=G)[g]
        z["_y"] = fit_r + res_r * w
        mb = smf.ols(f_full.replace(y, "_y", 1), data=z).fit(cov_type="cluster", cov_kwds={"groups": g})
        ts.append(mb.params["postfall"] / mb.bse["postfall"])
    return 100 * m.params["postfall"], float(np.mean(np.abs(ts) >= abs(t0)))


def part5():
    d, _ = xd.panel()
    L.extend(["", "## 5. Wild cluster bootstrap (Rademacher, restricted, 1,999 draws) for post-2005 x fall in unemployment", "",
              "| Outcome | Sample | Coefficient (pp) | Bootstrap p |", "|---|---|---|---|"])
    for y, (lab, a, bnd) in xd.OUTCOMES.items():
        for slab, dd in (("all 21", d), ("without Greece", d[d.country != "GRC"])):
            c, p = wild_boot(dd, y, a, bnd)
            L.append(f"| {lab} | {slab} | {c:+.2f} | {p:.3f} |")


def peaks(d):
    out = []
    for c, g in d.groupby("country"):
        u = g.set_index("year").u.dropna()
        for t in u.index:
            w = u.loc[t - 3:t + 3]
            back = u.loc[t - 5:t]
            fwd = u.loc[t:t + 4]
            if len(w) < 5 or u[t] < w.max() or len(back) < 4 or len(fwd) < 3:
                continue
            if u[t] - back.min() >= 2 and u[t] - fwd.min() >= 1.5:
                out.append((c, t, u[t] - u.loc[t:t + 6].min()))
    p = pd.DataFrame(out, columns=["country", "peak", "fall6"])
    return p.drop_duplicates("country", keep="first") if False else p


def part6():
    d, _ = xd.panel()
    pk = peaks(d)
    L.extend(["", "## 6. Event study around national unemployment peaks (21 OECD countries)", "",
              "Peak: highest rate within three years either side, at least 2 points above the minimum of the previous five years and "
              "followed by a fall of at least 1.5 points within four years. Deep defeat: a fall of at least 3 points within six years.",
              f"Peaks ({len(pk)}): " + ", ".join(f"{c} {t}" for c, t in zip(pk.country, pk.peak)), "",
              "Linear probability models, country and year fixed effects, s.e. clustered by country; coefficients in percentage points "
              "relative to years outside the windows.", "",
              "| Outcome | Years | Run-up (t-3 to t) | After the peak (t+1 to t+5) | Difference | After a deep defeat minus after other peaks | N |",
              "|---|---|---|---|---|---|---|"])
    for y, (lab, a, bnd) in xd.OUTCOMES.items():
        z = d[(d.year >= a) & (d.year <= bnd)].dropna(subset=[y]).copy()
        z["pre"] = 0
        z["post"] = 0
        z["post_deep"] = 0
        for c, t, f6 in pk.itertuples(index=False):
            m = z.country == c
            z.loc[m & z.year.between(t - 3, t), "pre"] = 1
            z.loc[m & z.year.between(t + 1, t + 5), "post"] = 1
            if f6 >= 3:
                z.loc[m & z.year.between(t + 1, t + 5), "post_deep"] = 1
        g = pd.factorize(z.country)[0]
        mm = smf.ols(f"{y} ~ pre + post + post_deep + C(country) + C(year)", data=z).fit(cov_type="cluster", cov_kwds={"groups": g})
        diff = mm.t_test("post - pre = 0")
        L.append(f"| {lab} | {a}-{bnd} | {100 * mm.params['pre']:+.1f} ({100 * mm.bse['pre']:.1f}) | {100 * mm.params['post']:+.1f} ({100 * mm.bse['post']:.1f}) | "
                 f"{100 * np.asarray(diff.effect).item():+.1f} ({100 * np.asarray(diff.sd).item():.1f}) | {100 * mm.params['post_deep']:+.1f} ({100 * mm.bse['post_deep']:.1f}) | {len(z)} |")


if __name__ == "__main__":
    part1_2()
    part3()
    part4()
    part5()
    part6()
    open("results/review_round7.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
