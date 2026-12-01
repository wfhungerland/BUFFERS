"""Formal test of a post-2005 shift in the propensity to cut the core.
Penalised-likelihood logits with and without a post-2005 indicator; likelihood-ratio statistic (chi2, 1 df)
computed from the penalised log-likelihoods. Annual (1968-2026) and monthly (1968-2026) models.
Run: python3 scripts/regime_test.py -> results/regime_test.md
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
import timing_monthly as tm  # noqa: E402
from reform_controls import firth  # noqa: E402


def lr(y, X0, X1):
    b0, se0, ll0 = firth(y, X0)
    b1, se1, ll1 = firth(y, X1)
    stat = 2 * (ll1 - ll0)
    return b1, se1, stat, stats.chi2.sf(stat, 1)


def main():
    L = ["# Post-2005 regime shift", ""]
    it = r.items()
    s = r.series()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    z = pd.concat([yc.rename("y"), s[["du3", "ddebt3", "duic3", "maastricht"]]], axis=1)
    z["post"] = (z.index >= 2005).astype(float)
    for cols in (["du3"], ["du3", "ddebt3", "duic3", "maastricht"]):
        zz = z.dropna(subset=cols)
        X0 = np.column_stack([np.ones(len(zz))] + [zz[c] for c in cols])
        X1 = np.column_stack([X0, zz.post])
        b, se, st, p = lr(zz.y.values.astype(float), X0, X1)
        L.append(f"- Annual, {' + '.join(cols)}: post-2005 {b[-1]:+.2f} ({se[-1]:.2f}), odds ratio {np.exp(b[-1]):.2f}; LR {st:.2f}, p = {p:.3f}; N {len(zz)}")
    west, de = tm.monthly()
    import yaml
    raw = yaml.safe_load(open("coding/reform_coding_v3.yaml"))["items"]
    iti = it.set_index("id")
    ev = sorted({pd.Period(str(x["bundestag_passed"])[:7], "M") for x in raw if x["id"] in iti.index and iti.loc[x["id"], "target"] == "core"
                 and iti.loc[x["id"], "direction"] in ("cut", "deregulation") and str(x.get("bundestag_passed", ""))[:4].isdigit()})
    months = pd.period_range("1968-01", de.index.max(), freq="M")
    d = pd.DataFrame({"y": [int(m in ev) for m in months]}, index=months)
    d["d12"] = [tm.change(west, de, m, 12) for m in months]
    d["post"] = [float(m.year >= 2005) for m in months]
    zz = d.dropna()
    X0 = np.column_stack([np.ones(len(zz)), zz.d12])
    X1 = np.column_stack([X0, zz.post])
    b, se, st, p = lr(zz.y.values.astype(float), X0, X1)
    L.append(f"- Monthly, 12-month change: post-2005 {b[-1]:+.2f} ({se[-1]:.2f}), odds ratio {np.exp(b[-1]):.2f}; LR {st:.2f}, p = {p:.3f}; N {len(zz)}")
    open("results/regime_test.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
