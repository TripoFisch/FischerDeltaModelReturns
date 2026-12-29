# Reproducing the Eastern Scheldt comparison

## Check the archive without a hydraulic run

In this directory with the original LF endings, Python and NumPy installed, run `python quickcheck.py`. [This offline script](quickcheck.py) checks the pre-score source identities, terrain integrals, hydraulic-only refinements, wave energy and flow criteria, and every successfully completed replay under both quality masks. It verifies the field decision independently of the ranking calculation. Expected output is in [checks.txt](checks.txt).

The [paired error sums](paired-sums.npz) are accompanied by a [run index](pairing.json). Axis order is simulation, station, quality screen, UTC day from scoring start and error moment. Each day stores the pair count, sum of signed errors, absolute errors and squared errors in metres and square metres. The final endpoint is included once. Shorter intervals use trailing empty cells. The two screens overlap, and repeated clocks and sensitivity trials do not increase the number of independent measurements. The [trace index](trace-identities.json) identifies the simulated series by SHA-256. [Private bundle identities](bundle.json) cover a compact selection of traces, the public survey inputs and the eight validation records. No station measurements, original orthophotos or deployable models are included here.

## Full recomputation

Use a new isolated study copy. Preserve this evidence directory. The environment used for all hydraulic runs reserved one CPU and 3 GiB on the local research guest. Source and input receipts are indexed in [sources.json](sources.json). Use a built Sturgeon extension and package, NumPy, SciPy, Matplotlib, pyproj and a Python with the APIs used by the [previous Dutch study](../bay_dutch_20261229/reproduce.md). Reconstruct that study’s private development gauge input directory and published controls first. The original archived material may not all be publicly queryable in the identical revision.

Set ROOT to the repository root. DUTCH is the path to `tools/validation/bay_dutch_20261229` under it. NLD is its private run directory with `lab/ordinary.json`, the four Pia files and `lab/sources.json`. ST is a fresh private directory ending in `zeeland` for the present study. Work in an independent copy of the present directory, with original source, plans, opening definitions, anchors and rejected first wave results. Keep comparison copies of the publication receipts and outputs separately. Use a scratch copy without previous simulation, stage, score or ranking files for recomputation. A mixed set of new and previous results cannot demonstrate reproduction.

```sh
export PYTHONPATH="$PWD:$DUTCH:$ROOT/python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export MPLCONFIGDIR="$ST/mpl"
mkdir -p "$ST/lab"
python -c "import fdmr_py, fdmr_adapters, fdmr_plugins, scipy, pyproj, matplotlib"
```

### Acquire or restore inputs

The exact 2019 grid subset and geometry definitions are described in [the survey report](mapping.md). The grid import verifies coordinates, date labels and single-source cells. A read-only copy of the original private records is preferable. Alternatively run the following only in an empty run directory prepared with the original scripts and plans. These commands access public sources and stop on unsupported responses. Observe source rate limits. Do not inspect the reserved gauge responses during development.

```sh
python collect.py grids
python bounds.py
python metadata.py
python tiles.py index
python tiles.py example
python raster.py data
python aerial.py
python orthophoto.py
python collect.py stages
```

Retain the receipts from each successful acquisition in the working directory. The archived [orthophoto request](orthophoto.json) checks the visible geometry only. The hydraulic code uses survey levels, no image-derived depth. The eight stage requests and SHA-256 values are in [reserved.json](reserved.json). An altered catalogue date, response order, source revision or compressed grid can change hashes. Verify the contents and disclose changes before comparing output. A fresh acquisition after publication is a reproduction, not a second independent test.

### Rebuild the development matrix

```sh
python audit.py
python terrain.py
python corridors.py
python profiled.py
python trials.py
python branches.py
python flats.py
python harmonic.py
python transfer.py
python effective.py
python qualification.py
python refine.py
python footprints.py
python notice.py
python coastmesh.py
python sanity.py
python timed.py plane
python accelerated.py check
```

Keep the zero-bin stops from `branches.py` and the independent corrected attempts from `flats.py`. The published `harmonic.py` implements the [recorded correction](wave-correction.md). To reproduce the earlier rejected pressure runs use a second independent scratch path and only the documented one-expression change. Their data remain in [wave-first.json](wave-first.json). The blocked tests serve as evidence of failure, never substitutes for admissible hydraulic output.

The long shoreline solves ran as independent one-core jobs. Completed snapshots carry a digest of their source. Reuse them only on matching input and code revisions. The first two commands inside each loop evaluate all three development calendars at both time steps.

```sh
for gate in geometry effective current
do
  python chunks.py run coast "$gate" pia continuous ordinary
  python chunks.py run depth "$gate" pia continuous ordinary
done
python chunks.py join coast
python chunks.py join depth
```

On the original source the leading admissible coast treatment for the mesh check was the revised opening with the existing multiplier. Reproduce the finer comparison as separate runs.

```sh
python chunks.py run tight geometry pia
python chunks.py run tight geometry continuous
python chunks.py run tight geometry ordinary
python chunks.py join tight geometry
python choice.py
```

### Freeze one candidate before opening the two periods

Inspect the [selection rule](fresh.md) and the ranked [selection record](selected.json). All earlier steps used only the known development gauges. Rebuild the manifest on the exact document and evidence set listed in [validation.sha256](validation.sha256). The validator rejects any unlisted Python module in the study, changed frozen file or discrepancy in a retrieved stage digest. Do this before creating the validation or paired outputs. File ordering matters for the manifest digest. If performing an exact rerun, first compare every input identity with the published one. If archives have been revised, retain new source and request identities in a separate manifest. Never pass a newly downloaded unverified file off as the historical one.

```sh
# Starting with the unmodified archived manifest beside these files
sha256sum -c validation.sha256
python validation.py
python paired.py
python quickcheck.py
```

The paired script creates a new optional private archive in ST and refuses to overwrite it. The tarball includes timestamps and need not be byte-identical across runs. Verify the per-file identities. The numerical field comparison remains a retrospective experiment with the entire measured outside hydrograph available. It is a test of propagation, storage and gating, without claims about a fourteen-day offshore forecast.


### Audit the field qualifiers

The [post-reveal counts](qualifiers.json) diagnose unavailable station support without filling any record. Use the private ST directory with its original eight responses and run this beside the published station receipts. It reads the original RWS metadata as well as the public adapter's result.

```sh
python - <<'PY'
from collections import Counter
from pathlib import Path
from fdmr_adapters import rws
import json, hashlib
from datetime import datetime
import os

base=Path(os.environ["ST"])/"lab"/"reserved"
src=json.loads(Path("reserved.json").read_bytes())
for f in sorted(base.glob("*.json")):
    data=f.read_bytes()
    assert hashlib.sha256(data).hexdigest()==src[f.name]["sha256"]
    doc=json.loads(data)
    [main]=doc["WaarnemingenLijst"]
    mm=main["MetingenLijst"]
    raw=Counter(str(m.get("WaarnemingMetadata",{}).get("Kwaliteitswaardecode")) for m in mm)
    v=rws.parse(doc,.01)
    print(f.name,len(mm),raw,len(v),max((abs(o.value) for o in v),default=None),main["AquoMetadata"].get("WaardeBewerkingsMethode"))
PY
```

The original code requires observations at all three gauges and checks the 00 subset. An assertion on an empty series identifies a support failure. A series entirely marked 25 is parsed by the adapter, but the subsequent strict comparison has no pairs and raises a separate exception. The published failures stand. The response status, code counts and affected stations should be reported even when no three-site score can be made.
