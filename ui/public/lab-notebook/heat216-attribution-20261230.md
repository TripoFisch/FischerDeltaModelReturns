# Do tracked water origins help more than plain averaging?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-attribution-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A simple average of nearby slow changes did nearly as well as weighting by the water source. The small advantage of source weighting did not survive changing which dates we scored.

## Question

Did the earlier gain come from shared water, using a mean rather than a median, or simply averaging irregular forecasts?

## Method

Water-source markers classify inputs, not outlet residence or actual exchange. A plain mean control and deliberately mismatched source histories can separate the aggregation choice from the proposed mechanism.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

The error averaged 0.50966°C with source overlap, 0.51111°C with a simple mean, 0.52941°C with a median and 0.51797°C with the replacement control. Errors for the earlier local estimate and holding were 0.54180°C and 0.84688°C.

In week two, source weighting and the simple mean scored 0.59218°C and 0.59328°C. The available portion of day 14 scored 0.69604°C and 0.70026°C respectively, against 0.77713°C locally.

Of 719 nonidentity assignments, 175 equalled or beat the actual sources overall and 249 did so in week two. Removing either August 19 or October 18 reversed the advantage over arithmetic pooling.

## Physics

A shared regional temperature signal can explain most of the reduction. The source permutation gives little evidence that following shared water specifically caused the gain.

## Prediction

The simpler method merits further testing. The extra weighting adds too little stable benefit to justify tracking origins for this purpose.

## Decision

Reject the extra source weighting for point temperature forecasts. Continue research with the arithmetic control.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The assignments are related sensitivity tests. They do not represent independent forecasts.

## Reproduction

Use the private reconstruction commands in the guide and check each source receipt. From the repository root run python -I tools/validation/heat216_margin_20261230/judge.py attribution to recheck paired reductions, control errors, omissions and decision gates using the public evidence.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:25:44.419166+00:00.
- 2026-12-30 · Reject the extra source weighting for point temperature forecasts. Continue research with the arithmetic control. Recorded at 2026-12-30T15:36:58.501703+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-attribution-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-attribution-20261230.json)
