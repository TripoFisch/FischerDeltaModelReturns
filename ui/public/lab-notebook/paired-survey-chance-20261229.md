# How well can we predict the chance of an opposing current at new sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-chance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The probability score improved by 18.1% in the Bay and 6.6% elsewhere. The most likely outcome still missed nearly all opposing currents.

## Question

Can the week of paired errors beat each station's own background rate and a direct turning forecast on previously unexamined profiles?

## Method

Freeze the same signed turning method and last prelaunch week of paired errors as before. Fit the prior 21 days for calibration, retain signed errors without recentering and attach them to each forecast minute from a 28-day fit. Count both directions and neither at 2 cm/s per layer. Also retain 1 and 4 cm/s. Deliver the 5th and 95th marginal percentiles. Controls are no opposition, past frequency, holding the last valid scheduled sample if present, direct signed calls, joint tides and independent interaction fit. Report velocity and direction separately. Compare 14 days, five days, daily errors and the final day where at least 80% of targets are present.

## Measured

Use the sum of the three squared probability errors per time, averaged over matched times then equally over stations. Require lower error against the earlier station rate and direct turning calls in both Bay and other stations, no loss above 5% against station frequency, and at least 80% coverage of nominal 90% ranges in both groups. Report reliability by probability bin and by campaign. Reserve a change in warnings for equal or more correct detections without more errors in both groups. No automatic operational change from a profile replay.

## Results

At 2 cm/s, three-way probability error fell from 0.049806 for local frequency and 0.062103 for direct signed calls to 0.040789 in the Bay. Outside the Bay it fell from 0.021290 and 0.024115 to 0.019895. Seven of nine sites improved on local frequency. The largest loss was 1.31% near Hilton Railroad Bridge.

The 90% ranges covered 91.54% of Bay readings and 95.47% elsewhere. Their mean widths were 0.343 and 0.453 m/s. In the below-1% bin we expected 34.4 opposing profiles and saw 39.

Bay first-five-day and day-14 scores were 0.036453 and 0.037747 versus local rates of 0.042138 and 0.054946. Elsewhere the first five days improved from 0.023369 to 0.021933, but the last day was effectively tied at 0.011143 and 0.011144.

Among 476 observed opposing profiles, direct calls found 87 with 167 false calls. Choosing the most likely probability class found nine with nine false calls, all in the Bay. The chance estimate passes its numerical test and fails the warning requirement.

## Physics

The two layers often speed up together. Opposing flow requires a difference between layers large enough to overcome their common motion.

## Prediction

A probability score rewards useful small chances even when a rare event is never the most likely outcome. The distinction matters for warnings.

## Decision

Retain the signed probabilities as a research measure. Test hourly events and fixed alert counts before recommending warnings.

## Limitations

Use only raw weekly records for 28 historical days before each launch, the deployment metadata and tide times computed from the clock. Predict every minute in the next 14 days and save the predictions and their digests before requesting any target week. No later reading enters a fit. This is a replay with a historical instrument survey, not a contemporary issued forecast. There is no comparable DSM2 profile or USGS transverse channel here. Do not use previously opened profile sites or the reserved UWA or USGS periods. Use previously unseen instruments only. Sensor heading and depth-bin filters change the measurement support but give no independent calibration of sensor drift.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/paired-survey-chance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/paired-survey-chance-20261229.json)
