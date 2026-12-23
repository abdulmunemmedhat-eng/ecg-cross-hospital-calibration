"""Diagnostics added after external review of the first release.

Three questions the headline ECE does not answer on its own:

1. `confidence_bin` - among the predictions the model is *most sure* about
   (0.85 <= p < 0.95), how often is it actually right, per evaluation set and
   per class? This is the human-readable version of the calibration collapse.
2. `labeled_only` - Chapman records with no mapped superclass at all are
   scored as negatives for every class. That is a defensible convention for a
   multi-label problem, but it drags the NORM reliability curve down. Here the
   same metrics are recomputed on the subset that has at least one superclass,
   plus the mean predicted probability on the unlabeled subset.
3. `prior_shift` - a per-class prior correction (odds multiplied by the source
   / target prevalence ratio) as an *oracle* ceiling: it uses the target
   prevalence, which is unknown in practice. It splits the collapse into "this
   much is base rate" and "this much is something else".

Nothing here is used by the model; all three read the saved predictions.
"""
import numpy as np

from . import metrics


def _logit(p):
    p = np.clip(np.asarray(p, dtype=np.float64), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def confidence_bin(y, p, classes, lo=0.85, hi=0.95, labeled=None):
    """Accuracy of the predictions whose probability falls in [lo, hi)."""
    y = np.asarray(y)
    p = np.asarray(p, dtype=np.float64)
    m = (p >= lo) & (p < hi)
    out = {"lo": lo, "hi": hi, "n": int(m.sum()),
           "mean_conf": float(p[m].mean()) if m.any() else float("nan"),
           "accuracy": float(y[m].mean()) if m.any() else float("nan"),
           "per_class": {}}
    out["gap"] = out["mean_conf"] - out["accuracy"]
    if labeled is not None:
        lab = np.asarray(labeled, dtype=bool)[:, None] & np.ones((1, len(classes)), dtype=bool)
        m_lab = m & lab
        out["labeled_only"] = {
            "n": int(m_lab.sum()),
            "mean_conf": float(p[m_lab].mean()) if m_lab.any() else float("nan"),
            "accuracy": float(y[m_lab].mean()) if m_lab.any() else float("nan"),
        }
        out["unlabeled_only"] = {
            "n": int((m & ~lab).sum()),
            "accuracy": float(y[m & ~lab].mean()) if (m & ~lab).any() else float("nan"),
        }
    for j, c in enumerate(classes):
        mj = m[:, j]
        n = int(mj.sum())
        acc = float(y[mj, j].mean()) if n else float("nan")
        conf = float(p[mj, j].mean()) if n else float("nan")
        out["per_class"][c] = {"n": n, "mean_conf": conf, "accuracy": acc,
                               "gap": conf - acc, "n_pos": int(y[mj, j].sum()) if n else 0}
    return out


def labeled_only(y, p, classes, labeled):
    """Metrics on the records that carry at least one superclass, plus what the
    model predicts on the records that carry none."""
    y = np.asarray(y)
    p = np.asarray(p, dtype=np.float64)
    labeled = np.asarray(labeled, dtype=bool)
    unl = ~labeled
    out = {"n_labeled": int(labeled.sum()), "n_unlabeled": int(unl.sum()),
           "frac_unlabeled": float(unl.mean()) if len(unl) else float("nan"),
           "classes": {}}
    ece_all, ece_lab = [], []
    for j, c in enumerate(classes):
        yl, pl = y[labeled, j], p[labeled, j]
        out["classes"][c] = {
            "n_pos_labeled": int(yl.sum()),
            "prevalence_labeled": float(yl.mean()) if len(yl) else float("nan"),
            "mean_pred_labeled": float(pl.mean()) if len(pl) else float("nan"),
            "ece_labeled": metrics.ece(yl, pl),
            "brier_labeled": metrics.brier(yl, pl),
            "auc_labeled": metrics.auc_rank(yl, pl),
            "mean_pred_unlabeled": float(p[unl, j].mean()) if unl.any() else float("nan"),
        }
        ece_all.append(metrics.ece(y[:, j], p[:, j]))
        ece_lab.append(out["classes"][c]["ece_labeled"])
    # mean of the per-class ECEs, which is a different aggregation from the
    # pooled ECE that the headline uses
    out["mean_ece_all"] = float(np.mean(ece_all))
    out["mean_ece_labeled"] = float(np.mean(ece_lab))
    # the pooled figures restricted to the labelled records, so that the
    # sensitivity analysis can be compared with the headline on the same scale
    out["pooled_ece_labeled"] = metrics.ece(y[labeled].ravel(), p[labeled].ravel())
    out["pooled_brier_labeled"] = metrics.brier(y[labeled].ravel(), p[labeled].ravel())
    return out


def prior_shift(y, p, classes, pi_source, pi_target=None):
    """Per-class prior correction, and its effect on ECE and Brier.

    p' = sigmoid(logit(p) + logit(pi_target) - logit(pi_source))

    pi_source is the prevalence the model was trained on (known). pi_target is
    the prevalence of the evaluation cohort, i.e. the answer we would not have
    in a new hospital: this correction is therefore an oracle ceiling, not a
    method that could be shipped.
    """
    y = np.asarray(y)
    p = np.asarray(p, dtype=np.float64)
    out = {"oracle": True, "classes": {}}
    P = p.copy()
    for j, c in enumerate(classes):
        ps = float(pi_source[c])
        pt = float(pi_target[c]) if pi_target is not None else float(y[:, j].mean())
        shift = _logit(pt) - _logit(ps)
        P[:, j] = _sigmoid(_logit(p[:, j]) + shift)
        out["classes"][c] = {
            "pi_source": ps, "pi_target": pt, "logit_shift": float(shift),
            "n": int(len(y)), "n_pos": int(y[:, j].sum()),
            "mean_pred_before": float(p[:, j].mean()),
            "mean_pred_after": float(P[:, j].mean()),
            "ece_before": metrics.ece(y[:, j], p[:, j]),
            "ece_after": metrics.ece(y[:, j], P[:, j]),
            "brier_before": metrics.brier(y[:, j], p[:, j]),
            "brier_after": metrics.brier(y[:, j], P[:, j]),
            "auc_before": metrics.auc_rank(y[:, j], p[:, j]),
            "auc_after": metrics.auc_rank(y[:, j], P[:, j]),
        }
    out["macro"] = {
        "ece_before": metrics.ece(y.ravel(), p.ravel()),
        "ece_after": metrics.ece(y.ravel(), P.ravel()),
        "brier_before": metrics.brier(y.ravel(), p.ravel()),
        "brier_after": metrics.brier(y.ravel(), P.ravel()),
    }
    out["mean_pred_after"] = {c: float(P[:, j].mean()) for j, c in enumerate(classes)}
    return out


def evaluate_set(y, p, classes, labeled, pi_source, lo=0.85, hi=0.95):
    return {"confidence_bin": confidence_bin(y, p, classes, lo, hi, labeled),
            "labeled_only": labeled_only(y, p, classes, labeled),
            "prior_shift": prior_shift(y, p, classes, pi_source)}
