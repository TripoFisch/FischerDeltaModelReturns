# Reproduce the Thermalito satellite comparison

In a checkout with LF endings, run `python -B verify_final.py public` in this directory. It checks the plans, programs and tables using Python alone. [Input identifiers, byte counts and public search requests](catalog.json) and [the frozen unsigned scene list](scenes.json) preserve the selection. Landsat data courtesy of the U.S. Geological Survey, via [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/group/landsat).

## Historical data needed for numerical replay

* The private survey archive has five pairs of catalog bodies and receipts, plus fifteen cropped three-band arrays with their byte-range ledgers. These are raw digital numbers and quality flags. The public study contains derived statistics only. [Checksums](receipts.json) identify the exact inputs. The signed public read addresses were temporary and never recorded.
* Files from the earlier [river thermometer](../bay_spawn_exposure_20261229/reproduce.md), [thermal record](../bay_thermal_source_20261229/reproduce.md) and [Feather release](../bay_feather_outlets_20261229/reproduce.md) archives must match those checksums too. Keep the full folders and import paths in the original order. [California DWR terms](https://water.ca.gov/Conditions-of-Use) apply to the field measurements.
* The [catalog](lt_catalog.py), [selection](lt_select.py) and [window reader](lt_fetch.py) document collection. They are dated archive tools. They are unnecessary for offline recovery. Catalog and object timestamps can change after reprocessing. A new download with different content is a new experiment.

## Commands

Use the [listed software](receipts.json), Python assertions enabled and a disposable exact copy of the study tree. Run from the study folder. Set the private directories to their original archived files.

```sh
export VAL="$(cd .. && pwd)"
export BIO="$VAL/bay_spawn_exposure_20261229" TS="$VAL/bay_thermal_source_20261229"
export SCR=/private/cache/afterbay-surface
export BIOCACHE=/private/cache/spawn-exposure OFRAW=/private/cache/feather-outlets
export GRCACHE=/private/cache/gridley-boundary RAWST=/private/cache/thermal-source/raw
export PYTHONPATH="$PWD:$VAL/bay_feather_outlets_20261229:$VAL/bay_habitat_path_20261229:$VAL/bay_gridley_boundary_20261229:$BIO:$TS:$PWD/../../../python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_final.py input
python -B -W error lt_select.py select
python -B -W error lt_mask.py
python -B -W error lt_surface.py
python -B -W error lt_gauges.py compare
python -B verify_final.py all
```

Do not recreate the dated [catalog plan](pre.json), [frozen selection](chosen.json) or [evaluated files](evaluated.json). Each comparison checks the previous selections before reading each image. Replay preserves existing result files and requires byte-identical contents.
