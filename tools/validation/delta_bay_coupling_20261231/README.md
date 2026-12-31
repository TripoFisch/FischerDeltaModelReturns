# Does the alternative Delta send different water to the Bay?

This is a paired replay of 20261231T0115Z. The original cycle and its Sturgeon directory must be preserved together. It cannot be regenerated from today's observations. No files containing observations, publication tokens or private ledger rows are included. The physical test requires the original analysis inputs and the timestamped code. The browser checks additionally require Node and the built viewer's assets.

## Running a private replay

Use an empty local work directory outside the archive. The cycle must contain index.json and versions/ours/index.json. The included publisher test creates its own empty station store and a private ledger. It never calls the public activation step.

```sh
export PYTHONPATH="$MODEL/python"
export OPENBLAS_NUM_THREADS=1
cd "$MODEL/tools/validation/delta_bay_coupling_20261231"
python audit.py "$CYCLE" "$WORK/audit.json"
python controls.py "$CYCLE" "$WORK/fields.npz" "$WORK/controls.json"
python replay.py "$MODEL/regions/sf-bay-delta" "$CYCLE" "$WORK/replay"
python verify.py "$CYCLE" "$WORK/replay" "$WORK/replay2.json"
python publisher.py "$MODEL/regions/sf-bay-delta" "$CYCLE" "$WORK/off" "$WORK/off.json"
python publisher.py "$MODEL/regions/sf-bay-delta" "$CYCLE" "$WORK/on" "$WORK/on.json" --native --currents
python intervals.py "$CYCLE" "$WORK/on/staged" "$WORK/intervals.json"
node --experimental-strip-types catalog.mjs "$MODEL/ui/src/ui/versions.ts" "$WORK/on/staged"
node browser.mjs "$WORK/off/cycle" "$MODEL/ui/dist/assets" "$WORK/old-browser.json"
node browser.mjs "$WORK/on/staged" "$MODEL/ui/dist/assets" "$WORK/new-browser.json"
node tracer.mjs "$WORK/off/cycle" "$MODEL/ui/dist/assets" "$WORK/off-tracer.json" "$WORK/intervals.json"
node tracer.mjs "$WORK/on/staged" "$MODEL/ui/dist/assets" "$WORK/on-tracer.json" "$WORK/intervals.json"
```

## Reading the evidence

- The first 5 km comparison and the first nearest-rounding replay are retained failed controls. The supported reproduction path uses the 15 km declared grouping for measuring the original interface and final constrained rounding. This does not entail rerunning the original ocean forecast.
- The network owns 25 physical crossings, mapped to 36 Bay edges. Each hour has a separate wet-depth pressure solve, using the decoded, unedited water level. Each of 66 coastal edges receives the volume change actually leaving the rounded Bay field. An open edge is eligible for directed rounding only where both neighbouring exterior edges are open to the ocean. No change is made on a land vertex.
- A midpoint product is the operational convention. The independent integration of two linearly varying quantities adds the product of their endpoint differences divided by twelve. The normal vector includes edge length. Neither rule validates the source velocity against an observed current.
- The pressure perturbation changes water transport. Scalar estimates in replay2.json apply the frozen mean salinity or temperature at each edge to that transport. Units are practical salinity units or degrees Celsius times cubic metres per second. They are neither salt mass nor heat power.
- The direct replay isolates this mechanism against the frozen cycle. The paired publisher tests independently rebuild the canals using the selected network and regenerate the overlays at a common timestamp. The paired tests compare those copies to one another. The private archive check used only the two corresponding issued rows, matching predictions, station metadata, hourly histories and release receipts. All later observations were excluded.
- The private receiver trial used the existing response protocol with unchanged station metadata and no station inserts. It verifies data transfer only. A release still requires its own validated artifacts and the normal publication controls.
