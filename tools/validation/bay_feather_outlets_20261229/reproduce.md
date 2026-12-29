# Reproduction

Run `python -B verify_outlets.py public` with assertions enabled and LF checkout to verify this folder without data or an internet connection. The raw California data are separate from the public study. Restore the 29 exact CDEC files and 29 sidecar receipts in a scratch folder. [Station receipts](identity.json) and the [three](support-2023.json) [calendar](support-2024.json) [ledgers](support-2026.json) identify the URLs and original hashes. The bounded [acquisition script](of_acquire.py) documents the queries. Revised files cannot stand in for the original data. [CDEC and California DWR terms](https://water.ca.gov/Conditions-of-Use) apply to the measurements.

For numerical reproduction, work on a disposable exact copy with the package versions in [the receipt](receipts.json) and the earlier [habitat path input layout](../bay_habitat_path_20261229/reproduce.md). Keep the original public scripts and forcing logs from those linked projects. Use the shell variables below, with paths adjusted only to point to the matching private archives. Run in this directory. No downloads are needed.

```sh
export VAL="$(cd .. && pwd)"
export SCR=/private/scratch/feather-outlets
export RAWST=/private/cache/upper-river
export BIOCACHE=/private/cache/spawn-exposure
export GRCACHE=/private/cache/gridley-boundary
export PYTHONPATH="$PWD:$VAL/bay_habitat_path_20261229:$VAL/bay_gridley_boundary_20261229:$VAL/bay_spawn_exposure_20261229:$VAL/bay_thermal_source_20261229:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_outlets.py input
python -B of_sources.py identity
python -B of_sources.py 2023
python -B of_sources.py 2024
python -B of_tests.py
python -B of_lock.py check
for year in 2023 2024; do
    python -B -W error of_balance.py "$year"
    python -B -W error of_eval.py "$year"
done
python -B of_lock.py selected
python -B of_sources.py 2026
python -B -W error of_balance.py 2026
python -B -W error of_eval.py 2026
python -B of_lock.py complete
python -B verify_outlets.py all
```

The first study execution used the [development seal](pre.json), [selection](chosen.json) and [transfer hashes](evaluated.json) at the corresponding checkpoints. Offline replays check the original seals and do not restamp the experiment.
