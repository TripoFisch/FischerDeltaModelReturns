# Did the phase correction survive stricter timing and new gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-provenance-20261231.html) · Forecast scoring · 2026-12-31 · completed

The first nominal-time screen left no Delta salinity gauges and only 13 complete conductivity records. An earlier snapshot is needed to establish what was already known.

## Question

Can the archived tide reduce future salt errors without relying on revised readings, and does the model trend add information?

## Method

We withheld access to the verification table, inserted an absurd future observation, restricted later cycles and checked forecasts for unchanged outputs. We also inserted late event and acquisition times with valid digests. Then we removed tide, trend or recent level and refitted with only pre-start acquisitions in the same capture.

A recorded observation date and the date when it was fetched need not match. Repeated fetches may replace an earlier acquisition timestamp. The strict trial tests availability of evidence in this capture.

## Measured

Median across stations of each station’s root mean square error against measured values in its own units. Each candidate uses the same measured pairs as the control. Summary tables also give overall mean absolute error and station win counts.

## Results

Restricting the read path reproduced all 698 frozen salt forecasts and 334 in the truncated series. Both invalid timing injections were rejected. The original and repeat candidate files have identical digests.

Over 11,002 complete-window pairs at 13 conductivity stations the strict refit scored 24.621 µS/cm. Issued error was 54.565, DSM2 56.596 and holding the strict reading 40.878.

In the latest one-day window at 12 stations, 572 pairs gave 30.774 µS/cm strict versus 41.551 issued. For the 81 low readings at five sites, strict error grew from 16.021 issued to 20.640. The original tide and trend method was also worse on that tail.

## Physics

A cleaner issue-time filter changes the gauges represented. There is no evidence of a hydraulic improvement from this change.

## Prediction

Some gains remain, but coverage and low-tail regression both prevent promotion.

## Decision

Look for the same readings in earlier immutable captures. Do not assume the most recent fetch is when a value first became available.

## Limitations

These forecasts span December 2026 and several software releases. Forecasts share targets. Station error is not a measure of water or salt balance. The dates have been studied before, so this is a development check.

The raw frozen station snapshots and issue receipts remain private. No sealed evaluation dates were used.

## Reproduction

Set PYTHONPATH to the repository Python package plus river_memory_20261231 and salt_provenance_20261231 under tools/validation. Generate the original candidates with predict.py on the archived ledger before opening observations.

Use the Dec 31 midnight UTC cutoff and the same private store of station observations. The numerical forecast files are private. Digests are in receipts.json.

Run ablate.py with the Bay ledger file, the frozen file and a new destination. Repeat to a separate destination. Run verify_time.py with the frozen ablations, the store directory and a new output folder.

## Record history

- 2026-12-31 · Registered measurements, controls, mechanisms and decision rules before scoring candidates.
- 2026-12-31 · Look for the same readings in earlier immutable captures. Do not assume the most recent fetch is when a value first became available.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-provenance-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-provenance-20261231.json)
