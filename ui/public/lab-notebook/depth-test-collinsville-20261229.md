# What explains the five-day miss at Collinsville?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-test-collinsville-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The first two tides were too fresh at Collinsville on October 18. Shifting the entire forecast clock did very little.

## Question

Was October 18 mostly a wrong average level, a mistimed tide or a missed change propagating from the other reaches?

## Method

Use only the three development issues. Hold the original station estimate and simulated field fixed. For days one to five, days eight to fourteen and all fourteen days at Collinsville, Mallard, Port Chicago, Sherman Island and Antioch inspect the launch-level shift, prelaunch and synthetic tidal range and travel clocks. Record a comparison before any label-based shift and retain no post-launch value as a predictor.

Decompose squared residuals on actual observed quarter hours into successive 25-hour group means and within-group residuals with a final partial block. Estimate the common-amplitude and phase component within each band from a simultaneous astronomical regression with a linear mean trend. Sweep integer offsets within ±3 hours on one fixed interior mask. The sweep is a retrospective bound only, never included as a forecast. Test ±15 minutes and ±3% observation scaling separately. Recompute stronger and weaker controls on the same masks.

Test signed progression of model error across the nominal main channel and the nearest earlier higher and lower end members. Include path lengths and approximate travel bounds. Identify uncertainty if observed support or clocks differ. Report whether the five-day discrepancy is present at multiple gauges rather than attributing a source without evidence.

## Measured

Keep causal, conditional and hindsight diagnostics separate. Compare the five-day loss to the archived DSM2 reference only on its exact station support. Flag the explanations as uncertain if no dominant mechanism is present, if timing gain is smaller than a plausible meter perturbation, or if a regional inference cannot be supported.

## Results

On the 471 common readings in the first five days the corrected error was 1,410 µS/cm, compared with 1,242 for the archived QUAL reconstruction. The unadjusted hydraulic field scored 1,236. The launch correction began at −1,513 and the first two complete 25-hour blocks averaged −1,887 and −1,321 relative to observations. Mean differences across blocks accounted for 59.3% of squared error.

The fitted twice-daily phase was early by about one minute. With identical support across a ±3 h search, an optimal 15-minute shift lowered RMS from 1,433 to 1,430. The daily component was about 45 minutes early, so a single time shift cannot fix both. Changing the measured scale by ±3% gave errors of 1,291 and 1,553, much larger changes than the clock search.

The nearest measured end members at launch were Montezuma Slough and Antioch. The estimated two travel times were 12.72 and 13.69 hours. Mallard also started too fresh, but Antioch and Sherman Island were much closer by the second 25-hour block. Port Chicago had an opposite launch adjustment of +3,420.

## Physics

The initial level explains more of the miss than a uniform phase error. The pattern does not identify whether the source was the hydraulic field, recent inflow, retention, instrument depth or a combination.

## Prediction

Retrospective shifts and modified readings are diagnostics only. No forecast was selected from that search.

## Decision

Test alternatives to the initial correction and a change to the shape of the tide independently, on the original three dates only.

## Limitations

Neither changing a verification sample nor optimizing its clock can be used to promote a forecast. Bed elevations and routes use the model’s registered station assignment and do not certify which channel carried the water.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test alternatives to the initial correction and a change to the shape of the tide independently, on the original three dates only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-test-collinsville-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-test-collinsville-20261229.json)
