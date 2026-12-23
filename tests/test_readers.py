"""The hand-written readers must match the reference WFDB implementation."""
import glob
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import preprocess  # noqa: E402
from src.config import PTB_DIR, CHAP_DIR  # noqa: E402


def test_ptbxl_reader_matches_wfdb():
    import wfdb
    paths = sorted(glob.glob(os.path.join(PTB_DIR, "records100", "00000", "*.hea")))[:5]
    assert paths
    for h in paths:
        p = h[:-4]
        sig, hdr = preprocess.read_ptbxl(p)
        ref = wfdb.rdrecord(p).p_signal
        assert sig.shape == ref.shape
        assert np.abs(sig - ref).max() < 1e-5


def test_chapman_reader_matches_wfdb():
    import wfdb
    paths = sorted(glob.glob(os.path.join(CHAP_DIR, "WFDBRecords", "01", "010", "*.hea")))[:5]
    assert paths
    for h in paths:
        p = h[:-4]
        sig, hdr = preprocess.read_chapman(p)
        ref = wfdb.rdrecord(p).p_signal
        assert sig.shape == ref.shape
        assert np.abs(sig - ref).max() < 1e-5


def test_fixed_length_and_normalisation():
    rng = np.random.default_rng(0)
    for fs in (100, 500):
        sig = rng.normal(size=(10 * fs, 12)).astype(np.float32)
        z, x_mv, flags = preprocess.to_common(sig, fs)
        assert x_mv.shape == z.shape
        assert z.shape == (1000, 12)
        assert np.allclose(z.mean(axis=0), 0, atol=1e-5)
        assert np.allclose(z.std(axis=0), 1, atol=1e-3)
    short = rng.normal(size=(300, 12)).astype(np.float32)
    z, x_mv, flags = preprocess.to_common(short, 100)
    assert z.shape == (1000, 12) and flags["padded"] == 1


def test_amplitude_features_are_rate_invariant():
    """std_raw / ptp_raw must not depend on the sampling rate of the cohort.

    The 500 Hz signal is built by band-limited upsampling of the 100 Hz one, so
    both paths see the same content and only the resampling step differs.
    """
    from scipy.signal import resample_poly
    from src import features
    rng = np.random.default_rng(1)
    t = np.arange(1000) / 100.0
    sig100 = (np.sin(2 * np.pi * 1.2 * t)[:, None] + 0.3 * np.sin(2 * np.pi * 12 * t)[:, None]
              + 0.02 * rng.normal(size=(len(t), 12))).astype(np.float32)
    sig500 = resample_poly(sig100, 5, 1, axis=0).astype(np.float32)
    f100 = features.extract(*preprocess.to_common(sig100, 100)[:2])
    f500 = features.extract(*preprocess.to_common(sig500, 500)[:2])
    names = features.feature_names()
    for tag in ("std_raw", "ptp_raw"):
        a = np.array([f500[i] for i, n in enumerate(names) if n.endswith(tag)])
        b = np.array([f100[i] for i, n in enumerate(names) if n.endswith(tag)])
        assert np.allclose(a, b, rtol=0.02, atol=2e-3), f"{tag}: {np.abs(a-b).max()}"


if __name__ == "__main__":
    test_ptbxl_reader_matches_wfdb()
    test_chapman_reader_matches_wfdb()
    test_fixed_length_and_normalisation()
    test_amplitude_features_are_rate_invariant()
    print("all reader tests passed")
