# Can a rise in measured river flow improve a forecast without mistiming its recession?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-memory-20261231.html) · Forecast scoring · 2026-12-31 · completed

A 72-hour storage correction lowered later river error by 0.7%, but too few stations improved. No approach cleared the test.

## Question

Do residual correction, two storage times, rising limb routing or local analogues help across catchments?

## Method

We tested a fading starting error, two storage times, a measured rise and historical analogues against the original forecast. Only station histories captured by publication entered these estimates. We assessed 72-hour forecasts in two separate December blocks and all elapsed 14-day forecasts.

The UK flood forecasting review and the exact selection criteria are linked in the protocol.

## Measured

Median across stations of each station’s root mean square error against measured values in its own units. Each candidate uses the same measured pairs as the control. Summary tables also give overall mean absolute error and station win counts.

## Results

At 15 Bay watershed river stations the storage trial cut early error from 1.834 to 1.263 m³/s. Later error moved from 7.498 to 7.447 m³/s. A constant value scored 7.045 m³/s in the later group.

Over 18,525 full-window forecast and reading pairs the issued model scored 3.779 m³/s, storage 3.796 and holding the last reading 3.510. Despite that median, the original beat a constant estimate at 10 of 15 gauges.

At five Delta sites the complete forecast error was 24.835 m³/s for Sturgeon, 24.852 for DSM2, 28.919 for holding steady and 34.629 for storage. The same checks across four other geographies did not justify a general correction.

## Physics

Changing a station estimate does not route water between stations. The differing outcomes upstream and in tidal channels suggest a test of travel time and reversal.

## Prediction

The early storage improvement did not extend to a later majority of Bay river stations. Other proposals also missed the predeclared conditions.

## Decision

Keep the issued river model and test upstream pulse travel explicitly.

## Limitations

These forecasts span December 2026 and several software releases. Forecasts share targets. Station error is not a measure of water or salt balance. The dates have been studied before, so this is a development check.

The raw frozen station snapshots and issue receipts remain private. No sealed evaluation dates were used.

## Reproduction

Work from this revision with the repository Python package and NumPy. Put the river_memory_20261231 and salt_provenance_20261231 directories on PYTHONPATH. Use the unmodified Dec 31 midnight UTC station and forecast archive.

Run predict.py with the ledger directory and an empty output path. Run assess.py with that forecast file, the observation SQLite file and a new results folder. Verify the SHA-256 in support.json before comparing station and summary tables.

## Record history

- 2026-12-31 · Registered measurements, controls, mechanisms and decision rules before scoring candidates.
- 2026-12-31 · Keep the issued river model and test upstream pulse travel explicitly.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-memory-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-memory-20261231.json)
