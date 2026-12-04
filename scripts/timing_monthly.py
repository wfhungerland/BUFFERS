"""Strictly predetermined timing of core cuts, monthly.

Unemployment: registered rate, dependent civilian labour force, BA monthly tables (West 1950-; Germany 1991-).
For a window that starts before 1991 the West German series is used throughout (it continues after 1991 in table 2.1.2);
otherwise the all-German series. Series are seasonally adjusted by classical additive decomposition (centred 2x12 moving average).
Event: month of the final Bundestag reading of a core cut (dismissal protection, unemployment benefits, sick pay,
short-time work; loosening of dismissal protection counts). Several core cuts in one month count once.
1. Month-level Firth logit, 1968-2026: core cut in month m on the change u(m-1) - u(m-1-k), k = 12, 24, 36.
2. Event study: mean change u(m+j) - u(m-37) for j = -36..+12 around the events.
3. Share of events preceded by a rise, against all months.
Run: python3 scripts/timing_monthly.py -> results/timing_monthly.md, figures/fig_event.pdf/png
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402
from reform_controls import firth  # noqa: E402

MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
BLUE, ORANGE, GREY, INK2 = "#257de0", "#f47230", "#b8bcc4", "#555a63"


def monthly():
    wb = openpyxl.load_workbook("sources/ba_arbeitslosigkeit_im_zeitverlauf_2026-10.xlsx", read_only=True, data_only=True)
    west, de = {}, {}

    def read(sheet, cols):
        out = {c: {} for c in cols}
        y = None
        for row in wb[sheet].iter_rows(values_only=True):
            v = list(row)
            if isinstance(v[0], int):
                y = v[0]
            if not (isinstance(v[1], str) and v[1].strip() in MONTHS) or y is None:
                continue
            mo, rest = v[1].strip(), v[2:]
            vals = [x for x in rest]
            for c, idx in cols.items():
                x = vals[idx] if idx < len(vals) else None
                if isinstance(x, (int, float)):
                    out[c][pd.Period(f"{y}-{MONTHS.index(mo) + 1:02d}", "M")] = float(x)
        return out
    # table 1.2: Bestand (6 cols) then dependent rate Insgesamt
    t1 = read("Tabelle 1.2", {"west": 6})
    # table 2.1.2: Bestand DE, W, O; rate all civilian DE, W, O; rate dependent DE, W, O
    t2 = read("Tabelle 2.1.2", {"de": 6, "west": 7})
    west = pd.Series({**t1["west"], **t2["west"]}).sort_index()
    de = pd.Series(t2["de"]).sort_index()
    return sa(west), sa(de)


def sa(s):
    """Classical additive seasonal adjustment: subtract the mean deviation of each calendar month from a centred 2x12 moving average."""
    ma = s.rolling(13, center=True).apply(lambda x: (x[0] / 2 + x[1:-1].sum() + x[-1] / 2) / 12, raw=True)
    dev = (s - ma)
    f = dev.groupby(dev.index.month).mean()
    f = f - f.mean()
    return s - pd.Series(s.index.month.map(f).values, index=s.index)


def change(west, de, m, k, lag=1):
    a, b = m - lag, m - lag - k
    s = west if b.year < 1991 else de
    return s.get(a, np.nan) - s.get(b, np.nan)


def main():
    west, de = monthly()
    raw = yaml.safe_load(open("coding/reform_coding_v3.yaml"))["items"]
    it = r.items().set_index("id")
    ev = set()
    for x in raw:
        if x["id"] in it.index and it.loc[x["id"], "target"] == "core" and it.loc[x["id"], "direction"] in ("cut", "deregulation"):
            dt = str(x.get("bundestag_passed", ""))
            if len(dt) >= 7 and dt[:4].isdigit():
                ev.add(pd.Period(dt[:7], "M"))
    ev = sorted(ev)
    last = de.index.max()
    months = pd.period_range("1968-01", last, freq="M")
    L = ["# Monthly timing of core cuts", "", f"Event months ({len(ev)}): " + ", ".join(str(e) for e in ev),
         f"Monthly series: West {west.index.min()}-{west.index.max()}, Germany {de.index.min()}-{de.index.max()}", ""]
    L += ["## 1. Month-level Firth logit (1968 to last month)", "", "| Window | Coefficient (s.e.) | z | Months | Events |", "|---|---|---|---|---|"]
    d = pd.DataFrame({"y": [int(m in ev) for m in months]}, index=months)
    for k in (12, 24, 36):
        d[f"d{k}"] = [change(west, de, m, k) for m in months]
        z = d[["y", f"d{k}"]].dropna()
        b, se, _ = firth(z.y.values.astype(float), np.column_stack([np.ones(len(z)), z[f"d{k}"].values]))
        L.append(f"| u(m-1) - u(m-{k + 1}) | {b[1]:+.2f} ({se[1]:.2f}) | {b[1] / se[1]:.2f} | {len(z)} | {int(z.y.sum())} |")
    # contemporaneous comparison: change including the event month and the following months
    d["c12"] = [change(west, de, m, 12, lag=-5) for m in months]  # u(m+5) - u(m-7): window centred on m
    z = d[["y", "c12"]].dropna()
    b, se, _ = firth(z.y.values.astype(float), np.column_stack([np.ones(len(z)), z.c12.values]))
    L.append(f"| centred: u(m+5) - u(m-7) | {b[1]:+.2f} ({se[1]:.2f}) | {b[1] / se[1]:.2f} | {len(z)} | {int(z.y.sum())} |")
    # 3. shares
    L += ["", "## 2. Share of event months preceded by a rise", ""]
    for k in (12, 24, 36):
        e = d.loc[[m for m in ev if m in d.index], f"d{k}"]
        a = d[f"d{k}"].dropna()
        L.append(f"- {k} months before: rise in {int((e > 0).sum())} of {e.notna().sum()} events (mean {e.mean():+.2f} pp); all months {100 * (a > 0).mean():.0f} % (mean {a.mean():+.2f} pp)")
        L.append(f"  - per event: " + ", ".join(f"{m} {v:+.1f}" for m, v in e.items()))
    # 2. event study
    J = list(range(-36, 13))
    paths = []
    for m in ev:
        base = m - 37
        s = west if base.year < 1991 else de
        if base not in s.index:
            continue
        paths.append([s.get(m + j, np.nan) - s.get(base, np.nan) for j in J])
    P = np.array(paths)
    mean = np.nanmean(P, axis=0)
    # reference: same statistic for all months
    allp = []
    for m in months:
        base = m - 37
        s = west if base.year < 1991 else de
        if base in s.index and (m + 12) in s.index:
            allp.append([s.get(m + j, np.nan) - s.get(base, np.nan) for j in J])
    A = np.nanmean(np.array(allp), axis=0)
    L += ["", "## 3. Event study: mean change in unemployment since month m-37 (pp)", "",
          "| Months relative to passage | -24 | -12 | -6 | -1 | 0 | +6 | +12 |", "|---|---|---|---|---|---|---|---|",
          "| Core-cut months | " + " | ".join(f"{mean[J.index(j)]:+.2f}" for j in (-24, -12, -6, -1, 0, 6, 12)) + " |",
          "| All months | " + " | ".join(f"{A[J.index(j)]:+.2f}" for j in (-24, -12, -6, -1, 0, 6, 12)) + " |",
          f"\nEvents in event study: {len(P)}"]
    # figure (Makrowolf style, black and white; see scripts/mw_style.py)
    import mw_style as st
    fig, ax = plt.subplots(figsize=(st.W, 2.9))
    for p in P:
        ax.plot(J, p, color="#d6d6d6", lw=0.6, zorder=1)
    ax.plot(J, A, color=st.INK, lw=1.3, ls="--", zorder=2)
    ax.plot(J, mean, color=st.INK, lw=2.0, zorder=3)
    ax.axvline(0, color=st.INK, lw=0.6, ls=":")
    st.period_note(ax, 0, "Final vote", y=1.01)
    st.zero_line(ax)
    st.end_labels(ax, [(J[-1], mean[-1], f"{mean[-1]:+.1f}", f"Mean of {len(P)}\ncore-cut months", st.INK),
                       (J[-1], A[-1], f"{A[-1]:+.1f}", "Mean of all months,\n1968-2025", st.INK)], gap=1.6)
    lo, hi = ax.get_ylim()
    tk = [v for v in range(int(np.floor(lo)), int(np.ceil(hi)) + 1) if v % 2 == 0]
    st.unit_ticks(ax, tk, "percentage points", fmt="{:+g}")
    ax.set_yticklabels([x.get_text().replace("+0", "0") for x in ax.get_yticklabels()])
    ax.set_xlim(J[0], J[-1])
    ax.set_xticks([-36, -24, -12, 0, 12])
    ax.set_xticklabels(["-36", "-24", "-12", "0", "+12 months"])
    ax.set_xlabel("Months relative to the Bundestag's final vote on a core cut", fontsize=8)
    st.save(fig, "figures/fig_event")
    open("results/timing_monthly.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__" and len(sys.argv) == 1:
    main()


def extras():
    """Fiscal controls, circular permutation, out-of-sample share with parametric-bootstrap interval (monthly and annual)."""
    west, de = monthly()
    raw = yaml.safe_load(open("coding/reform_coding_v3.yaml"))["items"]
    it = r.items().set_index("id")
    ev = sorted({pd.Period(str(x["bundestag_passed"])[:7], "M") for x in raw if x["id"] in it.index and it.loc[x["id"], "target"] == "core"
                 and it.loc[x["id"], "direction"] in ("cut", "deregulation") and str(x.get("bundestag_passed", ""))[:4].isdigit()})
    months = pd.period_range("1968-01", de.index.max(), freq="M")
    d = pd.DataFrame({"y": [int(m in ev) for m in months]}, index=months)
    d["d12"] = [change(west, de, m, 12) for m in months]
    s = r.series()
    d["year"] = [m.year for m in months]
    for c in ["ddebt3", "duic3", "maastricht"]:
        d[c] = d.year.map(s[c])
    L = ["", "## 4. Further checks (12-month window)", ""]
    z = d.dropna()
    b, se, _ = firth(z.y.values.astype(float), np.column_stack([np.ones(len(z)), z.d12, z.ddebt3, z.duic3, z.maastricht]))
    L.append(f"- With annual fiscal controls (debt, contribution rate, Maastricht): {b[1]:+.2f} ({se[1]:.2f}), N {len(z)}, events {int(z.y.sum())}")
    y, x = d.y.values, d.d12.values
    ok = ~np.isnan(x)
    obs = x[(y == 1) & ok].mean() - x[(y == 0) & ok].mean()
    diffs = np.array([x[(np.roll(y, k) == 1) & ok].mean() - x[(np.roll(y, k) == 0) & ok].mean() for k in range(24, len(y) - 24)])
    L.append(f"- Circular permutation of event months (shifts of 24 months or more): observed difference {obs:+.2f} pp, p = {(diffs >= obs).mean():.3f}")
    rng = np.random.default_rng(1)

    def share(Zp, Zq, col):
        X = np.column_stack([np.ones(len(Zp)), Zp[col].values])
        b, se, _ = firth(Zp.y.values.astype(float), X)
        V = np.linalg.inv(X.T @ (X * (lambda p: p * (1 - p))(1 / (1 + np.exp(-X @ b)))[:, None]))
        f = lambda bb, Z: (1 / (1 + np.exp(-(bb[0] + bb[1] * Z[col].values)))).sum()
        k = Zq.y.sum()
        n_q = len(Zq)
        def sh(bb):
            e_act = f(bb, Zq)
            e_pre = f(bb, Zp) / len(Zp) * n_q
            return (e_pre - e_act) / (e_pre - k) if e_pre > k else np.nan
        draws = np.array([sh(rng.multivariate_normal(b, V)) for _ in range(4000)])
        return f(b, Zq), f(b, Zp) / len(Zp) * n_q, int(k), sh(b), np.nanpercentile(draws, [5, 95])
    zz = d[["y", "d12"]].dropna()
    ea, ep, k, shp, ci = share(zz.loc[:"2004-12"], zz.loc["2005-01":], "d12")
    L.append(f"- Monthly model fitted 1968-2004, 2005 onwards: expected core-cut months {ea:.1f} (actual changes), {ep:.1f} (pre-2005 distribution), observed {k}; share explained {shp:.2f} (90 % interval {ci[0]:.2f} to {ci[1]:.2f})")
    yc = r.outcome(r.items(), "core", ["cut", "deregulation"])
    za = pd.concat([yc.rename("y"), s.du3], axis=1).dropna()
    ea, ep, k, shp, ci = share(za.loc[:2004], za.loc[2005:], "du3")
    L.append(f"- Annual model (du3) for comparison: expected {ea:.1f} / {ep:.1f}, observed {k}; share explained {shp:.2f} (90 % interval {ci[0]:.2f} to {ci[1]:.2f})")
    open("results/timing_monthly.md", "a", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "extras":
    extras()
