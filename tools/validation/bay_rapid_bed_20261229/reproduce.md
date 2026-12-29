# Verify the obstacle-flow comparison

Run `python -B verify_rapids.py public` here with Python's standard library and LF files. It checks every study file against the [receipt](receipts.json). The original [calibration lock](prior.json) predates the first comparison scores. Do not regenerate either ledger to resolve a failure.

The article is [Chen et al. (2025)](https://doi.org/10.1029/2024WR039242). The versioned [Zenodo data](https://doi.org/10.5281/zenodo.13980276) record credits Xingyu Chen and colleagues. Its metadata reports Apache 2.0. The workbook is unchanged and kept in the separate research archive. Verify the published MD5 and the local SHA256 in [the source receipt](sources.json). The study files report methods and aggregated results only.

For a full offline replay use a disposable copy of the matching source tree with the native Python extension on the module path. The reference environment used CPython 3.13.5, NumPy 2.5.5, SciPy 1.18.1, openpyxl 3.1.5 and requests 2.34.2. The native module digest is in the receipt. Unpack the four listed regular files in `rapid-bed-inputs-20261229.tar.gz` into an empty scratch directory. The original metadata and observed retrieval times are necessary for byte checks. A new public acquisition can reproduce workbook content but will have different network timestamps.

Set `ROOT` to the source root and `SCR` to that scratch directory. Use the study copy in the disposable workspace, keep network access disabled and run the commands below. The replay regenerates the same diagnostics and checks the original ledgers. Do not run the generators in an archival copy.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$ROOT/python:${PYTHONPATH:-}"
cd "$ROOT/tools/validation/bay_rapid_bed_20261229"
python -B verify_rapids.py all
python -B rp_sources.py info
python -B rp_data.py
python -B rp_shear.py
python -B rp_constants.py
python -B rp_physics.py
python -B rp_lock.py check
python -B rp_scores.py
python -B rp_one.py
python -B rp_bootstrap.py
python -B rp_lock.py check
python -B rp_sills.py
python -B rp_powers.py
python -B rp_transects.py
python -B verify_rapids.py all
```

The exact verification includes software binary checks. A locally rebuilt extension may differ. Use `python -B verify_rapids.py input` to check inputs and source files separately. A discrepancy is a reason to investigate. It is never evidence for changing a study choice.
