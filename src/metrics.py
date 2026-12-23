"""Metrics with bootstrap confidence intervals.

Every reported number carries n and a 95% CI. AUC is computed from ranks
(Mann-Whitney form) so that 1000 bootstrap replicates over 45k records stay
cheap on one CPU.
"""
import numpy as np


def auc_rank(y, p):
    """Mann-Whitney AUC with average ranks for ties (no sklearn dependency)."""
    y = np.asarray(y).astype(bool)
    n_pos = int(y.sum())
    n_neg = int(len(y) - n_pos)
    if n_pos == 0 or n_neg == 0:
        return np.nan
    p = np.asarray(p, dtype=np.float64)
    order = np.argsort(p, kind="mergesort")
    sp = p[order]
    uniq_start = np.concatenate([[0], np.flatnonzero(np.diff(sp)) + 1])
    uniq_end = np.concatenate([uniq_start[1:], [len(sp)]])
    avg_rank = (uniq_start + uniq_end + 1) / 2.0          # 1-based average rank
    ranks_sorted = np.repeat(avg_rank, uniq_end - uniq_start)
    ranks = np.empty(len(p), dtype=np.float64)
    ranks[order] = ranks_sorted
    return float((ranks[y].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def average_precision(y, p):
    y = np.asarray(y).astype(bool)
    if y.sum() == 0:
        return np.nan
    order = np.argsort(-p, kind="mergesort")
    y = y[order]
    tp = np.cumsum(y)
    prec = tp / np.arange(1, len(y) + 1)
    return float((prec * y).sum() / y.sum())


def brier(y, p):
    y = np.asarray(y, dtype=np.float64)
    return float(np.mean((np.asarray(p) - y) ** 2))


def ece(y, p, bins=15):
    """Expected calibration error, equal-width bins on [0,1]."""
    y = np.asarray(y, dtype=np.float64)
    p = np.asarray(p, dtype=np.float64)
    edges = np.linspace(0.0, 1.0, bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, bins - 1)
    n = len(p)
    out = 0.0
    for b in range(bins):
        m = idx == b
        if m.sum() == 0:
            continue
        out += m.sum() / n * abs(p[m].mean() - y[m].mean())
    return float(out)


def reliability(y, p, bins=15):
    y = np.asarray(y, dtype=np.float64)
    p = np.asarray(p, dtype=np.float64)
    edges = np.linspace(0.0, 1.0, bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, bins - 1)
    rows = []
    for b in range(bins):
        m = idx == b
        if m.sum() == 0:
            continue
        rows.append({"bin_lo": float(edges[b]), "bin_hi": float(edges[b + 1]),
                     "n": int(m.sum()), "mean_pred": float(p[m].mean()),
                     "frac_pos": float(y[m].mean())})
    return rows


def _group_indexer(groups):
    """Precompute what a group (patient/record) bootstrap needs, once."""
    uniq, inv = np.unique(np.asarray(groups).astype(str), return_inverse=True)
    order = np.argsort(inv, kind="stable")
    counts = np.bincount(inv, minlength=len(uniq))
    starts = np.concatenate([[0], np.cumsum(counts)])
    return uniq, counts, starts, order


def bootstrap_rows(indexer, rng):
    """Vectorised group resample -> row indices (no Python loop over groups)."""
    uniq, counts, starts, order = indexer
    pick = rng.integers(0, len(uniq), len(uniq))
    mult = np.bincount(pick, minlength=len(uniq))          # times each group is drawn
    sel = np.repeat(np.arange(len(uniq)), mult)
    lens = counts[sel]
    offs = np.repeat(starts[sel], lens) + (np.arange(lens.sum()) - np.repeat(np.cumsum(lens) - lens, lens))
    return order[offs]


def metric_with_ci(y, p, classes, groups, n_boot=1000, seed=42, bins=15):
    """Per-class AUC/AP/ECE/Brier and macro averages, all with 95% bootstrap CIs.

    One resample is drawn per replicate and reused for every class, so the
    macro CI is the percentile of the per-replicate macro mean.
    """
    y = np.asarray(y)
    p = np.asarray(p)
    indexer = _group_indexer(groups)
    keys = ["auc", "ap", "brier", "ece"]
    point, boot = {}, {c: {k: [] for k in keys} for c in classes}
    for j, c in enumerate(classes):
        yj, pj = y[:, j], p[:, j]
        point[c] = {"auc": auc_rank(yj, pj), "ap": average_precision(yj, pj),
                    "brier": brier(yj, pj), "ece": ece(yj, pj, bins),
                    "n": int(len(yj)), "n_pos": int(yj.sum()),
                    "prevalence": float(yj.mean()), "mean_pred": float(pj.mean())}
    rng = np.random.default_rng(seed)
    macro_boot, pool_boot = [], {"ece": [], "brier": []}
    for _ in range(n_boot):
        idx = bootstrap_rows(indexer, rng)
        pool_boot["ece"].append(ece(y[idx].ravel(), p[idx].ravel(), bins))
        pool_boot["brier"].append(brier(y[idx].ravel(), p[idx].ravel()))
        vals = {}
        for j, c in enumerate(classes):
            yb, pb = y[idx, j], p[idx, j]
            vals[c] = {"auc": auc_rank(yb, pb), "ap": average_precision(yb, pb),
                       "brier": brier(yb, pb), "ece": ece(yb, pb, bins)}
            for k in keys:
                boot[c][k].append(vals[c][k])
        macro_boot.append(np.mean([vals[c]["auc"] for c in classes
                                   if not np.isnan(vals[c]["auc"])]) if len(classes) else np.nan)
    res = {}
    for c in classes:
        ci = {}
        for k in keys:
            v = np.asarray(boot[c][k], dtype=float)
            v = v[~np.isnan(v)]
            ci[k] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else [np.nan, np.nan]
        res[c] = {"point": point[c], "ci": ci}
    # macro AUC = mean of the per-class AUCs; macro ECE/Brier = pooled over all
    # (record, class) probability entries, so the point estimate and the
    # bootstrap distribution are the same functional.
    macro = {}
    aucs = [res[c]["point"]["auc"] for c in classes if not np.isnan(res[c]["point"]["auc"])]
    macro["auc"] = float(np.mean(aucs)) if aucs else np.nan
    macro["ece"] = ece(y.ravel(), p.ravel(), bins)
    macro["brier"] = brier(y.ravel(), p.ravel())
    mb = np.asarray(macro_boot, dtype=float); mb = mb[~np.isnan(mb)]
    macro["auc_ci"] = [float(np.percentile(mb, 2.5)), float(np.percentile(mb, 97.5))] if len(mb) else [np.nan, np.nan]
    for k in ["brier", "ece"]:
        v = np.asarray(pool_boot[k], dtype=float)
        macro[k + "_ci"] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
    res["macro"] = macro
    return res
