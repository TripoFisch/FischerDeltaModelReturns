# How often do forecasts capture the right high-water pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-spill-events-20261229.html) · River ensemble and spill · 2026-12-29 · completed

Examining separate pulses reverses the interpretation of some whole-window timing errors.

## Question

Can a better hourly flow estimate recover individual crests without hiding a missed wave in a different storm?

## Method

Use non-overlapping windows around each observed high-flow episode from the earlier daily training threshold. Count detected, missed and false high hours, missed and false episodes, matched arrival errors, peak magnitude error, edge-truncated events and the longest consecutive exceedance. Preserve the prior whole-window maximum for comparison.

## Measured

Require lower matched hourly RMSE and mean absolute error than direct NOAA and the prior Bend cascade at both sites in both development periods and the reverse check. Require no loss in individual pulse timing, no increase in high-flow misses or false alarms and no loss at day 14 for ensemble guidance. For an uncertainty claim require lower continuous ranked probability score and threshold Brier score, and at least as close to 80% empirical coverage as direct NOAA. No chronological breach, negative flow or unaccounted volume. These tests alone cannot authorize production.

## Results

For ensemble mean predictions in fall 2024, four of seven supported Colusa pulse windows reached high flow. Mean peak timing error was 16.29 hours for the selected method against 19.71 for direct NOAA.

The 2023 check detected all three Colusa pulses but timing error increased from 9.33 to 14.67 hours. Combined false high hours fell from 625 to 168 while missed hours rose from zero to eleven.

## Physics

A single maximum over two weeks can switch storms. Multiple overlapping launches also represent the same crest more than once.

## Prediction

Wilkins had no complete events meeting the fixed prominence requirement. Its crest timing remains unverified.

## Decision

Keep arrival, amplitude, event duration and missed windows separate. Retain the threshold and record the missing timing evidence.

## Limitations

Offline Sacramento River comparisons at Colusa and below Wilkins Slough. Retain 2024 winter and fall as development. Lock the numerical alternatives, forecasts, score definitions and candidate before opening the CDEC-only January and February 2023 reverse check. These are previously studied forecast calendars. No continuous USGS data or protected 2025 observations. Only archived guidance with a documented nominal cycle, valid timestamps and an early source modification proxy is eligible. Original operational delivery and rating revisions are uncertain. No production change.

The numerical tests are isolated research only. No production change. Forecasts share NOAA guidance. A single storm may be counted by several launches.

## Reproduction

Use an isolated workspace and restore the earlier tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_spill.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-spill-events-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-spill-events-20261229.json)
