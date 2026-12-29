# Reproduction

Use `python -B verify_habitat.py public` with a recent Python interpreter, assertions enabled and LF checkouts to verify the source and result hashes without observations.

For an exact numerical replay use a disposable copy of the matching project and Python environment. The earlier [upstream](../bay_thermal_source_20261229/reproduce.md), [spawning-season](../bay_spawn_exposure_20261229/reproduce.md) and [Gridley](../bay_gridley_boundary_20261229/reproduce.md) studies describe their original archive layouts. Restore the five derived water archives next to the upstream scripts, the three original riffle files and three regenerated forecast arrays in the spawning-season cache, and the six original NOAA ensemble files in Gridley's input cache. These are [separate inputs](receipts.json). Never replace the original hashes to accept a revised file.

Run the following in an expendable copy of this directory. Include the earlier public hybrid weather records, project packages and native extension on the same system.

```sh
export VAL="$(cd .. && pwd)"
export SCR=/private/scratch/habitat-path
export RAWST=/private/cache/upper-river
export BIOCACHE=/private/cache/spawn-exposure
export GRCACHE=/private/cache/gridley-boundary
export PYTHONPATH="$PWD:$VAL/bay_gridley_boundary_20261229:$VAL/bay_spawn_exposure_20261229:$VAL/bay_thermal_source_20261229:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_habitat.py input
python -B hp_sources.py plan
python -B hp_tests.py
python -B hp_lock.py check
python -B hp_eval.py 2024
python -B hp_lock.py selected
python -B hp_eval.py 2026
python -B hp_lock.py complete
python -B hp_days.py
python -B hp_tables.py
python -B verify_habitat.py all
```

The replay rebuilds the study files, retaining the [initial hashes](pre.json), [choices](chosen.json) and [transfer record](evaluated.json). The distinct-date diagnostic follows the original scores. No provider is contacted. The [DWR conditions](https://water.ca.gov/Conditions-of-Use) and [NWS terms](https://www.weather.gov/DISCLAIMER.PHP) concern the original agency data.

