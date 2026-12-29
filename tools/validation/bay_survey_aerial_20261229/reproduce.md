# Offline replay and visual checks

Keep the published evidence unchanged. This study is based on independently archived USGS survey responses and image cutouts. No service calls are needed to check the published files or replay with the retained inputs.

## Public verification

From this directory, with a recent Python interpreter and assertions enabled, run the following command.

```sh
python -B verify_flights.py public
```

It checks the published files and locked references to both the field archive and imagery. The public hashes are calculated on the original LF file bytes. The repository supplies a separate integrity reference for receipts.json. The public verification cannot recover the original raw inputs.

## Numerical replay

Use a disposable copy under ROOT/tools/validation/bay_survey_aerial_20261229_scratch with the matching Sturgeon 2.1.3 sources. Include the prior survey identity, channel survey and compound flume evidence directories. Set ROOT to that source tree, SCR to a writable separate directory containing all 70 files from the earlier survey acquisition plus the 90 imagery and metadata files from this study. Set PYTHONPATH to include the matching native fdmr_py extension and the dependencies listed in receipts.json. Use a Linux environment with Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1, Rasterio 1.5.2, Pillow 13.0.0, pyproj 3.8.0 and affine 3.0.1.

Use the same bytes for all inputs. More recent service responses cannot silently substitute for these archives. The lock files are retained from the original run. In particular, verify_aerial.py checks the earlier survey files and public record, and verify_flights.py adds the separate byte checks for all image and acquisition-time inputs. Raw sources stay out of the repository.

Run from the disposable directory with networking disabled.

```sh
set -eu
export ROOT SCR
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD:$ROOT/python:$ROOT/tools/validation/bay_survey_identity_20261229:$ROOT/tools/validation/bay_channel_surveys_20261229:$ROOT/tools/validation/bay_compound_flume_20261229:$PYTHONPATH"
python -B verify_flights.py input
python -B im_sources.py plan
python -B im_lock.py started
python -B im_dates.py summary
python -B im_lock.py selected
python -B im_geometry.py
python -B im_masks.py
python -B im_lock.py complete
python -B verify_flights.py all
```

The last command checks the recalculated results, inputs, dependency hashes and software identifiers. Report any differences. Never overwrite the original locks to admit a discrepancy.

## Reviewing source photographs

Only with the separate imagery archive, im_render.py can produce a base64 JPEG between exclamation marks for internal review. Run it with a location key from registry.json, a year of 2020 or 2022 and one of map, rgb or nir. The map draws the station pin in yellow, the model gauge in pink, its axial path in cyan, the Merced line in pale green when available and a 100 m scale in white. The analytical distance checks always use the full resampled geographic grid before this optional display step. Credit USDA NAIP and CDFW if showing a derived image.
