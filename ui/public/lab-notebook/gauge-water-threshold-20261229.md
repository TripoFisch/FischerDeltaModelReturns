# Does a saline front need an asymmetric model for intrusion and retreat?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-threshold-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

An asymmetric salt predictor offered no general improvement on the ordinary tide calculation.

## Question

Conductivity is positive and the downstream end can approach fresh water for only part of a tide. Symmetric harmonic predictions can cross a physical lower bound.

## Method

Fit square-root and logarithmic 21-day amplitudes and return to the gauge scale, preserving either the estimated level or the latest 25-hour mean. Compare an empirical quantile map between fitted and actual trailing observations as a separate moonshot. No future range or future gauge level as input.

## Measured

Require at least 90% of the prior week and at least 80% of the scoring window on the nominal 15-minute grid. Keep gaps. Test last reading and prior 25 hours on identical samples. Include date and gauge exclusions, strict unflagged targets, gains of ±3%, ±15 minute clock and leave-one-out sensitivity. Show full duration, first five days, second week and day 14. Require lower average and typical station errors in both seasons and years and no >5% weekly or whole-period harm for a general recommendation. Each method must be sealed before verification. Keep all failures and report absent records.

## Results

Against 319.06 µS/cm for the four-component reference, log scale gave 324.59, square root 320.24 and the empirical distribution 337.85 over 142 site-starts.

Restoring a 25-hour reference level gave 322.61 and 320.30. The distribution map won just 66 times against the latest reading and suffered 68 losses over 5% against it.

## Physics

Positive transforms limit impossible concentrations. They cannot establish whether a salt source shifted between tides.

## Prediction

Small gains over the fitted-level four-component result of 321.22 under some treatments do not outweigh the earlier raw reference.

## Decision

Reject as a general replacement. Keep the simpler additive tide as a control.

## Limitations

Four earlier issue dates. These are station-only runs using public observation histories, without an issued DSM2 forecast or transport reconstruction on these dates.

CDEC event sensor 100, all 43 codes from the November supplement. Four earlier 14-day starts on 1 April and 1 September 2017 and 2022 at 08 UTC. No reuse of 2025, protected trials or production data. Use 29 preceding days. Timings are Pacific standard time as encoded by this CDEC source. Include a 24-hour data embargo as a separate forecast. Observations are retrievals from a later archive. No guarantee these grades or values were issued in real time. This is a point estimate. No DSM2 or live solver pairing is asserted.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-water-threshold-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-water-threshold-20261229.json)
