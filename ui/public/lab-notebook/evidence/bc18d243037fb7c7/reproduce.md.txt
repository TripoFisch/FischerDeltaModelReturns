# Reproducing the planform alternatives

Use the original LF file bytes with assertions enabled. From this directory, a recent Python interpreter can verify the public inventory and the three timing checkpoints.

```sh
python -B verify_axis.py public
```

The repository provides a separate integrity reference for receipts.json. Public checks do not recover the source measurements or photographs. The [earlier imagery guide](../bay_survey_aerial_20261229/reproduce.md) describes the two separate input archives. The [station identity study](../bay_survey_identity_20261229/README.md) preserves the field data interpretation. Both archives remain outside the repository.

## Numerical replay

Use a complete matching copy of Sturgeon 2.1.3 including the compound flume, channel survey, field identity and aerial studies. Set ROOT to that copy and SCR to a separate directory containing the 160 restored files. Set PYTHONPATH to include the matching native fdmr_py extension and installed packages. Use a Linux environment with Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0, Rasterio 1.5.2 and affine 3.0.1. Keep networking disabled. No new data requests are needed.

Use an isolated writable copy of this study at ROOT/tools/validation/bay_river_axis_20261229_scratch. Preserve pre.json, chosen.json, evaluated.json and receipts.json from the published run. Run the following commands in that copy.

```sh
set -eu
export ROOT SCR
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD:$ROOT/python:$ROOT/tools/validation/bay_survey_aerial_20261229:$ROOT/tools/validation/bay_survey_identity_20261229:$ROOT/tools/validation/bay_channel_surveys_20261229:$ROOT/tools/validation/bay_compound_flume_20261229:$PYTHONPATH"
python -B verify_axis.py input
python -B ax_sources.py
python -B ax_lock.py check
python -B ax_valid.py
python -B ax_score.py 2020
python -B ax_lock.py selected
python -B ax_score.py 2022
python -B ax_lock.py complete
python -B ax_match.py
python -B ax_time.py
python -B ax_width.py
python -B ax_physics.py
python -B verify_axis.py all
```

The first check verifies the public files and the separate archive and dependency hashes. The last check includes software and the native extension digest. A different numerical library or CPU can change floating-point bytes. Report any discrepancy without altering the original ledger.
