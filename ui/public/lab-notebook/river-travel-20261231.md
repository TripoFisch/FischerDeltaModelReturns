# Can upstream river readings predict the timing of local extremes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-travel-20261231.html) · Forecast scoring · 2026-12-31 · completed

A small gain in the Netherlands did not transfer to California. A flow-dependent delay substantially worsened the Delta test.

## Question

Does a measured travel time improve forecasts on nearby reaches of the same river?

## Method

For each fixed pair on a reach we estimated the delay of a six-hour flow change from prior records. Then we carried the upstream forecast using a fixed delay, a spread of delays or a flow-dependent delay. Where support failed we kept the original.

The separate 24-hour block covers completed forecasts from December 28–30. The table includes matched DSM2 values only inside the Delta.

## Measured

Median across stations of each station’s root mean square error against measured values in its own units. Each candidate uses the same measured pairs as the control. Summary tables also give overall mean absolute error and station win counts.

## Results

The upstream fit was supported in 117 of 162 Bay river gauge starts. At six gauges the original 72-hour early error was 3.643 m³/s. The delayed, spread and flow-dependent trials scored 3.833, 3.93 and 3.807. On the newest day they scored 12.966, 12.86 and 12.094 against 11.276 issued.

At one Delta station on the newest day, 40 pairs gave 36.095 m³/s issued, 36.107 DSM2, 199.596 holding steady and 128.32 for the flow-dependent delay. No complete 14-day trajectory was available for that pair.

At two Rhine–Meuse gauges the fixed delay lowered early error from 37.785 to 37.539, later from 45.412 to 45.217 and newest from 30.545 to 30.423 m³/s. Holding steady still had a lower full-window median, 87.774 versus 97.028.

## Physics

A fixed upstream lag can fail at a reversing channel or where a routed pulse has already reached the issued forecast.

## Prediction

A small short-range gain at both Dutch gauges is worth following. All three transfers failed safeguards in California.

## Decision

Leave California routing unchanged. Check arrival timing against independent past blocks and identify tidal reversals separately.

## Limitations

These forecasts span December 2026 and several software releases. Forecasts share targets. Station error is not a measure of water or salt balance. The dates have been studied before, so this is a development check.

The raw frozen station snapshots and issue receipts remain private. No sealed evaluation dates were used.

## Reproduction

Work from this revision with the repository Python package and NumPy. Put the river_memory_20261231 and salt_provenance_20261231 directories on PYTHONPATH. Use the unmodified Dec 31 midnight UTC station and forecast archive.

Run predict.py with the ledger directory and an empty output path. Run assess.py with that forecast file, the observation SQLite file and a new results folder. Verify the SHA-256 in support.json before comparing station and summary tables.

Run travel.py with the ledger directory, original frozen candidates and a new forecast path. Run verify.py with this path, the verification observations and a new results directory.

## Record history

- 2026-12-31 · Registered measurements, controls, mechanisms and decision rules before scoring candidates.
- 2026-12-31 · Leave California routing unchanged. Check arrival timing against independent past blocks and identify tidal reversals separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-travel-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-travel-20261231.json)
