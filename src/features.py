"""Hand-crafted, interpretable per-lead descriptors.

24 numbers per lead x 12 leads = 288 features. Every feature is a plain
morphology/spectrum statistic, so a linear model on top of them can be read
back as "this lead, this property pushes towards this class".
"""
import numpy as np
from .config import FS

BANDS = [(0.5, 4.0, "pow_0.5_4"), (4.0, 8.0, "pow_4_8"),
         (8.0, 15.0, "pow_8_15"), (15.0, 40.0, "pow_15_40")]


def feature_names():
    base = ["std_raw", "ptp_raw", "min", "max", "skew", "kurt", "iqr", "rms",
            "zero_cross", "absdiff_mean", "absdiff_max", "absdiff_p95",
            "hjorth_mob", "hjorth_comp"] + [b[2] for b in BANDS] + \
           ["spec_entropy", "spec_centroid", "spec_edge95", "ac1", "frac_gt3sd", "frac_steep"]
    return [f"{lead}__{f}" for lead in "I II III AVR AVL AVF V1 V2 V3 V4 V5 V6".split() for f in base]


def _lead(x, raw):
    n = len(x)
    d = np.diff(x)
    ad = np.abs(d)
    out = [raw.std(), raw.max() - raw.min(), x.min(), x.max()]
    sd = x.std()
    if sd > 0:
        out += [float(np.mean(((x - x.mean()) / sd) ** 3)), float(np.mean(((x - x.mean()) / sd) ** 4) - 3)]
    else:
        out += [0.0, 0.0]
    q75, q25 = np.percentile(x, [75, 25])
    out += [q75 - q25, float(np.sqrt(np.mean(x ** 2))),
            float(np.mean(np.diff(np.signbit(x).astype(np.int8)) != 0)),
            float(ad.mean()), float(ad.max()), float(np.percentile(ad, 95))]
    var = x.var()
    mob = float(np.sqrt((d ** 2).mean() / var)) if var > 0 else 0.0
    dm = (d ** 2).mean()
    comp = float(np.sqrt((np.diff(d) ** 2).mean() / dm)) if dm > 0 else 0.0
    out += [mob, comp]
    psd = np.abs(np.fft.rfft(x)) ** 2
    freqs = np.fft.rfftfreq(n, 1.0 / FS)
    tot = psd.sum() + 1e-12
    for lo, hi, _ in BANDS:
        out.append(float(psd[(freqs >= lo) & (freqs < hi)].sum() / tot))
    p = psd / tot
    out.append(float(-(p * np.log(p + 1e-12)).sum() / np.log(len(p))))
    out.append(float((freqs * psd).sum() / tot))
    csum = np.cumsum(psd) / tot
    out.append(float(freqs[min(np.searchsorted(csum, 0.95), len(freqs) - 1)]))
    out.append(float(np.corrcoef(x[:-1], x[1:])[0, 1]) if sd > 0 else 0.0)
    out.append(float(np.mean(np.abs(x) > 3)))
    thr = np.percentile(ad, 95)
    out.append(float(np.mean(ad >= thr)))
    return out


def extract(z, raw):
    """z: (N,12) per-lead z-score, raw: (N,12) mV on the common grid.

    `raw` must be the resampled/cropped window *before* the z-score (see
    preprocess.to_common); passing the native-rate signal would make std_raw and
    ptp_raw depend on the sampling rate of the cohort.
    """
    feats = []
    for j in range(z.shape[1]):
        feats.extend(_lead(z[:, j], raw[:, j]))
    return np.asarray(feats, dtype=np.float32)
