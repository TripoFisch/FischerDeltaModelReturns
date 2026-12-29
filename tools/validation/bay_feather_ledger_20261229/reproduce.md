# Offline reproduction

The public check needs Python and the original LF line endings only. From this directory run `python -B verify_final.py public`. The receipt pins the public files and research plans separately. The twelve plan files were registered on the host. The first ten hashes accompany the June archive request seal. The two later experiments were registered after the initial comparisons and before their own scores. They are exploratory.

One correction to the receipt reader was needed after acquisition. An earlier station-page record has no HTTP status field. [The verifier](gl_fix.py) checks the original bytes in memory against the initial seal and the final bytes against the evaluation seal. The station identity, exact length and SHA-256 remain required. We changed no observations.

For a numerical replay use an isolated checkout with Python 3.13.5 and package versions in [receipts.json](receipts.json). Restore files listed under `separate` to private input folders. Each key begins with the environment variable for its folder. Use RAWST for the earlier [thermal sources](../bay_thermal_source_20261229/README.md), GRCACHE for Gridley gauge and agency records, OFRAW for [outlet inputs](../bay_feather_outlets_20261229/README.md), BIOCACHE for [earlier forecasts and metadata](../bay_spawn_exposure_20261229/reproduce.md) and SCR for this study's raw June and daily checks. Use the original dated archives or match exact hashes. Later upstream revisions are different experiments.

Set ROOT to the repository root, VAL to its tools/validation directory, and set the five input variables above. Keep raw archives private. Do not re-create the pre-acquisition seal. To verify those restored inputs and recompute the reports, run with the network disabled in this study's scratch copy.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$ROOT/python:$VAL:$VAL/bay_gridley_boundary_20261229:$VAL/bay_feather_outlets_20261229"
python -B verify_final.py all
python -B -W error gl_ledger.py
python -B -W error gl_extra.py check
python -B -W error gl_lineage.py
python -B -W error gl_stage.py
python -B -W error gl_flags.py
python -B -W error gl_motion.py
python -B -W error gl_assess.py
python -B -W error gl_forecast.py
python -B -W error gl_heat.py
python -B -W error gl_uncert.py
python -B -W error gl_seal.py
python -B verify_final.py all
```

Use the [source and receipt list](evaluated.json) and the [June query seal](pre.json) to inspect provenance. Weekly statements were transcribed by date and preserved in [notices.md](notices.md). Never substitute the later notices or measured daily products into issue-time tests. The prior agency records, attempts with missing fields, and forecast arrays are required for exact support.
