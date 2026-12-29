# Does the all-station improvement survive less precise inputs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-resilience-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

All 21 original full-window QUAL comparisons survived earlier data cutoffs and both prelaunch scale shifts. Losses outside the matched sites persist.

## Question

How much of the depth-based correction survives a reporting gap, a measurement-scale shift and restrictions on the acceleration of flushing?

## Method

Freeze the internal-wave clock with the variance-weighted saline-end correction and the equal complex harmonic change. Recompute the forecast using only the available part of the launch week if the final six or 24 hours of data are missing. Require 126 covered hours and a last sample within three hours of the effective cutoff. Calculate the held reading at that earlier time. Shift the entire training series by ±3% in separate trials with the original observations still used for verification. Other experiments leave fitting data unchanged and vary verification targets alone by ±3%. Do not reuse archived comparator errors on changed targets.

Re-estimate graph neighbors, daily level shifts, and the astronomical response from the time actually retained. Record changed eligibility and predictions. Include the original and perturbed launch-calendar controls. Compare nominal results to the earlier sealed forecast. Evaluate 14, five and second-week bands, day 14 and each forecast day for the nominal trial.

Investigate three physically different brakes on overcorrection. Impose a minimum one-lunar-day replacement time, prevent a longer-than-five-day memory in the middle of the gradient and only change memory at stations whose modeled and observed levels have a tidal signal larger than the meter tolerance of 3% or 5 µS/cm. Compare the same tide-only control, separate seasonal losses and strong earlier references.

## Measured

Averages alone cannot warrant use. Report margins, missing rows and changes against QUAL on both site groups, relative to the five-day and ramp controls and against a held reading. Flag any changed competitor win and any losses exceeding five percent.

## Results

On the fixed regional mask the main forecast averaged 343 µS/cm at issue, 348 with the last six hours unavailable, and 353 without the last day. At matched sites the corresponding means were 584, 601 and 625. The full-day scenario retained all 21 matched fits and 120 of the original 122 wider fits.

Moving training readings by −3% and +3% gave paired errors of 597 and 595. All 21 remained ahead of historical QUAL. Separately moving verification readings only gave regional errors of 357 and 350. No competitor error was reused for rescaled observations.

The exact last sample was absent in one nominal case and in 41 after a day of delay. The direct delayed-hold comparisons therefore use 121 and 81 cases. The standard archived hold uses the prior study’s definition. Requiring a stronger tidal signal cut losses above 5% from 15 to nine on the 121-case screen, with almost unchanged average error.

## Physics

The input stress tests make reliance on an individual real-time reading less likely. They do not show that historical forcing was available on the issue date.

## Prediction

The narrowest launch margin against QUAL was roughly 12 µS/cm at nominal settings. Repeated wins on the same dates do not estimate future reliability.

## Decision

Use a new independent calendar and a separately verified signal gate before making any operational decision.

## Limitations

Revisions are simulated. A common data loss at all gauges and a scale discrepancy are not all plausible instrument outages. Physics from the historical reconstruction remains present. These inspected launches provide no independent forecast validation.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use a new independent calendar and a separately verified signal gate before making any operational decision.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-resilience-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-travel-resilience-20261229.json)
