"""Two deliberately small models.

logreg : one L2 logistic regression per superclass on the 288 features
         (lbfgs, max_iter=400, tol=1e-3 - sized for one CPU; the C grid is
         chosen per class on the source validation split by log-loss).
         Interpretable: a coefficient is "this lead's property pushes towards
         this class", and the sign is readable.
mlp    : one small multi-label MLP (64 hidden units) on the same features,
         used only to check that the transfer gap is not an artefact of the
         linear model. It is the largest model that fits in 1 GB of RAM on a
         single core; a 1D CNN over 12x1000 samples was ruled out (see README).
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

C_GRID = [0.01, 0.03, 0.1, 0.3]


def fit_logreg(Xtr, Ytr, Xva, Yva, classes):
    scaler = StandardScaler().fit(Xtr)
    Xtr_s, Xva_s = scaler.transform(Xtr), scaler.transform(Xva)
    models, chosen = {}, {}
    for j, c in enumerate(classes):
        ytr, yva = Ytr[:, j], Yva[:, j]
        if ytr.sum() < 10:
            models[c] = None
            chosen[c] = None
            continue
        best, best_c = np.inf, None
        for C in C_GRID:
            m = LogisticRegression(C=C, max_iter=400, tol=1e-3, solver="lbfgs")
            m.fit(Xtr_s, ytr)
            p = m.predict_proba(Xva_s)[:, 1]
            ll = log_loss(yva, np.clip(p, 1e-6, 1 - 1e-6), labels=[0, 1])
            if ll < best:
                best, best_c = ll, C
        m = LogisticRegression(C=best_c, max_iter=400, tol=1e-3, solver="lbfgs")
        m.fit(Xtr_s, ytr)
        models[c] = m
        chosen[c] = {"C": best_c, "val_logloss": float(best)}
    return {"kind": "logreg", "scaler": scaler, "models": models, "chosen": chosen}


def predict_logreg(fitted, X, classes):
    Xs = fitted["scaler"].transform(X)
    P = np.full((len(X), len(classes)), np.nan)
    for j, c in enumerate(classes):
        m = fitted["models"][c]
        if m is not None:
            P[:, j] = m.predict_proba(Xs)[:, 1]
    return P


def fit_mlp(Xtr, Ytr, Xva, Yva, classes, seed=42):
    scaler = StandardScaler().fit(Xtr)
    m = MLPClassifier(hidden_layer_sizes=(64,), alpha=1e-3, max_iter=300,
                      early_stopping=True, n_iter_no_change=10, random_state=seed)
    m.fit(scaler.transform(Xtr), Ytr)
    return {"kind": "mlp", "scaler": scaler, "model": m}


def predict_mlp(fitted, X, classes):
    Xs = fitted["scaler"].transform(X)
    proba = fitted["model"].predict_proba(Xs)
    if isinstance(proba, list):
        return np.column_stack([np.asarray(proba[j])[:, 1] if np.asarray(proba[j]).ndim > 1
                                else np.asarray(proba[j]) for j in range(len(classes))])
    return np.asarray(proba)
