# How well do ensemble forecasts describe day-14 uncertainty at high flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-spill-spread-20261229.html) · River ensemble and spill · 2026-12-29 · completed

The nominal 80% forecast bands covered too few readings even when the central estimate got closer.

## Question

Do the high-water probabilities and uncertainty envelopes improve when flow is transported per member?

## Method

Compare full empirical distributions from direct CNRFC and the single-origin routed guidance on common hours. Report empirical 10–90% interval coverage and width, CRPS, high-flow Brier score, 50-percent warning errors, event duration and day-14 results separately. Apply no retrospective spread scaling.

## Measured

Require lower matched hourly RMSE and mean absolute error than direct NOAA and the prior Bend cascade at both sites in both development periods and the reverse check. Require no loss in individual pulse timing, no increase in high-flow misses or false alarms and no loss at day 14 for ensemble guidance. For an uncertainty claim require lower continuous ranked probability score and threshold Brier score, and at least as close to 80% empirical coverage as direct NOAA. No chronological breach, negative flow or unaccounted volume. These tests alone cannot authorize production.

## Results

Day 14 coverage was 20.3%, 50.0% and 64.6% in the three study windows under separate-trace routing. Direct NOAA gave 58.1%, 46.6% and 57.8%.

On the earlier winter check the continuous ranked probability score fell from 77.54 to 72.74 m³/s and the high-water Brier score from 0.116 to 0.038. Winter 2024 day 14 deteriorated from 67.17 to 111.89 m³/s for the probability score.

## Physics

Member flow spread alone does not encompass clock, storage or boundary errors. The width of a band matters along with its coverage.

## Prediction

The selected empirical ranges cannot be treated as reliable 80% probability intervals.

## Decision

Reject the uncalibrated uncertainty ranges for warnings. Test timing, boundary and observation stresses on separate sequences.

## Limitations

Offline Sacramento River comparisons at Colusa and below Wilkins Slough. Retain 2024 winter and fall as development. Lock the numerical alternatives, forecasts, score definitions and candidate before opening the CDEC-only January and February 2023 reverse check. These are previously studied forecast calendars. No continuous USGS data or protected 2025 observations. Only archived guidance with a documented nominal cycle, valid timestamps and an early source modification proxy is eligible. Original operational delivery and rating revisions are uncertain. No production change.

The numerical tests are isolated research only. No production change. Forecasts share NOAA guidance. A single storm may be counted by several launches.

## Reproduction

Use an isolated workspace and restore the earlier tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_spill.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-spill-spread-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-spill-spread-20261229.json)
