# Reproducing the field measurement identity study

The study reuses the exact [2017–24 USGS archive](../bay_channel_surveys_20261229/reproduce.md). The original response files and request receipts are held separately. See the prior registry and [USGS credit guidance](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits). No new network retrieval is necessary. A fresh response may differ from the study vintage.

## Verify the record without external data

From this directory using a recent Python interpreter with assertions enabled, run the following command.

```sh
python -B verify_identity.py public
```

This checks the public file inventory, pre-comparison hashes and both score checkpoints. Use the original LF bytes throughout. The repository supplies the separate integrity reference for receipts.json itself.

## Replay the numerical comparisons

Use a disposable copy with networking disabled. The generators write output files into the working study directory. Keep the published ledger and pre.json, chosen.json and evaluated.json unchanged. The three lock creation commands are deliberately absent below. The original pre-comparison hashes include the descriptive diagnostics, which used the same previously examined dates.

1. Use the matching 2.1.3 tree with the earlier channel survey and compound flume study directories. Set ROOT to the tree root, SCR to an isolated directory with the original 35 response and 35 receipt files restored from the earlier survey input archive, and PYTHONPATH to the original native fdmr_py extension and package dependencies. See pre.json for source hashes and receipts.json for input hashes and software versions. Python 3.13.5, NumPy 2.5.5 and SciPy 1.18.1 on Linux were used.
2. Copy this full study directory to ROOT/tools/validation/bay_survey_identity_20261229_scratch. Run the following from that scratch copy with a single numerical thread.

```sh
set -eu
export ROOT SCR
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD:$ROOT/python:$ROOT/tools/validation/bay_channel_surveys_20261229:$ROOT/tools/validation/bay_compound_flume_20261229:$PYTHONPATH"
python -B verify_identity.py input
python -B id_sources.py
python -B id_keys.py
python -B id_closure.py
python -B id_storage.py
python -B id_location.py
python -B id_residual.py
python -B id_smoke.py
python -B id_lock.py check
python -B id_compare.py development
python -B id_lock.py selected
python -B id_compare.py later
python -B id_lock.py complete
python -B id_signed.py
python -B id_pairs.py
python -B id_intervals.py
python -B verify_identity.py all
```

The input check verifies the separate archive and the direct dependencies. The final check also compares software versions and the native extension digest. Different numerical libraries can change floating point results. Report differences and retain the original ledger.
