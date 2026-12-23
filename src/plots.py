"""All figures. Matplotlib only, Agg backend (headless)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, roc_auc_score

from .config import OUT, FIG, CLASSES
from .metrics import reliability

COLORS = {"NORM": "#2a9d8f", "MI": "#e76f51", "STTC": "#e9c46a", "CD": "#457b9d", "HYP": "#8e5ea2"}
DIR_LABELS = {"A_PTBXL_to_Chapman": "PTB-XL \u2192 Chapman", "B_Chapman_to_PTBXL": "Chapman \u2192 PTB-XL",
              "A_PTBXL_to_Chapman__mlp": "PTB-XL \u2192 Chapman (MLP)",
              "B_Chapman_to_PTBXL__mlp": "Chapman \u2192 PTB-XL (MLP)"}


def _load(direction, set_name):
    d = np.load(os.path.join(OUT, "predictions", f"{direction}__{set_name}.npz"))
    return d["y"], d["p"], d["ids"], d["groups"]


def roc_figure(direction, set_name, title, path):
    y, p, _, _ = _load(direction, set_name)
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    for j, c in enumerate(CLASSES):
        if y[:, j].sum() == 0 or y[:, j].sum() == len(y):
            continue
        fpr, tpr, _ = roc_curve(y[:, j], p[:, j])
        ax.plot(fpr, tpr, lw=1.8, color=COLORS[c],
                label=f"{c} (AUC {roc_auc_score(y[:, j], p[:, j]):.3f}, n+={int(y[:, j].sum())})")
    ax.plot([0, 1], [0, 1], "k--", lw=1)
    ax.set_xlabel("False positive rate"); ax.set_ylabel("True positive rate")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=7, loc="lower right")
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def reliability_figure(direction, set_name, title, path, bins=12):
    y, p, _, _ = _load(direction, set_name)
    fig, axes = plt.subplots(2, 3, figsize=(9.6, 6.2))
    axes = axes.ravel()
    for j, c in enumerate(CLASSES):
        ax = axes[j]
        rows = reliability(y[:, j], p[:, j], bins=bins)
        xs = [r["mean_pred"] for r in rows]
        ys = [r["frac_pos"] for r in rows]
        ns = [r["n"] for r in rows]
        ax.plot([0, 1], [0, 1], "k--", lw=1)
        ax.scatter(xs, ys, s=[max(6, min(60, n / 20)) for n in ns], color=COLORS[c], zorder=3)
        ax.plot(xs, ys, color=COLORS[c], lw=1, alpha=.6)
        ax.set_title(f"{c}", fontsize=9)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_xlabel("mean predicted", fontsize=7); ax.set_ylabel("observed fraction", fontsize=7)
        ax.tick_params(labelsize=7)
    axes[5].axis("off")
    fig.suptitle(title, fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def per_class_figure(res, path):
    """Grouped bars: per-class AUC in-domain vs cross, both directions."""
    dirs = [("A_PTBXL_to_Chapman", "in-domain PTB-XL", "cross Chapman"),
            ("B_Chapman_to_PTBXL", "in-domain Chapman", "cross PTB-XL")]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0), sharey=True)
    for ax, (d, lab_in, lab_cross) in zip(axes, dirs):
        r = res[d]
        name = DIR_LABELS.get(d, d)
        in_set = r["sets"]["in_domain"]["per_class"]
        cr_set = r["sets"]["cross"]["per_class"]
        x = np.arange(len(CLASSES)); w = 0.38
        a = [in_set[c]["point"]["auc"] for c in CLASSES]
        b = [cr_set[c]["point"]["auc"] for c in CLASSES]
        ae = [[in_set[c]["point"]["auc"] - in_set[c]["ci"]["auc"][0] for c in CLASSES],
              [in_set[c]["ci"]["auc"][1] - in_set[c]["point"]["auc"] for c in CLASSES]]
        be = [[cr_set[c]["point"]["auc"] - cr_set[c]["ci"]["auc"][0] for c in CLASSES],
              [cr_set[c]["ci"]["auc"][1] - cr_set[c]["point"]["auc"] for c in CLASSES]]
        ax.bar(x - w / 2, a, w, yerr=ae, capsize=2, color="#4c72b0", label=lab_in)
        ax.bar(x + w / 2, b, w, yerr=be, capsize=2, color="#dd8452", label=lab_cross)
        for i, c in enumerate(CLASSES):
            ax.text(i + w / 2, 0.44, f"n+={cr_set[c]['point']['n_pos']}", ha="center", va="bottom",
                    fontsize=6.5, rotation=90, color="#7a3b12")
        ax.set_xticks(x); ax.set_xticklabels(CLASSES)
        ax.set_ylim(0.4, 1.0); ax.axhline(0.5, color="grey", lw=.8, ls=":")
        ax.set_title(f"{name}   macro AUC {in_set['macro']['auc']:.3f} \u2192 {cr_set['macro']['auc']:.3f}",
                     fontsize=9)
        ax.legend(fontsize=7)
    axes[0].set_ylabel("ROC AUC (95% CI)")
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def gap_figure(res, path):
    """Macro AUC and macro ECE, in-domain vs cross, both directions."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, metric_key, label in [(axes[0], "auc", "macro ROC AUC"), (axes[1], "ece", "macro ECE (lower is better)")]:
        for i, (d, col) in enumerate([("A_PTBXL_to_Chapman", "#4c72b0"), ("B_Chapman_to_PTBXL", "#dd8452")]):
            r = res[d]
            a = r["sets"]["in_domain"]["per_class"]["macro"][metric_key]
            b = r["sets"]["cross"]["per_class"]["macro"][metric_key]
            ax.plot([0, 1], [a, b], "o-", color=col, lw=2,
                    label=f"{DIR_LABELS.get(d, d)}: {a:.3f} \u2192 {b:.3f}")
        ax.set_xticks([0, 1]); ax.set_xticklabels(["in-domain", "cross-dataset"])
        ax.set_title(label, fontsize=9); ax.legend(fontsize=7)
        ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def calibration_figure(res, path):
    """Macro ECE before/after temperature scaling, in-domain vs cross."""
    labels_, raw, scaled = [], [], []
    for d in ["A_PTBXL_to_Chapman", "B_Chapman_to_PTBXL"]:
        r = res[d]
        for s, nm in [("in_domain", "in-domain"), ("cross", "cross")]:
            labels_.append(f"{DIR_LABELS.get(d, d)}\n{nm}")
            raw.append(r["sets"][s]["per_class"]["macro"]["ece"])
            scaled.append(r["sets"][s]["temperature_scaled"]["macro"]["ece"])
    x = np.arange(len(labels_)); w = 0.38
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.bar(x - w / 2, raw, w, label="raw", color="#8c8c8c")
    ax.bar(x + w / 2, scaled, w, label="temperature scaled (fit on source val)", color="#4c72b0")
    ax.set_xticks(x); ax.set_xticklabels(labels_, fontsize=7)
    ax.set_ylabel("macro ECE"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def waveform_figure(examples, path, fs=100):
    """examples: list of dict(record, dataset, lead_signal(1000,12), title)."""
    n = len(examples)
    fig, axes = plt.subplots(n, 1, figsize=(9, 1.6 * n), sharex=True)
    if n == 1:
        axes = [axes]
    t = np.arange(examples[0]["signal"].shape[0]) / fs
    for ax, ex in zip(axes, examples):
        for k, lead in enumerate(["I", "II", "V1", "V5"]):
            j = ["I", "II", "III", "AVR", "AVL", "AVF", "V1", "V2", "V3", "V4", "V5", "V6"].index(lead)
            ax.plot(t, ex["signal"][:, j] + k * 4, lw=.7, label=lead)
        ax.set_yticks([]); ax.set_title(ex["title"], fontsize=8)
        ax.legend(fontsize=6, ncol=4, loc="upper right")
    axes[-1].set_xlabel("seconds (100 Hz, resampled)")
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)
