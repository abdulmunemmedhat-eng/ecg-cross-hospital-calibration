"""The experiment grid: train on one hospital, test on the other and back.

Direction A: PTB-XL (folds 1-8) -> PTB-XL fold 10 (in-domain) + Chapman (cross)
Direction B: Chapman train (70%) -> Chapman test (15%) (in-domain) + PTB-XL fold 10 (cross)

Patient leakage is checked explicitly: PTB-XL uses the official strat_fold
(patient-respecting) and we assert that no patient_id appears in two splits.
Chapman headers carry no patient identifier; the dataset documentation states
one ECG per patient, so the record-level split is the finest separation
available (documented as an assumption in the README).
"""
import glob
import json
import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from sklearn.model_selection import train_test_split

from .config import OUT, CLASSES, SEED, N_BOOT
from . import labels, models, metrics


# ------------------------------------------------------------------ data
def load_features(dataset):
    files = sorted(glob.glob(os.path.join(OUT, "features", f"{dataset}_*.npz")))
    if not files:
        raise SystemExit(f"no feature shards for {dataset}; run src.extract first")
    X = np.vstack([np.load(f)["X"] for f in files])
    ids = np.concatenate([np.load(f)["ids"] for f in files])
    return X.astype(np.float32), ids


def ptbxl_arrays():
    db = labels.ptbxl_table()
    X, ids = load_features("ptbxl")
    db = db.loc[[int(i) for i in ids]]
    Y = db[CLASSES].values.astype(np.int8)
    return X, Y, ids, db["strat_fold"].values, db["patient_id"].values


def flat_lead_mask(X):
    """Records with at least one completely flat lead (dead channel / dropout)."""
    from .features import feature_names
    cols = [i for i, f in enumerate(feature_names()) if f.endswith("__std_raw")]
    return (X[:, cols] < 1e-6).sum(axis=1) > 0


def chapman_arrays(variant="base", drop_flat=True):
    df = labels.chapman_table(variant)
    X, ids = load_features("chapman")
    df = df.set_index("record").loc[ids]
    if drop_flat:
        keep = ~flat_lead_mask(X)
        df.attrs["n_dropped_flat"] = int((~keep).sum())
        X, ids, df = X[keep], ids[keep], df[keep]
    Y = df[CLASSES].values.astype(np.int8)
    return X, Y, ids, df


def chapman_split(df, seed=SEED):
    """70/15/15 split, stratified on the label combination.

    Implemented by hand instead of sklearn's stratified splitter because some
    label combinations occur a handful of times (MI is 0.45% of the cohort) and
    sklearn refuses strata smaller than 2 in a sub-split. Strata smaller than 7
    go entirely to train.
    """
    keys = df[CLASSES].astype(str).agg("".join, axis=1).values
    rng = np.random.default_rng(seed)
    assign = np.zeros(len(df), dtype=np.int8)
    for k in np.unique(keys):
        idx = np.flatnonzero(keys == k)
        idx = rng.permutation(idx)
        n = len(idx)
        n_tr, n_va = int(round(0.70 * n)), int(round(0.15 * n))
        if n < 7:
            n_tr, n_va = n, 0
        assign[idx[:n_tr]] = 0
        assign[idx[n_tr:n_tr + n_va]] = 1
        assign[idx[n_tr + n_va:]] = 2
    return (np.flatnonzero(assign == 0), np.flatnonzero(assign == 1),
            np.flatnonzero(assign == 2))


def assert_no_patient_leak(patient_ids, splits):
    sets = [set(str(patient_ids[i]) for i in s) for s in splits]
    for a in range(len(sets)):
        for b in range(a + 1, len(sets)):
            inter = sets[a] & sets[b]
            if inter:
                raise AssertionError(f"patient leak between split {a} and {b}: {len(inter)} patients")
    return [len(s) for s in sets]


# ------------------------------------------------------------------ calibration
def _logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def fit_temperature(y, p):
    """One temperature per class, fitted on the source validation split."""
    z = _logit(p)

    def nll(logT):
        pp = 1.0 / (1.0 + np.exp(-z / np.exp(logT)))
        return -np.mean(y * np.log(pp + 1e-9) + (1 - y) * np.log(1 - pp + 1e-9))

    r = minimize_scalar(nll, bounds=(-1.5, 3.0), method="bounded")
    return float(np.exp(r.x))


def apply_temperature(p, T):
    return 1.0 / (1.0 + np.exp(-_logit(p) / T))


# ------------------------------------------------------------------ one direction
def run_direction(name, Xtr, Ytr, Xva, Yva, sets, classes, model_kind="logreg", n_boot=N_BOOT, seed=SEED):
    """sets: list of dicts {name, X, Y, groups}. Returns results dict."""
    if model_kind == "logreg":
        fitted = models.fit_logreg(Xtr, Ytr, Xva, Yva, classes)
        predict = models.predict_logreg
    else:
        fitted = models.fit_mlp(Xtr, Ytr, Xva, Yva, classes, seed=seed)
        predict = models.predict_mlp
    Pva = predict(fitted, Xva, classes)
    temps, temps_info = {}, {}
    for j, c in enumerate(classes):
        T = fit_temperature(Yva[:, j], Pva[:, j])
        temps[c] = T
        temps_info[c] = {"T": T,
                         "ece_before": metrics.ece(Yva[:, j], Pva[:, j]),
                         "ece_after": metrics.ece(Yva[:, j], apply_temperature(Pva[:, j], T))}
    out = {"name": name, "model": model_kind, "val": {
        "n": int(len(Yva)),
        "temperature": temps_info,
        "ece_raw": metrics.ece(Yva.ravel(), Pva.ravel()),
        "ece_scaled": metrics.ece(Yva.ravel(), np.column_stack([apply_temperature(Pva[:, j], temps[c]) for j, c in enumerate(classes)]).ravel()),
    }, "sets": {}}
    for s in sets:
        P = predict(fitted, s["X"], classes)
        Ps = np.column_stack([apply_temperature(P[:, j], temps[c]) for j, c in enumerate(classes)])
        res = metrics.metric_with_ci(s["Y"], P, classes, s["groups"], n_boot=n_boot, seed=seed)
        res_scaled = {"macro": {"ece": metrics.ece(s["Y"].ravel(), Ps.ravel()),
                                "brier": metrics.brier(s["Y"].ravel(), Ps.ravel())}}
        out["sets"][s["name"]] = {"per_class": res, "n": int(len(s["Y"])),
                                  "temperature_scaled": res_scaled}
        np.savez_compressed(os.path.join(OUT, "predictions", f"{name}__{s['name']}.npz"),
                            y=s["Y"].astype(np.int8), p=P.astype(np.float32),
                            p_scaled=Ps.astype(np.float32), ids=s["ids"], groups=s["groups"])
    # coefficients of the interpretable model
    if model_kind == "logreg":
        from .features import feature_names
        fn = feature_names()
        coefs = {}
        for c in classes:
            m = fitted["models"][c]
            if m is None:
                continue
            w = m.coef_[0]
            top = np.argsort(-np.abs(w))[:15]
            coefs[c] = [{"feature": fn[k], "coef": float(w[k])} for k in top]
        out["top_coefficients"] = coefs
        out["chosen_C"] = fitted["chosen"]
    return out
