"""Stream both corpora once and cache the 288-dim feature matrix.

Resumable: features are written in shards of --shard-size records; existing
shards are skipped, so the job can be restarted at any point.
"""
import argparse
import glob
import json
import os
import sys
import time
import numpy as np
import pandas as pd

from .config import PTB_DIR, CHAP_DIR, OUT, FS
from . import labels, preprocess, features


def ptbxl_index():
    db = labels.ptbxl_table()
    paths = [os.path.join(PTB_DIR, p) for p in db["filename_lr"]]
    return db.index.values.astype(str), paths, db


def chapman_index():
    paths = sorted(os.path.splitext(p)[0] for p in
                   glob.glob(os.path.join(CHAP_DIR, "WFDBRecords", "*", "*", "*.hea")))
    return np.array([os.path.basename(p) for p in paths]), paths, None


def rebuild_flags(dataset):
    """Recompute the preprocessing ledger from the shards and the headers.

    The ledger has to describe what actually happened to the records that made it
    into the feature matrix, so it is derived from the shard ids (which records
    were kept) and the WFDB headers (their native rate and length), not from a
    counter that a resumed run can double count.
    """
    from .config import FS, N_SAMPLES
    feat_dir = os.path.join(OUT, "features")
    ids = set()
    for f in sorted(glob.glob(os.path.join(feat_dir, f"{dataset}_*.npz"))):
        ids |= set(np.load(f)["ids"].tolist())
    if dataset == "ptbxl":
        _, paths, _ = ptbxl_index()
    else:
        _, paths, _ = chapman_index()
    flags = {"n_records": len(paths), "n_extracted": len(ids), "resampled": 0,
             "padded": 0, "cropped": 0, "short": 0, "bad_leads": 0,
             "errors": len(paths) - len(ids)}
    for p in paths:
        if os.path.basename(p) not in ids:
            continue
        hdr = preprocess.read_header(p + ".hea")
        n = hdr["n_samples"]
        if n is None:                      # JS01052: sample count lost in the header
            from scipy.io import loadmat
            n = int(loadmat(p + ".mat")["val"].shape[1])
        if abs(hdr["fs"] - FS) > 1e-6:
            flags["resampled"] += 1
            n = int(round(n * FS / hdr["fs"]))
        if n < N_SAMPLES:
            flags["short"] += 1
            flags["padded"] += 1
        elif n > N_SAMPLES:
            flags["cropped"] += 1
    with open(os.path.join(OUT, f"extract_flags_{dataset}.json"), "w") as fh:
        json.dump(flags, fh, indent=2)
    return flags


def run(dataset, shard_size=1000):
    feat_dir = os.path.join(OUT, "features")
    if dataset == "ptbxl":
        ids, paths, _ = ptbxl_index()
        reader = preprocess.read_ptbxl
    else:
        ids, paths, _ = chapman_index()
        reader = preprocess.read_chapman
    n = len(paths)
    flags_total = {"resampled": 0, "padded": 0, "cropped": 0, "short": 0, "bad_leads": 0, "errors": 0}
    t_start = t0 = time.time()
    for s0 in range(0, n, shard_size):
        s1 = min(s0 + shard_size, n)
        shard = os.path.join(feat_dir, f"{dataset}_{s0:06d}_{s1:06d}.npz")
        if os.path.exists(shard):
            continue
        X, kept = [], []
        shard_flags = {k: 0 for k in flags_total}
        for i in range(s0, s1):
            try:
                sig, hdr = reader(paths[i])
                sig, missing = preprocess.canonical_order(sig, hdr["leads"])
                if sig is None:
                    flags_total["bad_leads"] += 1
                    continue
                z, x_mv, fl = preprocess.to_common(sig, hdr["fs"])
                for k, v in fl.items():
                    flags_total[k] += v
                    shard_flags[k] += v
                X.append(features.extract(z, x_mv))
                kept.append(ids[i])
            except Exception as e:                      # noqa: BLE001 - log and continue
                flags_total["errors"] += 1
                if flags_total["errors"] <= 5:
                    print(f"ERROR {paths[i]}: {e}", file=sys.stderr, flush=True)
        np.savez_compressed(shard, X=np.vstack(X), ids=np.array(kept),
                            flags=np.array(json.dumps(shard_flags)))
        t1 = time.time()
        print(f"{dataset} shard {s0}-{s1} done, {t1-t0:.1f}s for this shard "
              f"({(s1-s0)/max(t1-t0,1e-9):.1f} rec/s), {t1-t_start:.0f}s total", flush=True)
        t0 = t1
    total = rebuild_flags(dataset)
    print("DONE", dataset, total, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=["ptbxl", "chapman"])
    ap.add_argument("--shard-size", type=int, default=1000)
    a = ap.parse_args()
    run(a.dataset, a.shard_size)
