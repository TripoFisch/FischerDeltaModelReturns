# Does routing each Bend forecast trace preserve the water that actually reaches Wilkins?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-spill-members-20261229.html) · River ensemble and spill · 2026-12-29 · completed

Routing complete Bend traces before averaging lowered winter error and slightly worsened the fall estimate.

## Question

At a nonlinear spill threshold, does routing each ensemble member before averaging improve the issued discharge forecast?

## Method

Push the archived hourly Bend hydrographs through the previously selected 12-store cascade, separately by member and then by mean input. Compare matched point error, downstream mean loss, member spread and fill or drain volume. Use each Bend member only with its own continuation.

## Measured

Require lower matched hourly RMSE and mean absolute error than direct NOAA and the prior Bend cascade at both sites in both development periods and the reverse check. Require no loss in individual pulse timing, no increase in high-flow misses or false alarms and no loss at day 14 for ensemble guidance. For an uncertainty claim require lower continuous ranked probability score and threshold Brier score, and at least as close to 80% empirical coverage as direct NOAA. No chronological breach, negative flow or unaccounted volume. These tests alone cannot authorize production.

## Results

Winter 2024 hourly RMSE fell from 98.53 to 92.69 m³/s. The fall value rose from 250.55 to 253.01. A deterministic trace produced exactly the same result with either order.

On the earlier 2023 check the mean-input route scored 131.77 and the separate-trace route 130.92. The latter reduced Wilkins error to 94.01 and increased Colusa to 159.51.

## Physics

A winter response with reduced slope above a threshold passes a different volume under a distribution of flows than under its average.

## Prediction

The selected approach improved over direct NOAA in two periods. It did not improve over the previous route at both gauges.

## Decision

Preserve the separate-trace alternative for research without promoting it.

## Limitations

Offline Sacramento River comparisons at Colusa and below Wilkins Slough. Retain 2024 winter and fall as development. Lock the numerical alternatives, forecasts, score definitions and candidate before opening the CDEC-only January and February 2023 reverse check. These are previously studied forecast calendars. No continuous USGS data or protected 2025 observations. Only archived guidance with a documented nominal cycle, valid timestamps and an early source modification proxy is eligible. Original operational delivery and rating revisions are uncertain. No production change.

The numerical tests are isolated research only. No production change. Forecasts share NOAA guidance. A single storm may be counted by several launches.

## Reproduction

Use an isolated workspace and restore the earlier tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_spill.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-spill-members-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-spill-members-20261229.json)
