#!/bin/bash
# Full pipeline. Set ECG_DATA to the directory holding both unzipped PhysioNet
# datasets and ECG_OUT to where features/results should go.
set -euo pipefail
export ECG_DATA="${ECG_DATA:-./data}"
export ECG_OUT="${ECG_OUT:-$PWD/results}"
export ECG_FIG="${ECG_FIG:-$PWD/figures}"

python3 -m src.extract --dataset ptbxl   --shard-size 2000
python3 -m src.extract --dataset chapman --shard-size 2000
python3 -m src.run_all
python3 -m src.verify
