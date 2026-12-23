"""End-to-end run: features -> four evaluations -> calibration -> figures -> tables.

Usage:  python3 -m src.run_all          (expects results/features/*.npz from src.extract)
Writes results/metrics.json, results/tables/*.csv|md, results/summary.md, figures/*.png
"""
import json
import os
import time
import numpy as np
import pandas as pd

from .config import OUT, FIG, CLASSES, SEED, N_BOOT
from . import labels, experiments as E, metrics, plots, error_analysis, diagnostics as D


def cached(name, fn):
    """Compute once, then reuse: the grid is long enough to span run limits."""
    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
    path = os.path.join(OUT, "parts", f"{name}.json")
    if os.path.exists(path):
        with open(path) as fh:
            print(f"reusing {name}", flush=True)
            return json.load(fh)
    val = fn()
    with open(path, "w") as fh:
        json.dump(val, fh, default=float)
    return val


def fmt(x, nd=3):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    return f"{x:.{nd}f}"


def ci_txt(point, ci, nd=3):
    return f"{fmt(point, nd)} [{fmt(ci[0], nd)}, {fmt(ci[1], nd)}]"





def _report():
    from . import report
    with open(os.path.join(OUT, "metrics.json")) as fh:
        res = json.load(fh)
    report.write_all(res)
    print("summary written", flush=True)


def main():
    t_start = time.time()
    os.makedirs(os.path.join(OUT, "tables"), exist_ok=True)
    db = labels.ptbxl_table()
    Xp, Yp, idp, folds, pats = E.ptbxl_arrays()
    Xc, Yc, idc, dfc = E.chapman_arrays("base")

    tr = np.flatnonzero(folds <= 8)
    va = np.flatnonzero(folds == 9)
    te = np.flatnonzero(folds == 10)
    n_pat = E.assert_no_patient_leak(pats, [tr, va, te])
    ctr, cva, cte = E.chapman_split(dfc)
    print(f"PTB-XL split rows {n_pat}; Chapman split {len(ctr)}/{len(cva)}/{len(cte)}", flush=True)

    res = {
        "meta": {
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "seed": SEED, "n_boot": N_BOOT,
            "ptbxl": {"records": int(len(Xp)), "patients": int(pd.Series(pats).nunique()),
                      "split_train": int(len(tr)), "split_val": int(len(va)), "split_test": int(len(te)),
                      "patient_overlap": 0,
                      "records_without_superclass": int(db.attrs["records_without_class"]),
                      "statements_per_class": db.attrs["statements_per_class"]},
            "chapman": {"records": int(len(Xc)),
                        "records_in_dataset": 45152,
                        "dropped_flat_leads": int(dfc.attrs.get("n_dropped_flat", 0)),
                        "split_train": int(len(ctr)),
                        "split_val": int(len(cva)), "split_test": int(len(cte))},
            "features": {"n_features": int(Xp.shape[1]), "fs": 100, "n_samples": 1000},
        },
        "prevalence": {},
        "directions": {},
        "sensitivity": {},
    }
    for name, Y in [("PTB-XL (all records)", Yp)] + \
                   [(f"Chapman ({v})", labels.chapman_table(v).set_index("record").loc[idc][CLASSES].values)
                    for v in ["strict", "base", "broad"]]:
        res["prevalence"][name] = {c: {"n_pos": int(Y[:, j].sum()),
                                       "pct": float(100 * Y[:, j].mean())} for j, c in enumerate(CLASSES)}

    sets_A = [
        {"name": "in_domain", "X": Xp[te], "Y": Yp[te], "ids": idp[te], "groups": pats[te].astype(str)},
        {"name": "cross", "X": Xc, "Y": Yc, "ids": idc, "groups": idc},
        {"name": "cross_test", "X": Xc[cte], "Y": Yc[cte], "ids": idc[cte], "groups": idc[cte]},
    ]
    sets_B = [
        {"name": "in_domain", "X": Xc[cte], "Y": Yc[cte], "ids": idc[cte], "groups": idc[cte]},
        {"name": "cross", "X": Xp[te], "Y": Yp[te], "ids": idp[te], "groups": pats[te].astype(str)},
    ]

    res["directions"]["A_PTBXL_to_Chapman"] = cached("A_logreg", lambda: E.run_direction(
        "A_PTBXL_to_Chapman", Xp[tr], Yp[tr], Xp[va], Yp[va], sets_A, CLASSES, "logreg"))
    res["directions"]["B_Chapman_to_PTBXL"] = cached("B_logreg", lambda: E.run_direction(
        "B_Chapman_to_PTBXL", Xc[ctr], Yc[ctr], Xc[cva], Yc[cva], sets_B, CLASSES, "logreg"))

    # ---- sensitivity of the label map (direction A: predictions fixed, labels change)
    print("sensitivity", flush=True)
    predA = np.load(os.path.join(OUT, "predictions", "A_PTBXL_to_Chapman__cross.npz"))
    for variant in ["strict", "base", "broad"]:
        Yv = labels.chapman_table(variant).set_index("record").loc[idc][CLASSES].values.astype(np.int8)
        m = metrics.metric_with_ci(Yv, predA["p"], CLASSES, idc, n_boot=300, seed=SEED)
        res["sensitivity"].setdefault(variant, {})["A_PTBXL_to_Chapman"] = {
            "macro": m["macro"], "per_class": {c: {"auc": m[c]["point"]["auc"],
                                                   "auc_ci": m[c]["ci"]["auc"],
                                                   "n_pos": m[c]["point"]["n_pos"]} for c in CLASSES}}
    for variant in ["strict", "broad"]:
        print(f"sensitivity direction B, variant {variant}", flush=True)
        Xc2, Yc2, idc2, dfc2 = E.chapman_arrays(variant)
        assert np.array_equal(idc2, idc)
        ctr2, cva2, cte2 = E.chapman_split(dfc2)
        r = cached(f"B_variant_{variant}", lambda: E.run_direction(
            f"B_variant_{variant}", Xc2[ctr2], Yc2[ctr2], Xc2[cva2], Yc2[cva2],
            [{"name": "cross", "X": Xp[te], "Y": Yp[te], "ids": idp[te],
              "groups": pats[te].astype(str)}], CLASSES, "logreg", n_boot=300))
        res["sensitivity"].setdefault(variant, {})["B_Chapman_to_PTBXL"] = {
            "macro": r["sets"]["cross"]["per_class"]["macro"],
            "per_class": {c: {"auc": r["sets"]["cross"]["per_class"][c]["point"]["auc"],
                              "auc_ci": r["sets"]["cross"]["per_class"][c]["ci"]["auc"],
                              "n_pos": r["sets"]["cross"]["per_class"][c]["point"]["n_pos"]} for c in CLASSES}}

    # ---- secondary model
    print("MLP (secondary model)", flush=True)
    res["directions"]["A_PTBXL_to_Chapman__mlp"] = cached("A_mlp", lambda: E.run_direction(
        "A_PTBXL_to_Chapman__mlp", Xp[tr], Yp[tr], Xp[va], Yp[va], sets_A, CLASSES, "mlp"))
    res["directions"]["B_Chapman_to_PTBXL__mlp"] = cached("B_mlp", lambda: E.run_direction(
        "B_Chapman_to_PTBXL__mlp", Xc[ctr], Yc[ctr], Xc[cva], Yc[cva], sets_B, CLASSES, "mlp"))

    # ---- diagnostics: confidence bins, labeled-only calibration, prior shift
    print("diagnostics", flush=True)
    lab = {}
    for rec, nc in zip(idc, dfc["n_classes"].values):
        lab[("chapman", str(rec))] = int(nc) >= 1
    for rec, nc in zip(idp, db["n_classes"].values):
        lab[("ptbxl", str(rec))] = int(nc) >= 1
    pi_src = {
        "A_PTBXL_to_Chapman": {c: float(Yp[tr][:, j].mean()) for j, c in enumerate(CLASSES)},
        "B_Chapman_to_PTBXL": {c: float(Yc[ctr][:, j].mean()) for j, c in enumerate(CLASSES)},
    }
    res["diagnostics"] = {}
    for d in [k for k in res["directions"]]:
        cohort = "chapman" if d.startswith("A_") else "ptbxl"
        for sname in res["directions"][d]["sets"]:
            path = os.path.join(OUT, "predictions", f"{d}__{sname}.npz")
            if not os.path.exists(path):
                continue
            z = np.load(path)
            c2 = "ptbxl" if (d.startswith("A_") and sname == "in_domain") or \
                            (d.startswith("B_") and sname == "cross") else "chapman"
            labeled = np.array([lab[(c2, str(i))] for i in z["ids"]])
            pi = pi_src["A_PTBXL_to_Chapman" if d.startswith("A_") else "B_Chapman_to_PTBXL"]
            res["diagnostics"].setdefault(d, {})[sname] = D.evaluate_set(
                z["y"], z["p"], CLASSES, labeled, pi)

    # ---- error analysis
    print("error analysis", flush=True)
    ea = {}
    for d, sname in [("A_PTBXL_to_Chapman", "cross"), ("B_Chapman_to_PTBXL", "cross")]:
        p = np.load(os.path.join(OUT, "predictions", f"{d}__{sname}.npz"))
        thr = error_analysis.per_class_threshold(p["y"], p["p"], CLASSES)
        errs = error_analysis.confident_errors(p["y"], p["p"], p["ids"], CLASSES, top=15)
        thr.to_csv(os.path.join(OUT, "tables", f"threshold_{d}.csv"), index=False)
        errs.to_csv(os.path.join(OUT, "tables", f"confident_errors_{d}.csv"), index=False)
        ea[d] = {"threshold": thr.to_dict("records"),
                 "confident_errors": errs.to_dict("records"),
                 "n_confident_errors": int(len(errs))}
    res["error_analysis"] = ea

    # waveforms of the most confident mistakes
    examples = []
    for d in ["A_PTBXL_to_Chapman", "B_Chapman_to_PTBXL"]:
        errs = pd.DataFrame(ea[d]["confident_errors"]).head(2)
        for _, r in errs.iterrows():
            ds = "chapman" if d.startswith("A_") else "ptbxl"
            sig = error_analysis.load_signal(ds, r["record"])
            if sig is None:
                continue
            examples.append({"signal": sig,
                             "title": f"{d}  record {r['record']}  true={r['true_classes']}  "
                                      f"predicted {r['predicted']} p={r['p_predicted']:.3f}"})
    if examples:
        plots.waveform_figure(examples, os.path.join(FIG, "confident_error_waveforms.png"))

    with open(os.path.join(OUT, "metrics.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)

    # ---- figures
    print("figures", flush=True)
    plots.roc_figure("A_PTBXL_to_Chapman", "in_domain", "PTB-XL -> PTB-XL (fold 10, in-domain)", os.path.join(FIG, "roc_in_domain_ptbxl.png"))
    plots.roc_figure("A_PTBXL_to_Chapman", "cross", "PTB-XL -> Chapman (cross-dataset)", os.path.join(FIG, "roc_cross_ptbxl_to_chapman.png"))
    plots.roc_figure("B_Chapman_to_PTBXL", "in_domain", "Chapman -> Chapman (held-out, in-domain)", os.path.join(FIG, "roc_in_domain_chapman.png"))
    plots.roc_figure("B_Chapman_to_PTBXL", "cross", "Chapman -> PTB-XL (cross-dataset)", os.path.join(FIG, "roc_cross_chapman_to_ptbxl.png"))
    plots.reliability_figure("A_PTBXL_to_Chapman", "cross", "Reliability, PTB-XL -> Chapman (cross-dataset)", os.path.join(FIG, "reliability_cross.png"))
    plots.reliability_figure("A_PTBXL_to_Chapman", "in_domain", "Reliability, PTB-XL -> PTB-XL (in-domain)", os.path.join(FIG, "reliability_in_domain.png"))
    plots.per_class_figure(res["directions"], os.path.join(FIG, "per_class_transfer.png"))
    plots.gap_figure(res["directions"], os.path.join(FIG, "transfer_gap.png"))
    plots.calibration_figure(res["directions"], os.path.join(FIG, "calibration_before_after.png"))
    _report()
    print(f"done in {time.time()-t_start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
