# Are inconsistent low velocities just rounded?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-roundoff-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The numbers printed by the station are too coarse for a strict two-percent velocity check in much of the low-flow record.

## Question

Does the stored precision of USGS velocities explain differences between a measured flow and cross-section area times speed?

## Method

Keep original field values in US customary units. Compute half-unit bins from the returned text, and independently test a two-decimal velocity display. Never declare a site faulty on this evidence.

## Measured

Compare nominal and interval consistency, station versus section agreement, rating groups, exact zero entries and repeat visits. Keep derived and measured velocities separate.

## Results

Only 35 of 76 channel measurements closed within 2% using the transmitted speed directly. Allowing half a printed speed step alone explained 63. A half-step plus 2% covered all 76, including four reported zeros.

All 14 simultaneous components passed the original two-percent test. Only 21 of 62 single-channel records did. Three same-visit repeat pairs separated by 27 to 104 minutes showed flow changes up to 8%.

Interpolation velocity error was 0.0322 m/s against the printed value and 0.0307 m/s against the rounding interval on 62 single-channel measurements.

## Physics

Much apparent nonclosure is consistent with numeric precision. This does not establish that instruments were accurate.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Preserve the original readings and pairing. Do not discard low velocities solely because area times the printed speed misses flow.

## Limitations

Displayed precision is not a confidence interval or a field calibration. Reported Poor ratings remain visible. Differences between sweeps include actual changes in water.

## Reproduction

Follow README.md in tools/validation/delta_flood_onset_20261230. Fetch the channel and visit records, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all nine result files.

## Record history

- 2026-12-30 · Registered after observing four 0.00 readings and weak two-percent closure. The interval checks and repeat-visit differences have not been computed.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 91 ambiguity, 650 geometry and 70 split checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-roundoff-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-roundoff-20261230.json)
