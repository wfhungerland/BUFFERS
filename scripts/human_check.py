"""Blind human check of the legislative coding.

make  : python3 scripts/human_check.py make  -> coding/human_check_sheet.csv (35 laws, no codes shown)
score : python3 scripts/human_check.py score -> results/human_check.md (agreement and Cohen's kappa)
Sample: all laws that make a year a core-cut year (they drive the results) plus a random draw from the rest,
stratified by target (core, margin, pension, other); seed fixed.
"""
import sys

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, "scripts")
import reform_v3 as r  # noqa: E402

SHEET = "coding/human_check_sheet.csv"


def kappa(a, b):
    a, b = pd.Series(a).astype(str), pd.Series(b).astype(str)
    po = (a == b).mean()
    cats = set(a) | set(b)
    pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return po, (po - pe) / (1 - pe) if pe < 1 else np.nan


def make():
    it = r.items()
    raw = {x["id"]: x for x in yaml.safe_load(open("coding/reform_coding_v3.yaml"))["items"]}
    core_cut = it[(it.target == "core") & it.direction.isin(["cut", "deregulation"])]
    rest = it.drop(core_cut.index)
    rng = np.random.default_rng(20261201)
    need = 35 - len(core_cut)
    shares = rest.target.value_counts(normalize=True)
    pick = []
    for t, sh in shares.items():
        pool = rest[rest.target == t].index.to_numpy()
        k = min(len(pool), max(1, int(round(sh * need))))
        pick += list(rng.choice(pool, k, replace=False))
    sample = pd.concat([core_cut, rest.loc[pick]]).sample(frac=1, random_state=7)
    rows = []
    for _, x in sample.iterrows():
        it0 = raw[x.id]
        law = it0["law"]
        urls = it0.get("source_url") or []
        rows.append({"id": x.id, "year_passed": x.year,
                     "law_official": law.get("official") if isinstance(law, dict) else str(law),
                     "what_changed": it0.get("what", ""),
                     "sources": " ; ".join(urls if isinstance(urls, list) else [str(urls)]),
                     "YOUR_core_or_not (core/margin/pension/other)": "",
                     "YOUR_direction (cut/expansion/mixed/deregulation/re-regulation)": "",
                     "YOUR_size (1/2/3)": "", "YOUR_comment": ""})
    pd.DataFrame(rows).to_csv(SHEET, index=False, encoding="utf-8-sig")
    print(f"{len(rows)} laws written to {SHEET} ({len(core_cut)} core-cut laws, {len(pick)} others)")


def score():
    import os
    xl = SHEET.replace(".csv", ".xlsx")
    if os.path.exists(xl) and pd.read_excel(xl).iloc[:, 6].notna().any():
        h = pd.read_excel(xl)
    else:
        h = pd.read_csv(SHEET, encoding="utf-8-sig")
    h.columns = ["id", "year", "law", "what", "src", "target_h", "dir_h", "size_h", "comment"]
    h = h[h.dir_h.notna()]
    it = r.items().set_index("id")
    z = h.join(it[["target", "direction", "size"]], on="id")
    z["cut_h"] = z.dir_h.str.strip().isin(["cut", "deregulation"])
    z["cut_1"] = z.direction.isin(["cut", "deregulation"])
    L = ["# Blind human check of the coding", "", f"Laws coded: {len(z)}", ""]
    for lab, a, b in (("Direction", z.dir_h.str.strip(), z.direction), ("Cut versus other", z.cut_h, z.cut_1),
                      ("Target", z.target_h.str.strip(), z.target), ("Size", z.size_h.astype(str).str[:1], z["size"].astype(str))):
        po, k = kappa(a.values, b.values)
        L.append(f"- {lab}: agreement {100 * po:.0f} %, Cohen's kappa {k:.2f}")
    cc = z[(z.target == "core") & z.cut_1]
    L.append(f"- Core cuts in the main coding confirmed as core cuts by the human coder: {int(((cc.target_h.str.strip() == 'core') & cc.cut_h).sum())} of {len(cc)}")
    L += ["", "Disagreements:", ""] + [f"- {x.id}: main {x.target}/{x.direction}/{x.size}; human {x.target_h}/{x.dir_h}/{x.size_h}"
                                       for _, x in z.iterrows() if (x.dir_h.strip() != x.direction) or (str(x.target_h).strip() != x.target)]
    open("results/human_check.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]]()
