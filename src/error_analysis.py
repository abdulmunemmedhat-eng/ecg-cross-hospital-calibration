"""Error analysis: per-class behaviour at a 0.5 threshold and confident mistakes."""
import glob
import os
import numpy as np
import pandas as pd

from .config import OUT, CHAP_DIR, PTB_DIR, CLASSES


def per_class_threshold(y, p, classes, thr=0.5):
    rows = []
    for j, c in enumerate(classes):
        yj, pj = y[:, j].astype(bool), p[:, j] >= thr
        tp = int((yj & pj).sum()); fn = int((yj & ~pj).sum())
        fp = int((~yj & pj).sum()); tn = int((~yj & ~pj).sum())
        rows.append({"class": c, "n": int(len(yj)), "n_pos": int(yj.sum()),
                     "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                     "sensitivity": tp / max(tp + fn, 1),
                     "specificity": tn / max(tn + fp, 1),
                     "ppv": tp / max(tp + fp, 1)})
    return pd.DataFrame(rows)


def confident_errors(y, p, ids, classes, top=12):
    rows = []
    for i in range(len(y)):
        j = int(np.argmax(p[i]))
        if y[i, j] == 0 and p[i, j] >= 0.5:
            rows.append({"record": str(ids[i]), "predicted": classes[j],
                         "p_predicted": float(p[i, j]),
                         "true_classes": ";".join(c for k, c in enumerate(classes) if y[i, k]) or "(none of the five)",
                         "p_true_max": float(max([p[i, k] for k in range(len(classes)) if y[i, k]] or [0.0]))})
    df = pd.DataFrame(rows)
    if len(df):
        df = df.sort_values("p_predicted", ascending=False)
    return df.head(top)


def load_signal(dataset, record, fs_out=100):
    from . import preprocess
    if dataset == "ptbxl":
        db = pd.read_csv(os.path.join(PTB_DIR, "ptbxl_database.csv"), index_col=0)
        rel = db.loc[int(record), "filename_lr"]
        sig, hdr = preprocess.read_ptbxl(os.path.join(PTB_DIR, rel))
    else:
        hits = glob.glob(os.path.join(CHAP_DIR, "WFDBRecords", "*", "*", f"{record}.hea"))
        if not hits:
            return None
        sig, hdr = preprocess.read_chapman(hits[0][:-4])
    sig, _ = preprocess.canonical_order(sig, hdr["leads"])
    z, _, _ = preprocess.to_common(sig, hdr["fs"])
    return z
