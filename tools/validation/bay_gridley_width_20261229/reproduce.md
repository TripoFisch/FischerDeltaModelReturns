# Reproduction

Run `python -B verify_final.py public` from this directory for a standard-library-only evidence check with LF line endings. The initial seven plan hashes and acquisition logic are recorded in [pre.json](pre.json). The [calibration record](calibration.json) pins the image metrics, rules, timing and scoring implementation before the 2026 comparison. Three additional plans cover the subsequent mixed-pixel and missingness checks. See [evaluated.json](evaluated.json) and [receipts.json](receipts.json) for those hashes and dependencies.

For an exact isolated replay use the recorded Python and library versions, set ROOT to the repository and VAL to its tools/validation folder. Restore the five private folders SCR, BIOCACHE, OFRAW, RAWST and GRCACHE by the keys under separate. SCR contains only the 18 small crop archives, acquisition records, two search catalogues and a byte-range ledger. The other inputs are the [older station imagery](../bay_spawn_exposure_20261229/reproduce.md) and [earlier meter histories](../bay_feather_ledger_20261229/reproduce.md). [Acquisition receipts](pixels.json) include tile, exact byte ranges and array checksums. No image tile, full scene or full gauge archive is distributed in this directory.

In a scratch checkout with network disabled, execute the following.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$ROOT/python:$VAL:$VAL/bay_feather_ledger_20261229"
python -B verify_final.py all
python -B -W error wv_common.py check
python -B -W error wv_common.py select
python -B -W error wv_shape.py
python -B -W error wv_obs.py
python -B -W error wv_cal.py
python -B -W error wv_eval.py
python -B -W error wv_mix.py
python -B -W error wv_seal.py
python -B verify_final.py all
```

For provenance, [Earth Search](https://earth-search.aws.element84.com/v1/) provided metadata, and [Sentinel-2 cloud-optimized GeoTIFFs](https://registry.opendata.aws/sentinel-2-l2a-cogs/) supplied compressed blocks. The acquisition code requires HTTP 206 partial content, verifies exact byte ranges and a consistent object tag per asset, and caps total bytes. The original new retrieval used 118,040,940 bytes of catalogues, raster headers and compressed blocks. Reprocessed imagery or revised metadata are new experiments. A later download must not replace the earlier checksums.

Contains modified Copernicus Sentinel data 2022, 2024 and 2026.
