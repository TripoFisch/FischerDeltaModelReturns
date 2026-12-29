# Reproducing the six-window transfer

Use Python with assertions enabled and the original LF file bytes. From this directory, the following command verifies the public record, including both image and evaluation checkpoints. The repository provides a separate reference for receipts.json itself.

```sh
python -B verify_transfer.py public
```

The public record contains code, plans, metadata and derived numerical results. The input photographs and public field records are retained separately. See the [earlier path study](../bay_river_axis_20261229/reproduce.md) for the prior archives. Public checks cannot recover these raw files.

## Offline numerical replay

1. Use an isolated matching Sturgeon 2.1.3 checkout. Include the earlier river axis, aerial, survey identity, channel survey and compound flume evidence. Set ROOT to this tree, SCR to a directory containing the original 160 files from the earlier study and 60 files in the transfer input archive, and PYTHONPATH to include the native fdmr_py extension and package dependencies. The original Linux environment used Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1, Rasterio 1.5.2, affine 3.0.1, pyproj 3.8.0, requests 2.34.2 and Pillow 13.0.0.
2. Make an isolated copy of all published evidence in ROOT/tools/validation/bay_river_transfer_20261229_scratch. Keep pre.json, chosen.json, evaluated.json and receipts.json unchanged. The generators write into this new directory. With networking disabled, run the following there.

```sh
set -eu
export ROOT SCR
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD:$ROOT/python:$ROOT/tools/validation/bay_river_axis_20261229:$ROOT/tools/validation/bay_survey_aerial_20261229:$ROOT/tools/validation/bay_survey_identity_20261229:$ROOT/tools/validation/bay_channel_surveys_20261229:$ROOT/tools/validation/bay_compound_flume_20261229:$PYTHONPATH"
python -B verify_transfer.py input
python -B gp_sources.py plan
python -B gp_lock.py check
python -B gp_panel.py
python -B gp_lock.py selected
python -B gp_score.py
python -B gp_lock.py complete
python -B gp_target.py
python -B gp_hydro.py
python -B gp_motion.py
python -B verify_transfer.py all
```

The source archive is exact. A re-download could differ. Input verification checks both image releases, all field inputs, the projected paths and their source dependencies. The final check also compares software versions and the extension hash. Report any differences and preserve the published digests. The acquisition and lock creation commands are deliberately absent.

## Optional source review

With the exact source archive restored, gp_render.py takes a site key from registry.json and either image year. Its internal JPEG review shows the original path and registered station in pink, the frozen revision in cyan, the USGS marker in yellow and a white 100 m scale. The inspection image is emitted in base64 between exclamation marks. It is never used to compute distances. Attribute derived visual material to USDA NAIP via CDFW.
