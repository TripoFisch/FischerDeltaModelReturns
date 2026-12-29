# What information was available before the forecast clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-test-cutoff-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The history-only tide estimate beat holding the last reading in 64 of 108 transfer cases. Excluding the launch reading changed its average error by less than one µS/cm.

## Question

Can a later station reading change the forecast calculation, and how much coverage and skill survive earlier data cutoffs?

## Method

Inspect the exact publication and historical issue clocks, array digests, metadata and observation masks. Use a separate launch-only folder before predicting. Check the station estimator cannot open the stored observations during fitting. Compare launch fields and station-only predictions to a separate verification process that reconstitutes the historical controls. Test removal of all conductance measurements at and after the nominal launch by enforcing a strictly earlier quarter hour, and separate earlier cutoffs of six and 24 hours. Keep the nominal verification clock and original historical simulation fixed.

At each cutoff retain the available part of the prior week, re-evaluate fit eligibility with the earlier coverage and staleness rules, and calculate different controls for an exact final reading and last finite reading within three hours. Use the same held reference when there is a common station comparison. Never pad missing target samples. Include a control with an independent astronomical extrapolation learned only from the earlier observations and a held 25-hour mean. Verify that no hydraulic field is supplied to this controller.

Use the same earlier three development dates and the same three frozen transfer dates as the direct portability test. Close the forecast files before labels are joined. Measure all periods and adverse late changes. Distinguish hypothetical reporting delays from real provider revisions.

## Measured

Keep diagnostics on the original mask and on the mask with matched local fits, recent hold and observations. No station comparison may be called issue-time verified without a timestamped source receipt. A study passes the software boundary only with correct clocks, unchanged sealed predictions and a denied target read.

## Results

None of the six verification windows shared a target clock. The later starts use some observations from earlier completed windows as history. Thirty test attempts to open disallowed files were blocked during prediction. The nominal held controls agreed wherever matched. Only 107 of 109 transfer cases had an exact launch reading. Cache Slough at Liberty Island on August 19 lacked an eligible astronomical fit.

On 108 comparable periods the history-only error was 409.46 µS/cm against 561.94 for the recent reading and 514.63 for the closing 25-hour mean. The conditional hydraulic adjustment scored 413.36 and five-day fading 408.08 on that same support. First-five-day error for the history-only estimate was 365.49 against 510.19 held. During week two it was 412.80 against 594.34.

Withholding the launch reading gave 409.68 against 540.60 held, with 62 wins. Stopping six hours early gave 413.60 against 592.62 and stopping one day early gave 403.51 against 652.50. Each had 108 comparable cases but the latest usable reading changes with the cutoff.

Moving the observation cutoff back a day lowered the conditional adjustment to 401.08 over 109 stations and starts, still above the 400.34 five-day fade. The hydraulic trajectory remained fixed in all timing checks.

## Physics

The local harmonic estimate uses only earlier station data and calculated celestial positions. Its mean signed error was −114.95 µS/cm on the common sample. A recurring tide cannot predict large changes in salinity delivered by the river.

## Prediction

The software separated the measurements by their physical clocks. The archives do not prove when the readings were delivered, and the reconstructed water calculation may use later forcing.

## Decision

Keep the history-only series as a separate forecast benchmark. Require release-time evidence for every input before describing this as skill in an issued forecast.

## Limitations

Earlier issue simulations cannot prove data actually reached the operator in time. A known model trajectory across the verification period is permitted only in the explicitly conditional study.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the history-only series as a separate forecast benchmark. Require release-time evidence for every input before describing this as skill in an issued forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-test-cutoff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-test-cutoff-20261229.json)
