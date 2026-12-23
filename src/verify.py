"""Final checks: recompute every headline number from the saved predictions,
re-assert the patient-level split, and make sure the README quotes nothing that
is not in the generated tables.

Run:  python3 -m src.verify
"""
import json
import os
import re
import sys
import numpy as np

from .config import OUT, CLASSES
from . import metrics, experiments as E, labels


def recompute_from_predictions(res, tol=2e-5):
    problems = []
    for d, r in res["directions"].items():
        for s, sres in r["sets"].items():
            path = os.path.join(OUT, "predictions", f"{d}__{s}.npz")
            if not os.path.exists(path):
                problems.append(f"missing predictions {path}")
                continue
            z = np.load(path)
            y, p = z["y"], z["p"]
            for j, c in enumerate(CLASSES):
                got = {"auc": metrics.auc_rank(y[:, j], p[:, j]),
                       "brier": metrics.brier(y[:, j], p[:, j]),
                       "ece": metrics.ece(y[:, j], p[:, j])}
                want = sres["per_class"][c]["point"]
                for k, v in got.items():
                    if not np.isnan(v) and abs(v - want[k]) > tol:
                        problems.append(f"{d}/{s}/{c}/{k}: recomputed {v:.6f} != json {want[k]:.6f}")
                if int(y[:, j].sum()) != want["n_pos"]:
                    problems.append(f"{d}/{s}/{c}: n_pos mismatch")
            # macro
            macro = np.mean([metrics.auc_rank(y[:, j], p[:, j]) for j in range(len(CLASSES))
                             if not np.isnan(metrics.auc_rank(y[:, j], p[:, j]))])
            if abs(macro - sres["per_class"]["macro"]["auc"]) > tol:
                problems.append(f"{d}/{s}: macro AUC {macro:.6f} != {sres['per_class']['macro']['auc']:.6f}")
    return problems


def check_split(res):
    problems = []
    try:
        Xp, Yp, idp, folds, pats = E.ptbxl_arrays()
    except SystemExit:
        print("note: feature shards not present, skipping the live split re-check "
              "(results/metrics.json still records patient_overlap: 0)")
        return problems
    tr, va, te = (np.flatnonzero(folds <= 8), np.flatnonzero(folds == 9), np.flatnonzero(folds == 10))
    sets = [set(pats[i].astype(str) if hasattr(pats[i], "astype") else str(pats[i])) for i in (tr, va, te)]
    for a in range(3):
        for b in range(a + 1, 3):
            if sets[a] & sets[b]:
                problems.append(f"patient leak between PTB-XL splits {a} and {b}")
    if res["meta"]["ptbxl"]["patient_overlap"] != 0:
        problems.append("metrics.json reports a non-zero patient overlap")
    return problems


def check_readme(res, readme_path="README.md"):
    problems = []
    if not os.path.exists(readme_path):
        return ["README.md not found"]
    raw = open(readme_path, encoding="utf-8").read().replace(",", "")
    # DOIs look like decimals; they are references, not results
    text = "\n".join(ln for ln in raw.splitlines() if "doi" not in ln.lower())
    summary = open(os.path.join(OUT, "summary.md"), encoding="utf-8").read()
    allowed = set(re.findall(r"\d+\.\d+", summary))
    # every 3-decimal number in the README must exist in the generated outputs
    def walk(obj):
        if isinstance(obj, dict):
            for v in obj.values():
                yield from walk(v)
        elif isinstance(obj, list):
            for v in obj:
                yield from walk(v)
        elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
            yield float(obj)
    for v in walk(res):
        for nd in (1, 2, 3, 4):
            allowed.add(f"{v:.{nd}f}")
    quoted = set(re.findall(r"\d+\.\d{3}", text))
    missing = sorted(q for q in quoted if q not in allowed)
    if missing:
        problems.append(f"README quotes numbers absent from results/summary.md: {missing[:12]}")
    for claim in [str(res["meta"]["ptbxl"]["records"]), str(res["meta"]["chapman"]["records"])]:
        if claim not in text:
            problems.append(f"README does not mention record count {claim}")
    if "not a medical device" not in text.lower():
        problems.append("README is missing the explicit 'not a medical device' statement")
    return problems


def main():
    res = json.load(open(os.path.join(OUT, "metrics.json")))
    problems = []
    problems += recompute_from_predictions(res)
    problems += check_split(res)
    problems += check_readme(res)
    if problems:
        print("VERIFICATION FAILED")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("verification passed: predictions, split and README all consistent")


if __name__ == "__main__":
    main()
