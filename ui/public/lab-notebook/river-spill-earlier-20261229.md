# Which pulse and bypass methods still work on the earlier winter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-spill-earlier-20261229.html) · River ensemble and spill · 2026-12-29 · completed

An earlier winter confirmed a large gain over direct NOAA for two-week flow. The shorter comparison was level.

## Question

Does the jointly frozen option improve the previous route and direct NOAA across another wet winter?

## Method

Freeze one 14-day candidate by minimax pooled error ratio against direct NOAA across the two 2024 windows, then compare all alternatives in January and February 2023 using CDEC gauges and the same NOAA source, masks and lead times. Include matched nine-day deterministic and 14-day ensemble checks, persistence, every issue and leave-one-issue-out effects.

## Measured

Require lower matched hourly RMSE and mean absolute error than direct NOAA and the prior Bend cascade at both sites in both development periods and the reverse check. Require no loss in individual pulse timing, no increase in high-flow misses or false alarms and no loss at day 14 for ensemble guidance. For an uncertainty claim require lower continuous ranked probability score and threshold Brier score, and at least as close to 80% empirical coverage as direct NOAA. No chronological breach, negative flow or unaccounted volume. These tests alone cannot authorize production.

## Results

All eight weekly 2023 launches were available. Combined hourly 14-day RMSE was 130.92 m³/s with separate-trace routing, 164.88 direct and 317.04 held. Day 14 alone improved from 257.00 to 195.66.

The pooled gain over direct NOAA remained above 11.9 m³/s when omitting each issue. In the nine-day deterministic test the route scored 100.51 against 100.39 direct.

## Physics

Previously measured channel geometry and a pre-existing response to winter flow transferred without re-estimating the parameters on this calendar.

## Prediction

This is a reverse-time check in an earlier studied period. Shared weather, missed high water and timing losses block any broad superiority claim.

## Decision

Retain research status and pursue independent storm sequences and better intervals.

## Limitations

Offline Sacramento River comparisons at Colusa and below Wilkins Slough. Retain 2024 winter and fall as development. Lock the numerical alternatives, forecasts, score definitions and candidate before opening the CDEC-only January and February 2023 reverse check. These are previously studied forecast calendars. No continuous USGS data or protected 2025 observations. Only archived guidance with a documented nominal cycle, valid timestamps and an early source modification proxy is eligible. Original operational delivery and rating revisions are uncertain. No production change.

The numerical tests are isolated research only. No production change. Forecasts share NOAA guidance. A single storm may be counted by several launches.

## Reproduction

Use an isolated workspace and restore the earlier tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_spill.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-spill-earlier-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-spill-earlier-20261229.json)
