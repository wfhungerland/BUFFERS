"""Numbers quoted in the text that are not written by other scripts (current coding v3).
Run: python3 scripts/checks_text.py -> results/checks_text.md
"""
import re
import sys

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, "scripts")
import okun_gap as og  # noqa: E402
import reform_v3 as r  # noqa: E402


def main():
    it = r.items()
    s = r.series()
    yc = r.outcome(it, "core", ["cut", "deregulation"])
    L = ["# Text checks on coding v3", ""]
    f = lambda y, cols: r.fit(y, s, cols)
    fmt = lambda b, se, cols: "; ".join(f"{c} {b[i + 1]:+.2f} ({se[i + 1]:.2f})" for i, c in enumerate(cols))
    # permutation
    z = pd.concat([yc.rename("y"), s.du3], axis=1).dropna()
    y, x = z.y.values, z.du3.values
    obs = x[y == 1].mean() - x[y == 0].mean()
    rng = np.random.default_rng(0)
    iid = np.array([(lambda p: x[p == 1].mean() - x[p == 0].mean())(rng.permutation(y)) for _ in range(20000)])
    circ = np.array([x[np.roll(y, k) == 1].mean() - x[np.roll(y, k) == 0].mean() for k in range(1, len(y))])
    L += [f"- Permutation, difference in mean du3 (cut minus other years): {obs:+.2f}; iid p = {(iid >= obs).mean():.3f}; circular p = {(circ >= obs).mean():.3f} ({len(circ)} shifts)",
          f"- Share of years with du3 > 0: {100 * (x > 0).mean():.0f} % ({int((x > 0).sum())} of {len(x)}); cut years with du3 > 0: {int((x[y == 1] > 0).sum())} of {int(y.sum())}"]
    # Hartz IV in 2005
    t = it.copy()
    t.loc[t.id == "v3-2003-04", ["target", "direction", "year"]] = ["core", "cut", 2005]
    b, se, n, k = f(r.outcome(t, "core", ["cut", "deregulation"]), ["du3"])
    L.append(f"- Hartz IV as core cut in 2005: {fmt(b, se, ['du3'])} (cut years {k})")
    # 1989 resettlers' act coded as a core cut
    t = it.copy()
    t.loc[t.id == "v3-1989-03", "target"] = "core"
    b, se, n, k = f(r.outcome(t, "core", ["cut", "deregulation"]), ["du3"])
    L.append(f"- 1989 Resettlers' Integration Act as core cut: {fmt(b, se, ['du3'])} (cut years {k})")
    # output gap
    gap = og.ameco("AVGDGP")
    s["gapfall3"] = [gap.get(yy - 3, np.nan) - gap.get(yy, np.nan) for yy in s.index]
    for cols in (["gapfall3"], ["du3", "gapfall3"]):
        b, se, n, k = f(yc, cols)
        L.append(f"- Output gap: {fmt(b, se, cols)} (N {n})")
    # lagged window
    s["du3l"] = s.du3.shift(1)
    for cols in (["du3l"], ["du3l", "ddebt3", "duic3", "maastricht"]):
        b, se, n, k = f(yc, cols)
        L.append(f"- Window ending t-1: {fmt(b, se, cols)} (N {n})")
    # promulgation / entry into force
    raw = {x["id"]: x for x in yaml.safe_load(open("coding/reform_coding_v3.yaml"))["items"]}
    yr = lambda v: (lambda m: int(m.group()) if m else None)(re.search(r"(19|20)\d\d", str(v)))
    for key, lab in (("bgbl", "promulgation"), ("in_force", "entry into force")):
        t = it.copy()
        t["year"] = [yr(raw[i].get(key)) or yy for i, yy in zip(t.id, t.year)]
        b, se, n, k = f(r.outcome(t, "core", ["cut", "deregulation"]), ["du3"])
        L.append(f"- Dated by {lab} where known: {fmt(b, se, ['du3'])}")
    # far right
    cols = ["du3", "ddebt3", "duic3", "maastricht", "cabinet_left_share", "grand_coalition", "bundesrat_opp_strict_majority",
            "new_government", "years_to_next_election", "far_right_vote_share"]
    b, se, n, k = f(yc, cols)
    L.append(f"- Full controls plus far-right share: du3 {b[1]:+.2f} ({se[1]:.2f}); far-right {b[-1]:+.3f} ({se[-1]:.3f}), "
             f"odds ratio interval {np.exp(b[-1] - 1.96 * se[-1]):.2f} to {np.exp(b[-1] + 1.96 * se[-1]):.2f}; grand coalition (without far right) see reform_v3.md")
    # attention
    a = pd.read_csv("results/plenum_attention.csv").set_index("year")
    s["att"] = a.U_pm.shift(1).reindex(s.index)
    b, se, n, k = f(yc, ["du3", "att"])
    L.append(f"- Attention (previous year's mentions of unemployment per million words): {fmt(b, se, ['du3', 'att'])}")
    # motives
    c = it[(it.target == "core") & it.direction.isin(["cut", "deregulation"])].copy()
    c["u_lag"] = c.year.map(s.u_lag)
    c["du3"] = c.year.map(s.du3)
    dep, _ = og.ba_rates()
    c["u_start"] = [dep.get(yy - 3, np.nan) for yy in c.year]
    g = c.groupby(c.motive.str[:6])[["u_start", "u_lag", "du3"]].mean().round(2)
    L += ["", "Core-cut laws by stated motive (means): u three years before, u in previous year, du3", "", g.to_string()]
    open("results/checks_text.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
