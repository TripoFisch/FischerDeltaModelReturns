# Reproduction

Use an LF checkout with assertions enabled and run `python -B verify_final.py public` in this directory. This checks the seals, the complete public receipt and the seven linked supplemental plan hashes.

For the numerical replay work only on a disposable copy with the matching packages and native library in [the receipt](receipts.json). The [requests](queries.json), [early format comparison](formats.json), [2024 audit](support-2024.json) and [2026 audit](support-2026.json) preserve the eight original CDEC data locations, request dates, checksums and sizes. Restore these original bodies and sidecar receipts outside the checkout. Equal query parameters need not return the original measurements after revisions. [DWR terms](https://water.ca.gov/Conditions-of-Use) apply. A fresh request cannot replace a changed file.

Preserve the full sibling study layout. Both the [earlier study](../bay_pool_waves_20261229/reproduce.md) and the [transfer routines](../bay_pool_transfer_20261229/reproduce.md) must be available. This study reuses the fixed travel kernel and the original forecast routines. The input cache variables for the earlier sites and images are required at import time only.

```sh
export VAL="$(cd .. && pwd)"
export PW="$VAL/bay_pool_waves_20261229"
export PT="$VAL/bay_pool_transfer_20261229"
export SCR=/private/scratch/pool-autumn
export OFRAW=/private/feather-outlets
export OXRAW=/private/feather-oxygen
export PYTHONPATH="$PWD:$PT:$PW:$VAL/bay_feather_outlets_20261229:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -B verify_final.py all
python -B -W error pa_eval.py tests
python -B pa_lock.py verify
python -B -W error pa_eval.py formats
python -B -W error pa_eval.py 2024
python -B -W error pa_eval.py 2026
python -B pa_lock.py complete
python -B verify_final.py all
```

The isolated computation used the equivalent `guest` check, which does not require the seven separate plan files on that computer. It checks all computational files. The original run created [the seal](pre.json) before any new download. [The completed receipt](evaluated.json) checks the outputs. Never create new seals during replay.
