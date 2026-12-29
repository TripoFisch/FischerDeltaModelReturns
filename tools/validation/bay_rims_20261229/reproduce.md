# Repeating the Bay geometry and pressure studies

## Compact audit

Run `python quickcheck.py` here with NumPy installed and assertions enabled. It verifies the manifests, geometry and candidate-specific failures, all 1,120 final harmonic budgets, iterative drag criteria, and historical error tables from the [per-issue moments](issue-sums.npz). See [recorded output](checks.txt).

The [moment index](issue-sums.json) lists the lead bounds and the matched reports. Arrays prefixed by year and measurement type contain the launch times, method names, station names for levels and aggregate errors. For levels the axes are launch, station and model. Currents use launch and model. A single common pair count replaces model-specific counts. Signed errors refer to level or the along-channel component, absolute errors to level magnitude or vector norm, and squared errors to squared level or squared vector norm. Units are SI. See [the original accumulator](../bay_prism_20261229/prism_sums.py). Do not add overlapping bands or count launches as independent samples.

The [source index](sources.json) covers earlier controls and this study's numerical files. The [private archive index](bundle.json) records local run arrays, original aerial responses, acquisition receipts and the annotated views. These remain outside Git. The committed per-method NPZ files are normalized, simulated frequency responses, without gauge readings.

## Recompute in a clean experiment tree

Use the same one-core, 3 GiB environment and restored input directories described in the [earlier Bay mesh replay guide](../bay_fvcom_20261229/reproduce.md). Install the same recorded numerical stack including Shapely 2.2.0 and rasterio. Keep BAYMESH and FV pointing to that donor's source and private run directory respectively. Keep SHOAL, BANK, PRISM, ATLAS, SHELF, STRAIT and RESEARCH as in the earlier run. Set ST to a fresh private directory named `rims`. Use a clean copy with the same basename `bay_rims_20261229`, containing scripts, plans, [import note](order.md) and SHA-256 manifests only.

These manifests include computed evidence. In particular several geometry reports contain elapsed time. The committed hashes establish the historical dependency order. On a fresh run, use local manifest copies, first verifying the existing hashes in the original tree. Refresh the local copies only as each dependency is regenerated and record every numerical difference. A simple helper for filenames without spaces follows. Never regenerate the original receipts.

```sh
export PYTHONPATH="$PWD:$BAYMESH:$SHOAL:$PRISM:$SHELF:$STRAIT:$ROOT/python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export MPLCONFIGDIR="$ST/mpl" PYTHONDONTWRITEBYTECODE=1
mkdir -p "$ST/lab" "$ST/research" "$ST/mpl"
record_inputs() {
    awk '{print $2}' "$1.sha256" | xargs sha256sum > "$1.pending"
    mv "$1.pending" "$1.sha256"
}
sha256sum -c shore.sha256
python history.py
python locate.py
python simplify.py original full cavity sleeve
record_inputs volume
python prisms.py
record_inputs islands
python outlines.py
record_inputs tides
python rims_modes.py check
for y in 2022 2020
do
    python rims_modes.py "$y" native connected cavity sleeve cavityv sleevev
    python rims_modes.py "$y" cavitym sleevem cavitye sleevee
done
record_inputs order
python order.py
record_inputs channels
python channels.py
```

Use [order.py](order.py) to load the archived working paths first. The initial direct scoring invocation stopped at a path assertion before making any comparisons. See [the recorded stop](order.md). The control must match the earlier complex responses before any other geometry can run.

## Aerial review

The original [tile requests](tiles.json) are restricted to three 3.6 km squares and three source-catalog queries. Prefer restoring the six original responses with their [recorded receipts](flights.json) in the new private lab folder. With those exact files and their archived metadata, verify the original source and analysis locks before replaying the classification. Alternatively, on a fresh authorized run with the same boundaries, use the bounded public requests below. Reacquisition can change the bytes, mosaic or availability and does not provide an independent geography test.

```sh
record_inputs air
python airborne.py plan
record_inputs request
python airborne.py fetch
record_inputs analysis
python coastcheck.py
python quickcheck.py
```

Always inspect the original-colour and overlay views for barriers and coverage. [The historical findings and attribution](air.md) distinguish visual interpretation from the preregistered eligibility test. The imagery is aerial photography. Its nominal 60 cm product was sampled every 3 m.
