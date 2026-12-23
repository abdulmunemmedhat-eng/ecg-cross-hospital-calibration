"""Central configuration: paths, sampling, leads, classes, seeds.

Data root is configurable with ECG_DATA so the pipeline can run against any
copy of the two PhysioNet datasets. Nothing here downloads data.
"""
import os

DATA = os.environ.get("ECG_DATA", "data")
PTB_DIR = os.path.join(DATA, "ptb-xl-a-large-publicly-available-electrocardiography-dataset-1.0.3")
CHAP_DIR = os.path.join(DATA, "a-large-scale-12-lead-electrocardiogram-database-for-arrhythmia-study-1.0.0")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("ECG_OUT", os.path.join(REPO, "results"))
FIG = os.environ.get("ECG_FIG", os.path.join(REPO, "figures"))

FS = 100                 # common sampling rate (Hz); PTB-XL records100 native, Chapman decimated 500 -> 100
N_SAMPLES = 1000         # fixed window length = 10 s at 100 Hz
LEADS = ["I", "II", "III", "AVR", "AVL", "AVF", "V1", "V2", "V3", "V4", "V5", "V6"]
CLASSES = ["NORM", "MI", "STTC", "CD", "HYP"]
SEED = 42
N_BOOT = 500

for d in (OUT, FIG, os.path.join(OUT, "tables"), os.path.join(OUT, "predictions"), os.path.join(OUT, "features")):
    os.makedirs(d, exist_ok=True)
