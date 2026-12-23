#!/bin/bash
# Both datasets are open access (CC BY 4.0) and need no account.
set -euo pipefail
DEST="${1:-./data}"
mkdir -p "$DEST" && cd "$DEST"
curl -L -o ptbxl.zip   "https://physionet.org/content/ptb-xl/get-zip/1.0.3/"
curl -L -o chapman.zip "https://physionet.org/content/ecg-arrhythmia/get-zip/1.0.0/"
unzip -q -o ptbxl.zip
unzip -q -o chapman.zip
# SNOMED names missing from the shipped Chapman mapping file (see README section 4)
mkdir -p ../cinc && cd ../cinc
curl -sL -o dx_scored.csv   "https://raw.githubusercontent.com/physionetchallenges/evaluation-2021/main/dx_mapping_scored.csv"
curl -sL -o dx_unscored.csv "https://raw.githubusercontent.com/physionetchallenges/evaluation-2021/main/dx_mapping_unscored.csv"
