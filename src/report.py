"""Build the markdown tables that the README quotes, straight from metrics.json."""
import json
import os
import numpy as np
import pandas as pd

from .config import OUT, CLASSES
from . import labels


def f(x, nd=3):
    if x is None:
        return "n/a"
    try:
        if isinstance(x, float) and np.isnan(x):
            return "n/a"
    except TypeError:
        pass
    return f"{x:.{nd}f}"


def ci(d, key="auc"):
    lo, hi = d["ci"][key]
    return f"{f(d['point'][key])} [{f(lo)}, {f(hi)}]"


def cohort_table(res):
    rows = []
    for name, prev in res["prevalence"].items():
        row = {"cohort": name}
        for c in CLASSES:
            row[f"{c} n"] = prev[c]["n_pos"]
            row[f"{c} %"] = f(prev[c]["pct"], 1)
        rows.append(row)
    return pd.DataFrame(rows)


def main_table(res):
    rows = []
    for d, r in res["directions"].items():
        for s, sres in r["sets"].items():
            if s == "cross_test" and d.startswith("B_"):
                continue
            for c in CLASSES:
                pc = sres["per_class"][c]
                rows.append({
                    "direction": r["name"], "model": r["model"], "eval set": s,
                    "class": c, "n": pc["point"]["n"], "n_pos": pc["point"]["n_pos"],
                    "prevalence": f(pc["point"]["prevalence"], 3),
                    "AUC [95% CI]": ci(pc, "auc"),
                    "AP": f(pc["point"]["ap"]),
                    "ECE": f(pc["point"]["ece"]),
                    "Brier": f(pc["point"]["brier"]),
                    "mean pred": f(pc["point"]["mean_pred"]),
                })
            rows.append({"direction": r["name"], "model": r["model"], "eval set": s,
                         "class": "MACRO", "n": sres["n"], "n_pos": "",
                         "prevalence": "",
                         "AUC [95% CI]": f"{f(sres['per_class']['macro']['auc'])} "
                                        f"[{f(sres['per_class']['macro']['auc_ci'][0])}, "
                                        f"{f(sres['per_class']['macro']['auc_ci'][1])}]",
                         "AP": "", "ECE": f(sres["per_class"]["macro"]["ece"]),
                         "Brier": f(sres["per_class"]["macro"]["brier"]), "mean pred": ""})
    return pd.DataFrame(rows)


def calibration_table(res):
    rows = []
    for d, r in res["directions"].items():
        for s, sres in r["sets"].items():
            if s == "cross_test" and d.startswith("B_"):
                continue
            rows.append({"direction": r["name"], "model": r["model"], "eval set": s,
                         "n": sres["n"],
                         "ECE raw": f(sres["per_class"]["macro"]["ece"]),
                         "ECE temperature-scaled": f(sres["temperature_scaled"]["macro"]["ece"]),
                         "Brier raw": f(sres["per_class"]["macro"]["brier"]),
                         "Brier temperature-scaled": f(sres["temperature_scaled"]["macro"]["brier"])})
    return pd.DataFrame(rows)


def sensitivity_table(res):
    rows = []
    for variant, d in res["sensitivity"].items():
        for direction, v in d.items():
            row = {"variant": variant, "direction": direction,
                   "macro AUC": f(v["macro"]["auc"]),
                   "macro AUC CI": f"[{f(v['macro']['auc_ci'][0])}, {f(v['macro']['auc_ci'][1])}]"}
            for c in CLASSES:
                row[f"{c} AUC (n+)"] = f"{f(v['per_class'][c]['auc'])} ({v['per_class'][c]['n_pos']})"
            rows.append(row)
    return pd.DataFrame(rows)


def error_table(res):
    rows = []
    for d, v in res["error_analysis"].items():
        df = pd.DataFrame(v["threshold"])
        for _, r in df.iterrows():
            rows.append({"direction": d, "class": r["class"], "n": r["n"], "n_pos": r["n_pos"],
                         "sensitivity@0.5": f(r["sensitivity"]), "specificity@0.5": f(r["specificity"]),
                         "PPV@0.5": f(r["ppv"])})
    return pd.DataFrame(rows)


def coefficient_table(res, direction="A_PTBXL_to_Chapman", top=8):
    r = res["directions"][direction]
    rows = []
    for c, coefs in r.get("top_coefficients", {}).items():
        for i, co in enumerate(coefs[:top]):
            rows.append({"class": c, "rank": i + 1, "feature": co["feature"], "coef": f(co["coef"])})
    return pd.DataFrame(rows)


def confidence_table(res):
    rows = []
    for d, sets in res.get("diagnostics", {}).items():
        for s, v in sets.items():
            cb = v["confidence_bin"]
            rows.append({"direction": d, "eval set": s, "class": "ALL",
                         "n": cb["n"], "mean conf": f(cb["mean_conf"]),
                         "accuracy": f(cb["accuracy"]), "gap": f(cb["gap"])})
            for c in CLASSES:
                pc = cb["per_class"][c]
                rows.append({"direction": d, "eval set": s, "class": c,
                             "n": pc["n"], "mean conf": f(pc["mean_conf"]),
                             "accuracy": f(pc["accuracy"]), "gap": f(pc["gap"])})
    return pd.DataFrame(rows)


def labeled_table(res):
    rows = []
    for d, sets in res.get("diagnostics", {}).items():
        for s, v in sets.items():
            lo = v["labeled_only"]
            for c in CLASSES:
                x = lo["classes"][c]
                rows.append({"direction": d, "eval set": s, "class": c,
                             "n_labeled": lo["n_labeled"], "n_unlabeled": lo["n_unlabeled"],
                             "n_pos": x["n_pos_labeled"],
                             "prevalence_labeled": f(x["prevalence_labeled"]),
                             "mean pred labeled": f(x["mean_pred_labeled"]),
                             "ECE labeled": f(x["ece_labeled"]),
                             "Brier labeled": f(x["brier_labeled"]),
                             "AUC labeled": f(x["auc_labeled"]),
                             "mean pred unlabeled": f(x["mean_pred_unlabeled"])})
    return pd.DataFrame(rows)


def prior_shift_table(res):
    rows = []
    for d, sets in res.get("diagnostics", {}).items():
        for s, v in sets.items():
            ps = v["prior_shift"]
            for c in CLASSES:
                x = ps["classes"][c]
                rows.append({"direction": d, "eval set": s, "class": c,
                             "pi source": f(x["pi_source"]), "pi target (oracle)": f(x["pi_target"]),
                             "mean pred before": f(x["mean_pred_before"]),
                             "mean pred after": f(x["mean_pred_after"]),
                             "ECE before": f(x["ece_before"]), "ECE after": f(x["ece_after"]),
                             "Brier before": f(x["brier_before"]), "Brier after": f(x["brier_after"]),
                             "AUC before": f(x["auc_before"]), "AUC after": f(x["auc_after"])})
            rows.append({"direction": d, "eval set": s, "class": "MACRO",
                         "pi source": "", "pi target (oracle)": "",
                         "mean pred before": "", "mean pred after": "",
                         "ECE before": f(ps["macro"]["ece_before"]),
                         "ECE after": f(ps["macro"]["ece_after"]),
                         "Brier before": f(ps["macro"]["brier_before"]),
                         "Brier after": f(ps["macro"]["brier_after"]),
                         "AUC before": "", "AUC after": ""})
    return pd.DataFrame(rows)


def write_all(res, path=None):
    path = path or os.path.join(OUT, "summary.md")
    tabs = {
        "cohorts": cohort_table(res),
        "main": main_table(res),
        "calibration": calibration_table(res),
        "sensitivity": sensitivity_table(res),
        "errors": error_table(res),
        "coefficients": coefficient_table(res),
        "mapping": labels.chapman_mapping_table(),
        "confidence_bins": confidence_table(res),
        "labeled_only": labeled_table(res),
        "prior_shift": prior_shift_table(res),
    }
    for k, v in tabs.items():
        v.to_csv(os.path.join(OUT, "tables", f"{k}.csv"), index=False)
    with open(path, "w") as fh:
        fh.write("# Generated tables\n\nAll numbers below come from `results/metrics.json` "
                 "(bootstrap 95% CIs, 1000 resamples; 300 for the sensitivity block).\n\n")
        for k, v in tabs.items():
            fh.write(f"## {k}\n\n")
            fh.write(v.to_markdown(index=False))
            fh.write("\n\n")
    return tabs
