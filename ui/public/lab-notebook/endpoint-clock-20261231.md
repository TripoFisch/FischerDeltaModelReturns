# Does the archived DSM2 flow already average two solver steps?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/endpoint-clock-20261231.html) · Forecast scoring · 2026-12-31 · completed

The primary DSM2 reference already has the same five-minute flow weighting as Sturgeon. Its second sensitivity smooths it again. The original benchmark numbers stand.

## Question

Do the channel flow endpoints equal instantaneous DSM2 discharge or a time average of the two bracketing solver records?

## Method

Compare the ten archived channels at each end over six previously examined starts. Check channel IDs, hydraulic lengths, computation-point order, timestamps and elevations in consistent units. Reproduce the actual prior station projections at their original stored precision before interpreting the clock.

Compare five fixed temporal conventions to the stored channel flow without looking at measured gauges. For every reading allow only the half-spacing of each original float32 column propagated through that rule and float64 arithmetic roundoff.

## Measured

Endpoint rate discrepancies and rounding-enclosure failures on hydraulic and earlier scoring clocks. The actual observed station masks and truth series are not needed for this arithmetic test.

## Results

Only 60% current and 40% preceding instantaneous flow explained every endpoint. Across 483,000 comparisons the maximum mismatch was 0.000177 m³/s and all fell within their rounding envelope. The same result held at all 160,960 endpoints on the 15-minute scoring clock.

Treating the instantaneous and published end rates as identical left 450,588 discrepancies outside that envelope. The RMS difference across all endpoints was 9.985 m³/s. Equal temporal averaging left 450,563 discrepancies and a 2.496 m³/s difference. The maximum absolute water-level difference was 0.00000112 m.

Both the unchanged channel flow benchmark and the second smoothing sensitivity reproduce the earlier archived station arrays exactly. No score received a replacement reading. No measured or new station data were retrieved.

## Physics

Sturgeon’s primary step rates and the matching DSM2 channel flows already represent the same weighted interval. The stored levels describe the ending instant. The additional sensitivity previously called weighted applies the same filter a second time, equivalent to 36%, 48% and 16% of the current and two earlier instant flows within storage roundoff.

## Prediction

This is a convention check, not a change in predictive accuracy. It corrects the snapshot assumption in prospect-reference and the registered branch-storage and branch-dynamics plans. The primary scores and the separate time-smoothed sensitivity retain their actual numerical definitions.

## Decision

Preserve channel flow as the primary matched comparator. Describe weighted as additional smoothing. Keep the independent instantaneous computation points available for a local position test.

## Limitations

The result applies to these ten channels, the six opened clock ranges and the verified November 19 source only. It does not establish the convention of other archives, fields, published station products or models. The readings overlap and are a deterministic storage test.

## Reproduction

Run clock_compare.py ARCHIVE_BASE REFERENCE NEW_FOLDER with the prospect-reference source and original controlled predictions. Copy only receipt.json and three tables, then run clock_compare.py without arguments.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Preserve channel flow as the primary matched comparator. Describe weighted as additional smoothing. Keep the independent instantaneous computation points available for a local position test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/endpoint-clock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/endpoint-clock-20261231.json)
