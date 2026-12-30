# Can the map show flooding only while the model carries water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-display-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The viewer now checks the water stored at each cell at the selected time. The fixed shoreline mask would have omitted 2,721 of 2,745 wet centres at the end of the test flood.

## Question

Do static pool seeds keep floodplain land looking wet, and can we display the same cells correctly through filling and drainage?

## Method

Use the operated network geometry, reserve permanent water for ordinary pools, and distinguish solver floodplain cells explicitly. Test conditional support from stored cell water at the displayed time. Gate display by the solver dry tolerance. Use exact cell centres for wet conditional cells. A mark indicates modeled storage and cannot establish a mapped shoreline. Keep hydrodynamics, parcels, mass, and permanent pools unchanged.

## Measured

Compare the old area-only display with loaded volume on archived support and a controlled wet-dry-wet clock. Check time changes, missing, invalid, empty, shallow and wet values, ordinary pools, bank filtering and tracer invariants. Check that all ground cells have one correct metadata and volume index. Use real Rust and viewer code in the test.

## Results

The old map allowed 16 New Hope and 8 western centres regardless of water. The earlier 3,075 apparent gaps were ground cells outside the permanent shoreline. The November 20 reconstruction supported all 3,109 pools and showed no flooded ground.

Chromium checked 3,099 ground cells at eight controlled times. The selector matched all 24,792 expected decisions, with zero extra or missing centres. The counts were 0, 0, 440, 1,446, 2,619, 2,749, 2,745 and 2,745. No wet cells were held past coverage.

Ten ordinary pools retained their existing classification. Reading the fields preserved the test tracer mass and parcel positions and the ambient particles. The focused and regression checks passed across Python, Rust and the viewer.

## Physics

The publisher identifies floodplain cells. The viewer reads time-dependent pool volume and draws each eligible centre once above 1 cm mean depth. No bed, bank or flow law changed.

## Prediction

No independent forecast skill comparison. No scorecard change.

## Decision

Retain the local viewer correction and its compatibility check for older geometry. Leave actual releases and ordinary water marks alone.

## Limitations

The November 2026 issue is a retrospective diagnostic only. No protected periods or production data are used. Fixed terrain and synthetic forcing cannot demonstrate flood prediction skill.

These are centres, not exact shorelines. The browser harness checks the WASM reader and selector, not the final map pixels. The depth cutoff is a display convention. The synthetic quality field tests ordering only.

## Reproduction

Generate the fixture, run view.py with the reconstructed day and compare support.mjs against the old shoreline.

The replay guide lists commands, inputs and source restrictions.

## Record history

- 2026-12-30 · Registered the question and checks before evaluating this candidate.
- 2026-12-30 · Completed the private controls and preserved the evidence and limitations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-display-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-display-20261230.json)
