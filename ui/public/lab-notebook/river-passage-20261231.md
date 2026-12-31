# Can river history distinguish a moving pulse from a tidal reversal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-passage-20261231.html) · Forecast scoring · 2026-12-31 · completed

Only 24 of 162 Bay river starts passed the stable transit test. The only supported station in the later block improved by about 1%, too little coverage for adoption.

## Question

Do checks on lag stability, observed upstream changes or reversible tidal flow prevent false downstream transfers?

## Method

We required agreement between two historical 10-day blocks, carried just the measured rise already in transit and replaced the fast portion at reversing gauges with locally fitted tides. We checked the same support as the earlier upstream trial, including unchanged estimates where no transfer was justified.

Strict runs drop station observations acquired after the nominal start. The reference and held reading remain identical to the earlier travel study. Separate eligible tables isolate the affected starts. Strict tail comparisons omit sites with insufficient pre-start history.

## Measured

Median across stations of each station’s root mean square error against measured values in its own units. Each candidate uses the same measured pairs as the control. Summary tables also give overall mean absolute error and station win counts.

## Results

For six Bay river stations, stable travel moved early error from 3.643 to 3.631 m³/s. Later and newest medians were unchanged at 21.389 and 11.276. The one later station meeting the test improved from 3.530 to 3.495 m³/s.

At the single reversing Delta test site, the later error rose from 54.304 to 93.312 with the local tide and to 62.375 for an observed pulse in transit. At the two Dutch gauges, carrying the observed rise improved all three short checks. The latest went from 30.545 to 30.410 m³/s. The corresponding California river result rose from 11.276 to 12.493.

The nominal-time sensitivity left 109 of 162 Bay river starts eligible for pulse transfer, down from 116. On the newest block that alternative scored 12.529 m³/s. No strict tidal replacement was supported in the non-Delta Bay river group.

## Physics

A stable lag is infrequent, and a local tidal replacement may duplicate a wave the dynamic model has already propagated.

## Prediction

The transfer is a useful Netherlands lead. It does not protect California river and Delta forecasts.

## Decision

Retain the issued California flows and trace large errors by site, trend and forecast lead before another transfer.

## Limitations

These forecasts span December 2026 and several software releases. Forecasts share targets. Station error is not a measure of water or salt balance. The dates have been studied before, so this is a development check.

The raw frozen station snapshots and issue receipts remain private. No sealed evaluation dates were used.

## Reproduction

Place the source package, river_memory_20261231 and river_travel_20261231 directories on PYTHONPATH. Reproduce the upstream travel forecast file using the earlier study guide. Run passage.py with the ledger folder, travel forecasts and a new destination.

For capture and strict forecasts run the attached verify.py and then eligible.py. Pass each the corresponding forecasts, observations database and result directory. Use the archived Dec 31 00 UTC snapshot.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Retain the issued California flows and trace large errors by site, trend and forecast lead before another transfer.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-passage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-passage-20261231.json)
