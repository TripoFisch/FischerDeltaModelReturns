# Reproducing the river geometry experiment

This is research on a bounded 2017–24 field archive. Keep the public evidence read-only. The generators can write result files. Use a disposable copy of the entire study directory and a separate directory containing the exact original input files for numerical replay.

## Verify the published study

Run from this directory using a recent Python interpreter with assertions enabled.

```sh
python -B verify_surveys.py public
```

This verifies the public file inventory, original preflight hashes, the two chronological score checkpoints and associated files without requiring the survey cache, the model, network access or a compiled extension. The ledger itself can be checked against the repository. Use the LF checkout or original LF file bytes for raw byte checksums.

The original 2017–24 [USGS channel measurements](https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements) responses and one receipt per request are retained separately. [USGS credit guidance](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits) applies. See registry.json for request URLs and sources.json for returned status and body hashes. A new service response may differ due to corrections, serialization or service changes. It cannot silently replace the archived bytes. There is no acquisition phase in an offline replay. The original acquisition code is additionally limited to its research window and a hard request cap. This study uses public agency data without a key.

## Numerical replay

Use the matching 2.1.3 source, Python package dependencies, original native fdmr_py extension and both earlier study directories named in the experiment records. See receipts.json for versions and hashes and pre.json for direct code dependencies. Use Linux with a single numerical thread and the current temporary environment outside the public source tree. Preserve the archived pre.json, chosen.json and evaluated.json. The lock creation commands are intentionally absent from replay.

1. Set ROOT to a copy of the matching repository, SCR to the directory holding the restored .receipt and .bin files from the separate input archive, and PYTHONPATH to include the matching native extension and Python dependencies before these additions. Set TMPDIR to a separate writable temporary location if necessary. Use the exact input and dependency checks with `python -B verify_surveys.py input`. Python 3.13.5, NumPy 2.5.5 and SciPy 1.18.1 were used. The extra wheel and setuptools versions are recorded for the isolated publisher tests.
2. Copy this full public directory into ROOT/tools/validation/bay_channel_surveys_20261229_scratch. Run the following in that new scratch copy with networking disabled. The package checks build only in temporary directories with isolated no-index installs and run the two unmodified project test files listed in sv_patch.py. The patches describe the difference against the source tree and are regenerated in the disposable study copy. No production package or archive needs changing.

```sh
set -eu
export ROOT SCR
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD:$ROOT/python:$ROOT/tools/validation/bay_compound_flume_20261229:$PYTHONPATH"
python -B sv_sources.py sites
python -B sv_smoke.py
python -B sv_quad.py
python -B sv_fixture.py
python -B sv_cutoff.py
python -B sv_patch.py
python -B sv_lock.py check
python -B sv_sources.py index
python -B sv_fold.py development
python -B sv_score.py development
python -B sv_checks.py development
python -B sv_mixing.py development
python -B sv_moon.py development
python -B sv_routes.py development
python -B sv_lock.py selected
python -B sv_fold.py test
python -B sv_score.py test
python -B sv_checks.py test
python -B sv_mixing.py test
python -B sv_moon.py test
python -B sv_routes.py test
python -B sv_lock.py complete
python -B sv_risk.py
python -B sv_measure.py
python -B sv_guard.py
python -B verify_surveys.py all
```

An exact replay should end with public, cache, dependency and software hashes matching. Some floating point arrays or optimizer tolerances can differ across numerical libraries and CPUs. Report any such mismatch. Do not refresh the archived checksums to accommodate it.
