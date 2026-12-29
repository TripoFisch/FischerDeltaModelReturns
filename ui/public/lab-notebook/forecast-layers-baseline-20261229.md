# Can the bounded vertical profile forecast the next fortnight from earlier tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-baseline-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The bounded twelve-cell column lost to a simple local tide on the average 14-day current and all four well-sampled conductivity differences.

## Question

Does a forecast of the tide and salt gradient let the previously successful conditional profile improve on simpler estimates?

## Method

Fit the seven established water-current constituents M2, S2, K1, O1, M4, N2 and Q1 on days 1–14 only. Keep daily, days 1–5 and days 1–14 errors, plus week two. Benchmark both velocity halves against holding the last pair, their mean, independent lunar fits and the earlier five-term one-hour shear memory law. Benchmark conductivity difference against zero, the last reading, training mean and the same tidal families.

Forecast the lower conductivity at both ends of the reach separately with the same lunar basis. Restrict to physical 1–60,000 µS/cm. Run the earlier 12-cell bounded profile using the predicted mean and gradient, fixed prelaunch pressure, signed stirring and 60-second substeps. Warm up only on prelaunch values. Compare the same model with the prelaunch mean gradient held fixed. Keep a distinct reference using actual target drivers clearly separated from the forecast. No upper reading as a profile forcing.

Issue every candidate for the whole forecast clock. Score RMS at both depths, half-shear, common reversal timing and missing events, opposing flow and conductivity difference on measured targets. Require wins over established controls on every eligible second fortnight before advancing. Keep a digest for each output prior to joining observations.

## Measured

Report paired comparisons with the mean, last value and tidal alternatives. Do not interpret a conditional velocity copied from the observed section mean as a causal baseline. No operational claims or calibration changes.

## Results

Across six station launches, mean issue RMS for the two current halves was 86.21 cm/s for persistence, 20.84 for a seven-component tide, 20.75 with the one-hour shear history and 20.92 for the bounded column.

At Bay Point the measured lower-minus-upper conductivity difference had errors averaging 1,813 µS/cm for the local tide, 1,840 for the earlier mean and 2,162 for the column. Holding the mean gradient gave 2,184.

Mean speed and scalar residuals against the prescribed column means stayed below 1e-10 m/s and 1e-8 µS/cm in every baseline run. This constraint does not test transport of those imposed means.

## Physics

The finite supply limit can remove a real salt difference if the two deeper sensors happen to agree. The fixed pressure height is a proxy for the actual bed.

## Prediction

Current RMS improved over the seven-component tide at two of six launches. The chemistry mechanism failed the transfer rule.

## Decision

Retain the simpler forecast controls. Test which uncertain forcing carries the error and keep this column out of the public model.

## Limitations

All three seasons have previously been used in mechanism development and the two salt sites are separated by several kilometres. There is no independent issued competitor series here.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · The first generator and scorer stopped separately at import order. The next scorer stopped serializing the logical support flag. The issued version moves imports into the dependent methods and serializes a Python boolean. All failed snapshots are linked.
- 2026-12-29 · Retain the simpler forecast controls. Test which uncertain forcing carries the error and keep this column out of the public model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-baseline-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-baseline-20261229.json)
