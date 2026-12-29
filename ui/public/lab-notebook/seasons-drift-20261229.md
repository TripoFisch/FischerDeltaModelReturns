# Can seasonal thermal memory beat a fixed summer decay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-drift-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

Extending the recent water trend increased the pooled error. A longer fading offset was more promising.

## Question

Would cold-season temperatures benefit more from continuing a recent slow drift or from a persistent water-mass offset?

## Method

Leave the previous four harmonic periods and fitted amplitudes unchanged. Compute each completed local residual day’s mean when at least 80% is present. Calculate the spatially independent within-site median slope of those means over all valid pairs at least three days apart. Freeze this robust slope in degrees Celsius per day at launch. If fewer than seven days are supported do not estimate the slope.

Compare two fixed alternatives to mixed_relax without weather input. First, hold the last day’s residual instead of exponentially forgetting it. Second, start with that same residual and continue the estimated slope with a 72-hour decay on its rate. Add three times the daily slope multiplied by one minus exp(−lead/72) to the persistent residual. This bounds the long-run drift by three extra days of the prelaunch slope. Do not tune the time constant from these records.

To isolate slow thermal memory from a true seasonal tendency, retain a third local control equal to the unmodified fit plus the current residual with a one-week decay. Track slow error in observed daily means separately from within-day fluctuations. Use the warm and cold tail measures and issue coverage from the frozen summer comparison.

## Measured

The slope-continuation formula is primary. Require improvement over mixed_relax on matched bins in each season, at both stations overall, and no 0.1°C site/issue or season-level late-lead increase. Also compare against every earlier simple control. Treat other choices as exploratory, irrespective of rank.

## Results

The bounded slope method missed by 3.051°C, compared with 2.475°C for the 48-hour filter. The largest individual increase was 1.349°C. Keeping the last residual fixed gave 2.574°C.

A one-week decay lowered pooled error to 2.323°C. The autumn and spring errors both improved. The pooled gain persisted after omitting any one launch and across every registered sensitivity.

Only four of eight forecasts improved. The March 29 feeder error rose from 1.448 to 1.658°C. The 0.210°C increase exceeded the 0.1°C guard.

## Physics

The later temperature can reverse an earlier trend. A slowly fading offset is a thermal memory hypothesis and does not identify a cause.

## Prediction

Neither the primary slope method nor the week-long alternate passes all the preregistered checks.

## Decision

Reject slope extrapolation. Keep the longer-memory option as a comparison in physically driven tests.

## Limitations

The residual can contain a tide-stage error, freshwater pulse, sensor drift or synoptic weather. A low-frequency fit is not a direct measure of the season’s temperature trend.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject slope extrapolation. Keep the longer-memory option as a comparison in physically driven tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-drift-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-drift-20261229.json)
