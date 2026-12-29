# Can the three named weirs replace the winter discharge correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-spill-weirs-20261229.html) · River ensemble and spill · 2026-12-29 · completed

Routing from Butte City and subtracting the named weir flows improved greatly over ignoring the bypasses but trailed the previous Bend route.

## Question

Can we use a forecast at Butte City and the three forecast bypasses to follow how much water remains in the Sacramento main stem?

## Method

Start downstream of the main upstream tributaries. Subtract only the issued Moulton and Colusa exports before Colusa and Tisdale before Wilkins. Use official forecast means without pairing unlabeled ensemble columns across sites. Compare no subtraction, a point-delay convention and a spread over several arrivals. Test a one-kilometer ambiguity at the Butte City origin and log requested spill beyond available flow.

## Measured

Require lower matched hourly RMSE and mean absolute error than direct NOAA and the prior Bend cascade at both sites in both development periods and the reverse check. Require no loss in individual pulse timing, no increase in high-flow misses or false alarms and no loss at day 14 for ensemble guidance. For an uncertainty claim require lower continuous ranked probability score and threshold Brier score, and at least as close to 80% empirical coverage as direct NOAA. No chronological breach, negative flow or unaccounted volume. These tests alone cannot authorize production.

## Results

Explicit spill reduced early winter 2024 RMSE from 382.03 to 142.53 m³/s versus 98.53 from the Bend mean. Fall error fell from 312.54 to 281.85 and the earlier winter from 297.06 to 162.39.

A slower route reached 140.39 in the first winter. Spreading the wave produced 141.48. Shifting Butte City one kilometer changed the explicit error by less than 0.4. No explicit spill demand exceeded available water.

## Physics

The named exports are large physical terms. A forecast at one main-stem point and adjusted weir forecasts can still leave missing lateral exchange or timing errors.

## Prediction

Good numerical closure did not recover the better two-reach estimate from Bend.

## Decision

Reject substitution of the explicit route. Investigate measured tributary and main-stem budgets before changing the connection law.

## Limitations

Offline Sacramento River comparisons at Colusa and below Wilkins Slough. Retain 2024 winter and fall as development. Lock the numerical alternatives, forecasts, score definitions and candidate before opening the CDEC-only January and February 2023 reverse check. These are previously studied forecast calendars. No continuous USGS data or protected 2025 observations. Only archived guidance with a documented nominal cycle, valid timestamps and an early source modification proxy is eligible. Original operational delivery and rating revisions are uncertain. No production change.

The numerical tests are isolated research only. No production change. Forecasts share NOAA guidance. A single storm may be counted by several launches.

## Reproduction

Use an isolated workspace and restore the earlier tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_spill.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-spill-weirs-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-spill-weirs-20261229.json)
