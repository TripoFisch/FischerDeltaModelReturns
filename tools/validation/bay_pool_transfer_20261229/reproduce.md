# Reproduction

Use an LF checkout with assertions enabled. At a shell in this directory run `python -B verify_final.py public`. This checks the original seals, the public receipt and all six local plan hashes. The receipt contains names and checksums of the separate raw bodies and response sidecars.

The [request register](queries.json) contains six exact CDEC URLs. The [2021 source record](support-2021.json) and [2023 source record](support-2023.json) preserve the date, HTTP code, content length and hash of every response. Each payload was an empty JSON array followed by a carriage return and line feed. To reproduce the original files without another network lookup, recover the original four-byte payloads from the archived directory, with each adjacent sidecar matching the corresponding entry under `primary.queries`. The sidecar uses the original JSON key order, one-space indentation, UTF-8 encoding and a final line feed. [DWR terms](https://water.ca.gov/Conditions-of-Use) apply to public access. A future request may give different data. Keep the sealed results separate from any recovery attempt.

Run on a disposable exact copy with the native library and packages pinned in [the receipt](receipts.json). Preserve the sibling directories and native source tree. `OXRAW` and `OFRAW` satisfy imported modules from the [earlier study](../bay_pool_waves_20261229/reproduce.md). This comparison uses the frozen arrival and band files without reprocessing the image or prior measurements.

```sh
export VAL="$(cd .. && pwd)"
export PW="$VAL/bay_pool_waves_20261229"
export SCR=/private/scratch/pool-transfer
export OFRAW=/private/feather-outlets
export OXRAW=/private/feather-oxygen
export PYTHONPATH="$PWD:$PW:$VAL/bay_feather_outlets_20261229:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -B verify_final.py all
python -B -W error pt_eval.py tests
python -B pt_lock.py verify
python -B -W error pt_eval.py 2021
python -B -W error pt_eval.py 2023
python -B pt_lock.py complete
python -B verify_final.py all
```

On the isolated research machine, `guest` verifies the same files and inputs without requiring the separate public plans on that machine. The `create`, `acquire`, `finish` and `stamp` modes were used for original registration and recording. Do not recreate those seals in a replay.
