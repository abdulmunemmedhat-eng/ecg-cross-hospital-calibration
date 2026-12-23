"""Loading and preprocessing for PTB-XL (100 Hz) and Chapman-Shaoxing (500 Hz).

Two readers are implemented by hand so that the whole corpus can be streamed on a
1-CPU / 1-GB machine without a heavyweight dependency:

* PTB-XL records100: WFDB format 16 (little-endian int16, frame-interleaved,
  physical = (raw - baseline) / gain, gain 1000 ADC/mV in these headers).
* Chapman-Shaoxing: MATLAB v5 file, key "val", int16 matrix (leads x samples),
  gain 1000 ADC/mV, 500 Hz.

`wfdb` is only used by tests/test_readers.py to cross-check the hand-written
readers against the reference implementation on a handful of records.

Preprocessing contract (identical for both cohorts, see README section 3):
  1. canonical 12-lead order  I II III AVR AVL AVF V1..V6
  2. resample to 100 Hz (polyphase, anti-aliased) when the native rate is 500 Hz
  3. fixed window of N_SAMPLES = 1000 (10 s): centre crop if longer,
     symmetric zero padding if shorter
  4. per-lead z-score over the window, then clip to +-10 SD
  5. amplitude features are taken from the *common-grid* signal, i.e. after
     step 2/3 and before step 4 (same sampling rate, same window, same units in
     mV for both cohorts). Taking them from the native-rate signal would compare
     a 500 Hz window with a 100 Hz window, which is not the same measurement.
"""
import os
import numpy as np
from scipy.signal import resample_poly

from .config import FS, N_SAMPLES, LEADS


def read_header(path):
    """Minimal WFDB header parser -> dict(n_sig, fs, n_samples, gains, leads, comments)."""
    with open(path, "r", errors="replace") as fh:
        lines = [ln.rstrip("\n") for ln in fh]
    first = lines[0].split()
    repaired = False
    try:
        n_sig, fs, n_samples = int(first[1]), float(first[2]), int(first[3])
    except (IndexError, ValueError):
        # 1 of the 10,247 Chapman headers (JS01052) lost its sample-count token
        # and merged the first signal line into the record line. Repair it:
        # n_samples is taken from the .mat payload by the reader.
        n_sig, fs, n_samples, repaired = int(first[1]), float(first[2]), None, True
    gains, leads = [], []
    if repaired:
        # header is unusable beyond the first three fields; the payload and the
        # remaining records in this corpus use gain 1000 ADC/mV and the standard
        # 12-lead order, so we fall back to that.
        return dict(n_sig=n_sig, fs=fs, n_samples=None, gains=[1000.0] * n_sig,
                    leads=list(LEADS), comments=[], repaired=True)
    for ln in lines[1:1 + n_sig]:
        parts = ln.split()
        gain_field = parts[2]                       # e.g. 1000.0(0)/mV
        gains.append(float(gain_field.split("(")[0].split("/")[0]))
        leads.append(parts[-1])
    comments = [ln[1:].strip() for ln in lines[1 + n_sig:] if ln.startswith("#")]
    return dict(n_sig=n_sig, fs=fs, n_samples=n_samples, gains=gains,
                leads=leads, comments=comments, repaired=repaired)


def read_ptbxl(record_path):
    """record_path: path without extension (e.g. .../records100/00000/00001_lr)."""
    hdr = read_header(record_path + ".hea")
    n = hdr["n_samples"] or 0
    raw = np.fromfile(record_path + ".dat", dtype="<i2")
    raw = raw[: n * hdr["n_sig"]].reshape(n, hdr["n_sig"])
    sig = raw.astype(np.float32) / np.asarray(hdr["gains"], dtype=np.float32)
    return sig, hdr


def read_chapman(record_path):
    """record_path: path without extension. Uses scipy.io.loadmat (MAT v5)."""
    from scipy.io import loadmat
    hdr = read_header(record_path + ".hea")
    mat = loadmat(record_path + ".mat")
    x = mat["val"]                                   # (12, n_samples) int16
    if hdr["n_samples"] is None:
        hdr["n_samples"] = int(x.shape[1])
        hdr["gains"] = [1000.0] * hdr["n_sig"]
    sig = x.T.astype(np.float32) / np.asarray(hdr["gains"], dtype=np.float32)
    return sig, hdr


def canonical_order(sig, header_leads):
    """Reorder channels to LEADS; returns (sig, missing_leads)."""
    upper = [l.upper().replace("AVR", "AVR") for l in header_leads]
    idx = []
    for want in LEADS:
        w = want.upper()
        if w not in upper:
            return None, [want]
        idx.append(upper.index(w))
    return sig[:, idx], []


def to_common(sig, fs_in):
    """Resample to FS, crop/pad to N_SAMPLES, z-score per lead.

    Returns (z, x_mv, flags) where z is the per-lead z-score used by the model
    and x_mv is the same window on the common grid, in mV, before normalisation
    (the signal the amplitude features are measured on).
    """
    flags = {"resampled": 0, "padded": 0, "cropped": 0, "short": 0}
    if abs(fs_in - FS) > 1e-6:
        up, down = FS, int(round(fs_in))
        g = np.gcd(up, down)
        sig = resample_poly(sig, up // g, down // g, axis=0)
        flags["resampled"] = 1
    n = sig.shape[0]
    if n < N_SAMPLES:
        flags["short"] = 1
        flags["padded"] = 1
        pad = N_SAMPLES - n
        left = pad // 2
        sig = np.pad(sig, ((left, pad - left), (0, 0)), mode="constant")
    elif n > N_SAMPLES:
        flags["cropped"] = 1
        start = (n - N_SAMPLES) // 2
        sig = sig[start:start + N_SAMPLES]
    sig = np.nan_to_num(sig, nan=0.0, posinf=0.0, neginf=0.0)
    mu = sig.mean(axis=0, keepdims=True)
    sd = sig.std(axis=0, keepdims=True)
    sd[sd < 1e-6] = 1.0
    z = np.clip((sig - mu) / sd, -10.0, 10.0)
    return z.astype(np.float32), sig.astype(np.float32), flags
