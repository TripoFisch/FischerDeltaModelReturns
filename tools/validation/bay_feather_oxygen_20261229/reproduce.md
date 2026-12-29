# Reproduction

Run `python -B verify_oxygen.py public` with assertions enabled and an LF checkout to verify public files without the observations. The [receipt](receipts.json) separately records input, extension, source and package versions. The [native binding](../../../crates/fdmr-py/src/biology_bindings.rs) must match the original binary for exact full verification.

Use a disposable research copy and the earlier [outlet](../bay_feather_outlets_20261229/reproduce.md) and [aerial](../bay_survey_aerial_20261229/reproduce.md) environments. Restore the six original 2024 and 2026 CDEC event files from the outlet archive and the six 2022 imagery files and six matching receipts from this study. The public [registry](registry.json) and [acquisition evidence](imagery.json) identify the original subregions and source tiles. The imagery attribution appears in [the map review](geometry.md). California [DWR conditions](https://water.ca.gov/Conditions-of-Use) apply to its measurements. No raw observations, photographs or compiled binaries are required for public integrity checks.

In this directory, with earlier dependencies, the Sturgeon native module and project packages available, run the following offline.

```sh
export VAL="$(cd .. && pwd)"
export SCR=/private/scratch/feather-oxygen
export OFRAW=/private/cache/feather-outlets
export RAWST=/private/cache/upper-river
export BIOCACHE=/private/cache/spawn-exposure
export GRCACHE=/private/cache/gridley-boundary
export PYTHONPATH="$PWD:$VAL/bay_habitat_path_20261229:$VAL/bay_gridley_boundary_20261229:$VAL/bay_spawn_exposure_20261229:$VAL/bay_thermal_source_20261229:$VAL/bay_survey_aerial_20261229:$VAL/bay_survey_identity_20261229:$VAL/bay_channel_surveys_20261229:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_oxygen.py input
python -B ox_map.py register
python -B ox_map.py inspect
python -B ox_route.py
python -B -W error ox_tests.py
python -B ox_lock.py check
python -B -W error ox_eval.py 2024
python -B ox_lock.py selected
python -B -W error ox_eval.py 2026
python -B ox_lock.py complete
python -B verify_oxygen.py all
```

For internal inspection `ox_render.py` outputs three base64 JPEG previews. The notebook provides the coordinates and imagery provenance without redistributing imagery. Numerical replay checks the [initial seal](pre.json), [2024 selection](chosen.json) and [2026 results](evaluated.json). It does not regenerate timestamps or contact the providers.
