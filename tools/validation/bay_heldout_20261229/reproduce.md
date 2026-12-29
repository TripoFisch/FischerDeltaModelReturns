# Repeat the two transfer tests

## Recheck the stored evidence

Run `python quickcheck.py` here with Python 3.11 or later and NumPy. The [expected output](checks.txt) shows three interior gauges in the prospective periods and two in each diagnostic. Keep the original LF line endings and the exact [locked files](freeze.sha256). The public arrays contain moments for daily score reconstruction. They are separate for [May](moments-may.npz), [August](moments-august.npz), [February](moments-winter.npz), [September](moments-summer.npz) and [April](moments-spring.npz). The archive identities and checksums for raw observations and private solver traces are in [bundle.json](bundle.json).

Each array name combines time step in seconds and scenario. Dimensions are gauge, quality mode, day and moment. The moments are count, signed sum, absolute sum and squared sum. Sum over days before taking a station RMS. The adapter panel and the code-00 panel overlap. Never combine them. The earlier records do not enter the independent decision.

## Hydraulic replay

Use an isolated source checkout with the archived [Dutch network](../bay_dutch_20261229/reproduce.md), [shoreline](../bay_zeeland_20261229/reproduce.md) and [three-inlet](../bay_scheldt_20261229/reproduce.md) computations and environment. Restore the measurements from their respective immutable receipts to their separate scratch directories. The numerical solver binary, regional files, derived sections and pressure-grid identities are part of the [preflight](sources.json). A new build or data version with different bytes is a replication with new provenance. Do not relabel its results as this frozen run.

From the three-inlet environment set the active paths as follows. Use a clean working copy containing the files in the manifest, the manifest itself and no test or stage outputs.

```sh
export SCHELDT="$V/bay_scheldt_20261229" BRAID="$RESEARCH/build/scheldt"
export SS="$V/bay_heldout_20261229" ST="$RESEARCH/build/heldout"
export PYTHONPATH="$SS:$SCHELDT:$ZEELAND:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir -p "$ST/lab/reserved" "$ST/research"
cd "$SS"
python protocol.py preview
python simulation.py
```

Check [the synthetic output](synthetic.txt) and restore exactly the eight [Rijkswaterstaat responses](reserved.json) to `$ST/lab/reserved`. The original acquisition script [windows.py](windows.py) delegates to the same bounded RWS call as the earlier three-inlet study. It requires an empty destination and a fresh receipt. For the original test, the receipt preceded `python protocol.py freeze`. Do not refetch or rewrite a frozen manifest for an existing test.

```sh
python protocol.py verify
python delivery.py may
python delivery.py august
python delivery.py winter summer spring
python quickcheck.py
```

The three older diagnostics run only after both unopened tests have a recorded outcome. [The quality receipt](qualifiers.json) summarizes native flags and counts from the same eight source files. Check each original response digest before comparing runs. No surrogate stage, interpolation of scored targets or substitute calendar is permitted.
