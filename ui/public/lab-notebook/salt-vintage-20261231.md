# Can prior gauge archives resolve uncertainty at the nominal model start?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-vintage-20261231.html) · Forecast scoring · 2026-12-31 · completed

Earlier saved measurements restored both Delta salinity sites. The latest low-conductivity readings still got worse.

## Question

How much of the salinity result survives earlier immutable readings and the latest forecast window?

## Method

When the current capture does not show a reading by the nominal start we search up to four previous snapshots within three days, keeping only verified rows acquired by that start. Refitting requires a last reading no more than six hours old.

Compare columns marked nominal and nominalHold for the strict station cutoff. Other components use histories available at publication on the same subset. The separate capture tables show the larger publication-time cohort.

## Measured

Median across stations of each station’s root mean square error against measured values in its own units. Each candidate uses the same measured pairs as the control. Summary tables also give overall mean absolute error and station win counts.

## Results

At two Delta salt sites with 1,704 full-window pairs, strict tide and slow trend scored 0.520 PSU. Issued error was 2.814, DSM2 2.838 and holding the strict reading 0.863. For 96 pairs in the newest one-day window the respective values were 0.396, 0.626, 3.003 and 0.525.

On 12,887 full-window pairs from 23 conductivity sites the strict estimate scored 25.130 µS/cm versus 79.757 issued and 46.676 strict persistence. On the newest 788 pairs at 21 gauges it scored 33.662 versus 28.906 for strict persistence.

At the latest six low-end conductivity sites 83 pairs gave 40.074 µS/cm strict versus 34.869 issued. The one non-Delta salinity site also failed the later high-end check.

## Physics

Recovering a prior station snapshot establishes station availability only. It cannot establish the vintage of every upstream driver or improve channel salt balance.

## Prediction

The salinity signal survives a stricter station cutoff. Conductivity performance against a constant reading is sensitive to station support and event type.

## Decision

Keep the issued model. Test tide and trend separately with the same recovered-history cutoff.

## Limitations

These forecasts span December 2026 and several software releases. Forecasts share targets. Station error is not a measure of water or salt balance. The dates have been studied before, so this is a development check.

The raw frozen station snapshots and issue receipts remain private. No sealed evaluation dates were used.

## Reproduction

Set PYTHONPATH to the repository Python package plus river_memory_20261231 and salt_provenance_20261231 under tools/validation. Generate the original candidates with predict.py on the archived ledger before opening observations.

Use the Dec 31 midnight UTC cutoff and the same private store of station observations. The numerical forecast files are private. Digests are in receipts.json.

Run vintage.py with the Bay ledger, frozen candidate file and a new empty folder. Run verify_time.py separately on capture.jsonl and vintage.jsonl using the store directory and different new output folders.

## Record history

- 2026-12-31 · Registered measurements, controls, mechanisms and decision rules before scoring candidates.
- 2026-12-31 · Keep the issued model. Test tide and trend separately with the same recovered-history cutoff.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-vintage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-vintage-20261231.json)
