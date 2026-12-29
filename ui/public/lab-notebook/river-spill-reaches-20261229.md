# Does a different travel law in each reach carry the pulse more faithfully?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-spill-reaches-20261229.html) · River ensemble and spill · 2026-12-29 · completed

Making the lower reach faster helped some periods. No single travel law resolved both sites.

## Question

Can matching a slow upper pulse spread with a faster downstream front improve both forecasts?

## Method

Route each Bend member through the same upper cascade, then replace the second reach by a section-based moving front or a wide-channel wave. Compare an equal-speed distributed route and a slower upper overbank path under the same pre-existing winter lateral relationships.

## Measured

Require lower matched hourly RMSE and mean absolute error than direct NOAA and the prior Bend cascade at both sites in both development periods and the reverse check. Require no loss in individual pulse timing, no increase in high-flow misses or false alarms and no loss at day 14 for ensemble guidance. For an uncertainty claim require lower continuous ranked probability score and threshold Brier score, and at least as close to 80% empirical coverage as direct NOAA. No chronological breach, negative flow or unaccounted volume. These tests alone cannot authorize production.

## Results

The empirical volume front changed fall Wilkins RMSE from 182.49 to 181.64 m³/s and the wide-channel front reached 181.50. In winter both increased that station's error.

The earlier check favored distributed timing at 127.87 m³/s pooled. It produced 100.46 in winter 2024, above the selected 92.69. Parallel upper transport gave 129.37 on the earlier check.

## Physics

Local storage can slow and spread a pulse, but net tributary gains and bypasses still control the mean level.

## Prediction

The apparent best rule depended on the storm window. The earlier comparison was not used to change the selection.

## Decision

Keep the reach variants as controls and retain current production timing.

## Limitations

Offline Sacramento River comparisons at Colusa and below Wilkins Slough. Retain 2024 winter and fall as development. Lock the numerical alternatives, forecasts, score definitions and candidate before opening the CDEC-only January and February 2023 reverse check. These are previously studied forecast calendars. No continuous USGS data or protected 2025 observations. Only archived guidance with a documented nominal cycle, valid timestamps and an early source modification proxy is eligible. Original operational delivery and rating revisions are uncertain. No production change.

The numerical tests are isolated research only. No production change. Forecasts share NOAA guidance. A single storm may be counted by several launches.

## Reproduction

Use an isolated workspace and restore the earlier tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_spill.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-spill-reaches-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-spill-reaches-20261229.json)
