# Reproduce the mapped-passage experiments

The compact audit needs only NumPy and the committed evidence. On the designated local compute guest run these commands from this directory.

```sh
python quickcheck.py
ruff check *.py
rustfmt --edition 2021 --check track.rs
```

The checks verify the 16 plan and script manifests and numerous identities across the generated reports. They do not reconstruct the source inputs. See the [reported check log](checks.txt), [script and source list](sources.json) and [private archive index](bundle.json). The archive `berms-research-archive.tar.gz` has SHA-256 `b1765a3fd14929afbaa75465db101c7364ae974368aae5a648d9fe1586d77725`. It contains the three historic PDFs, a single four-band image and its index, visual previews, digitized gate data, residuals and a synthetic transcript. None of those originals are in Git.

## Replay environment

Use an isolated study copy with its original basename. Keep prior outputs and inputs immutable. Start without the outputs being regenerated. Keep the input receipts, plans, scripts and manifests. The scripts refuse to overwrite frozen outputs. Use the repository's Python, native Sturgeon bindings, Rust, NumPy, SciPy, Shapely 2.1 or later, pyproj, pyshp, h5py, rasterio, Pillow, pypdfium2 and requests. Run one study at a time with one CPU and a 3 GiB memory bound. Network access is only needed for a new independent retrieval.

With the repository root in `ROOT`, the isolated guest working root in `RESEARCH` and the authorized frozen hydraulic repository in `POOL`, use this layout. Earlier [shore](../bay_rims_20261229/README.md), [mesh](../bay_fvcom_20261229/README.md), [prism](../bay_prism_20261229/README.md) and [intertidal](../bay_intertidal_20261229/README.md) resources must be staged first. The DWR axis comes from [the independent reconstruction](../bay_montezuma_20261229/axis_profile.py). Its original ZIP and the frozen 2026 channel and gate arrays are essential for verifying identifiers and geometry. Do not substitute current operational station files.

```sh
export VAL="$ROOT/tools/validation"
export ST="$RESEARCH/build/berms" MC="$RESEARCH/build/montezuma" TR="$VAL"
export PRISM="$VAL/bay_prism_20261229" ATLAS="$RESEARCH/build/prism"
export INTERTIDAL="$VAL/bay_intertidal_20261229" FLATS="$RESEARCH/build/intertidal"
export RIMS="$VAL/bay_rims_20261229" NAIP="$RESEARCH/build/rims"
export MONT="$VAL/bay_montezuma_20261229" BAYMESH="$VAL/bay_fvcom_20261229" FV="$RESEARCH/build/bayfvcom"
export PYTHONPATH="$PWD:$RIMS:$BAYMESH:$MONT:$INTERTIDAL:$PRISM:$ROOT/python:$VAL:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export CARGO_NET_OFFLINE=true
```

Use the earlier studies' dependency paths as well. Keep private originals under `ST/lab`. The [source verification](ownership.json) records the DWR and archived hydraulic-array digests. Historical and present-day model results, ages, units and sensor support cannot be interchanged.

## Replay order

1. Compare the private PDFs with [survey](receipt-survey.json), [annual diagram](receipt-diagram.json) and [historical operations](receipt-prior.json) receipts. A new copy can use `python alviso_documents.py survey diagram prior`. Use a separate directory as acquisition times differ. Keep only originals matching the locked digests.
2. With only the originals in the private directory, run `python read_gate_plot.py`, `python flap.py check`, `python flap.py` and `python serial_gate.py`. These produce the measured [marker audit](markers.json), [one-pipe check](pipe.json) and [independent head-group comparisons](losses.json).
3. Use `python grid_envelope.py`, `python interval_replay.py` and `python face_routes.py`. The first two use the original code with a repaired empty geographic intersection and a restored JSON reader alias. The earlier direct entry points in `region_inputs.py` and `line_runs.py` stopped. Their originals are preserved.
4. Put the checksummed 2022 NAIP image and catalogue from [flight.json](flight.json) into the private directory. A separate acquisition runs `python island_image.py`. The archived [geographic check](aircheck.json) records the image hashes. In the visual overlay, cyan outlines mapped water, red and orange the original and detailed meshes, white the compiled route and yellow the native axis.
5. Run `python check_image.py`, `python branch_views.py`, `python map_distance.py`, `python port_balance.py`, `python run_engine.py` and `python repair_mouths.py` in that order. The Rust driver builds only in a fresh temporary project under the private directory and runs offline. Recheck with `python quickcheck.py`. Review the [physical definitions](methods.md) separately.
6. A source or digest mismatch requires a separate labeled replay. Preserve the stopped cases and all rejected alternatives. Rounding, floating point and rendering libraries can affect byte identities. Never replace a frozen measurement to make a checksum pass.
