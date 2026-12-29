# Can an ensemble of lunar windows follow a changing tidal response?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-history-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Averaging several months of tidal estimates did not protect weak weeks.

## Question

The riverine tide is modulated both by small astronomical companions and by local flow. A single fixed observation window favors one timescale.

## Method

Use fixed 21, 28, 35, 42 and 56 day histories ending at issue. Compare uniform, median and doubled-recent weights with the operational reference and the same last-day level. Test a robust regression of 28-day currents with a Huber influence bound and no clipping of scored observations. Include a causal one-day embargo.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

For 43 paired 2024 cases the arithmetic mean, median and recent-weighted alternatives average 170.22, 170.17 and 169.49 m³/s. The original clock averages 200.63 on that subset.

In 2026 the three averages give 179.53, 178.70 and 179.13 versus 211.96 m³/s. All three have weeks more than 15% worse. The robust single-window fit gives 171.36 on 45 cases and 173.59 on 72, with a largest ordinary weekly loss of about 15.8%.

## Physics

Nearby window lengths share most of their data. Their errors can move together during rapid changes.

## Prediction

The alternatives often beat a short fit over the full horizon. The largest individual losses persist even with robust weighting.

## Decision

Keep individual comparisons for uncertainty work. Reject a straight multi-window replacement.

## Limitations

The robust fit downweights large training residuals. Verification retains reported values and flags. No reading is labeled an instrument failure.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-history-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tide-history-20261229.json)
