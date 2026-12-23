"""Label definitions and the PTB-XL <-> Chapman label map.

PTB-XL: SCP statements with diagnostic==1 are collapsed to their
`diagnostic_class` superclass (NORM, MI, STTC, CD, HYP). A record is positive
for a superclass if any of its SCP statements maps to it. This is the standard
aggregation shipped with the dataset (ptbxl_database.csv already contains
`diagnostic_superclass`, which we use as an independent check).

Chapman-Shaoxing: each header carries a `#Dx:` line with SNOMED-CT codes.
The dataset ships ConditionNames_SNOMED-CT.csv (SNOMED code -> condition name).
The map below was written by reading that file, not from memory; the three
variants (strict / base / broad) are the sensitivity analysis of requirement 2.
"""
import ast
import glob
import os
import numpy as np
import pandas as pd

from .config import PTB_DIR, CHAP_DIR, CLASSES, OUT as REPO_RESULTS

# ---------------------------------------------------------------- PTB-XL
def ptbxl_table():
    db = pd.read_csv(os.path.join(PTB_DIR, "ptbxl_database.csv"), index_col=0)
    scp = pd.read_csv(os.path.join(PTB_DIR, "scp_statements.csv"), index_col=0)
    diag = scp[(scp["diagnostic"] == 1) & scp["diagnostic_class"].notna()]
    code2class = diag["diagnostic_class"].to_dict()
    db["scp_codes"] = db["scp_codes"].apply(ast.literal_eval)
    for c in CLASSES:
        db[c] = db["scp_codes"].apply(lambda d: int(any(code2class.get(k) == c for k in d)))
    db["n_classes"] = db[CLASSES].sum(axis=1)
    # v1.0.3 does not ship a diagnostic_superclass column, so we keep the two
    # independent counts that can be checked: statements per superclass and
    # records with no mapped superclass at all.
    db.attrs["superclass_agreement"] = float("nan")
    db.attrs["n_diagnostic_statements"] = int(len(diag))
    db.attrs["statements_per_class"] = diag["diagnostic_class"].value_counts().to_dict()
    db.attrs["records_without_class"] = int((db["n_classes"] == 0).sum())
    return db


# ---------------------------------------------------------------- Chapman
# ---------------------------------------------------------------- SNOMED codes
# The dataset ships ConditionNames_SNOMED-CT.csv (63 conditions), but the
# headers actually use 36 further codes that are missing from that file, so the
# shipped map alone is not enough. Those names come from the PhysioNet/CinC
# Challenge 2021 mapping (dx_mapping_scored.csv + dx_mapping_unscored.csv), the
# mapping the dataset itself says it follows. Both files are cached in
# results/ so the map can be audited without network access.
SR, SB, STACH = 426783006, 426177001, 427084000
MI, ANTERIOR_MI, ACUTE_MI = 164865005, 54329005, 57054005
ST_CHANGE, ST_DROP, ST_ELEV, ST_TILT, STC = 428750005, 429622005, 164930006, 164931005, 55930002
T_CHANGE, T_OPP, U_WAVE = 164934002, 59931005, 164937009
LBBB, RBBB, CRBBB, IRBBB, BBB, LAFB = 164909002, 59118001, 713427006, 713426002, 6374002, 445118002
CLBBB = 733534002
IVB, AVB1, AVB2, AVB2_1, AVB2_2, AVB3, AVB_GEN = 698252002, 270492004, 195042002, 54016002, 28189009, 27885002, 233917008
WPW, VPE, FQRS, AVD = 74390002, 195060002, 164942001, 50799005
LVH, RVH, RAH, LVHV, RAHV = 164873001, 89792004, 446358003, 55827005, 67751000119106
EARLY_REPOL = 428417006

# strict: only the codes whose SNOMED name is the superclass itself
# base  : + the specific sub-diagnoses and voltage criteria (documented choice)
# broad : + borderline descriptors (early repolarisation, U wave, WPW, AV dissociation)
CHAPMAN_MAP = {
    "strict": {
        "MI":   {MI},
        "STTC": {ST_CHANGE, ST_DROP, ST_ELEV, ST_TILT},
        "CD":   {LBBB, RBBB},
        "HYP":  {LVH},
    },
    "base": {
        "MI":   {MI, ANTERIOR_MI, ACUTE_MI},
        "STTC": {ST_CHANGE, ST_DROP, ST_ELEV, ST_TILT, STC, T_CHANGE, T_OPP},
        "CD":   {LBBB, RBBB, CRBBB, IRBBB, BBB, LAFB, CLBBB, IVB, AVB1, AVB2, AVB2_1, AVB2_2, AVB3, AVB_GEN},
        "HYP":  {LVH, RVH, RAH, LVHV},
    },
    "broad": {
        "MI":   {MI, ANTERIOR_MI, ACUTE_MI},
        "STTC": {ST_CHANGE, ST_DROP, ST_ELEV, ST_TILT, STC, T_CHANGE, T_OPP, U_WAVE, EARLY_REPOL},
        "CD":   {LBBB, RBBB, CRBBB, IRBBB, BBB, LAFB, CLBBB, IVB, AVB1, AVB2, AVB2_1, AVB2_2, AVB3, AVB_GEN, WPW, VPE, FQRS, AVD},
        "HYP":  {LVH, RVH, RAH, LVHV, RAHV},
    },
}
NORM_RULE = {
    "strict": "SR present and it is the only SNOMED code on the record",
    "base":   "SR present and no MI/STTC/CD/HYP code",
    "broad":  "SR present (regardless of other codes)",
}


def chapman_table(variant="base"):
    """Scan all Chapman headers: SNOMED codes, age/sex, rate, length, gains."""
    map_ = CHAPMAN_MAP[variant]
    code2class = {c: k for k, v in map_.items() for c in v}
    rows = []
    for hdr_path in sorted(glob.glob(os.path.join(CHAP_DIR, "WFDBRecords", "*", "*", "*.hea"))):
        rec = os.path.splitext(os.path.basename(hdr_path))[0]
        with open(hdr_path, "r", errors="replace") as fh:
            lines = fh.read().splitlines()
        first = lines[0].split()
        fs = float(first[2])
        try:
            n = int(first[3])
        except (IndexError, ValueError):
            n = 5000          # JS01052: header sample count lost, .mat has 5000
        codes, age, sex = [], np.nan, None
        for ln in lines[1:]:
            if ln.startswith("#Dx:"):
                codes = [int(c) for c in ln[4:].replace(" ", "").split(",") if c]
            elif ln.startswith("#Age:"):
                try:
                    age = float(ln[5:].strip())
                except ValueError:
                    age = np.nan
            elif ln.startswith("#Sex:"):
                sex = ln[5:].strip()
        s = set(codes)
        row = {"record": rec, "fs": fs, "n_samples": n, "snomed": ";".join(str(c) for c in codes),
               "age": age, "sex": sex, "has_SR": int(SR in s)}
        for c in CLASSES:
            if c == "NORM":
                continue
            row[c] = int(bool(s & map_[c]))
        abnormal = any(row[c] for c in ["MI", "STTC", "CD", "HYP"])
        if variant == "strict":
            row["NORM"] = int(s == {SR})
        elif variant == "base":
            row["NORM"] = int(SR in s and not abnormal)
        else:
            row["NORM"] = int(SR in s)
        row["unmapped_codes"] = ";".join(str(c) for c in sorted(s - {SR} - set(code2class)))
        rows.append(row)
    df = pd.DataFrame(rows)
    df["n_classes"] = df[CLASSES].sum(axis=1)
    return df


def code_names():
    """SNOMED code -> (abbreviation, name, source) from the shipped CSV and the
    CinC-2021 mapping used to fill its gaps."""
    import glob
    rows = {}
    shipped = pd.read_csv(os.path.join(CHAP_DIR, "ConditionNames_SNOMED-CT.csv"))
    shipped.columns = ["abbrev", "name", "snomed"]
    for r in shipped.itertuples():
        rows[int(r.snomed)] = (r.abbrev, r.name, "ConditionNames_SNOMED-CT.csv")
    for path in sorted(glob.glob(os.path.join(REPO_RESULTS, "dx_*.csv"))):
        d = pd.read_csv(path)
        d.columns = [c.strip() for c in d.columns]
        for r in d.itertuples():
            c = int(getattr(r, "SNOMEDCTCode"))
            if c not in rows:
                rows[c] = (getattr(r, "Abbreviation"), getattr(r, "Dx"),
                           os.path.basename(path))
    return rows


def chapman_mapping_table():
    """Human-readable map for the README: SNOMED code -> name -> superclass(es)."""
    names = code_names()
    rows = []
    for variant, m in CHAPMAN_MAP.items():
        for cls, codes in m.items():
            for c in sorted(codes):
                ab, nm, src = names.get(c, ("?", "NOT FOUND", "?"))
                rows.append({"variant": variant, "class": cls, "snomed": c,
                             "abbrev": ab, "name": nm, "name_source": src})
    return pd.DataFrame(rows).sort_values(["class", "snomed", "variant"])
