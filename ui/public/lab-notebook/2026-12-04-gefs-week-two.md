# Filling missing week-two weather with GEFS

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/2026-12-04-gefs-week-two.html) · Weather and runoff · 2026-12-04 · completed

The 31-member weather archive reaches beyond day 14, but full GEFS rain worsened this runoff forecast. The observed-rain oracle also failed, exposing a runoff-physics problem.

## Question

Does supplying actual week-two forecast rain improve the fixed runoff model compared with its missing-weather tail?

## Method

Froze the November 17 00:00 UTC GEFS issue, an 08:00 UTC origin, 336-hour evaluation, five catchments and unchanged runoff physics.

Compared full GEFS against the same first week followed by missing weather explicitly substituted with zero; also ran observed-future-rain as a diagnostic oracle and pre-origin flow persistence.

Retained the original retrospective initialization result. A separately declared sensitivity replaced the incomplete Stage IV antecedent day with earlier-issued GEFS rain, removing the identified four-hour look-ahead.

## Measured

Matched Dry Creek hourly flow errors, native daily rainfall RMSE and CRPS, full routed water budgets, member interval coverage and width, and source availability evidence.

## Results

After correcting the antecedent leak, full-window flow RMSE was 16.619 m³/s with full GEFS, 5.687 with the zero tail, 30.816 with observed-future rain and 0.818 with persistence (285 of 336 hours).

Week-two flow RMSE was 20.586, 0.117, 0.127 and 0.124 m³/s respectively on 164 of 168 hours.

Week-two ensemble mean rainfall was too wet in all five catchments. Daily rainfall RMSE worsened in all five and daily CRPS in four.

The nominal central 80% flow range covered about 85.4% of supported week-two observations, but its mean width was 37.37 m³/s against a roughly 0.375 m³/s observed peak. Coverage alone was not useful calibration.

## Physics

Improved weather availability and missing-data accounting. Runoff response remains physically suspect; the oracle's failure is evidence that weather alone cannot fix it.

## Prediction

Failed this quality gate. More complete weather did not improve the tested flow prediction.

## Decision

Keep collecting GEFS and retain it as a research/shadow input. Do not promote the failed raw-weather/runoff combination.

## Limitations

This is a reconstructed forecast, captured later, not proof of an operationally issued November forecast.

Five areas are correlated and two select the same GEFS cell. Missing gauge hours limit whole-storm peak and recession claims.

The original retrospective run remains in the record; it must not be relabelled causal.

## Reproduction

Use tools/validation/gefs_weather/README.md and the two frozen plans. Preserve original and corrected-antecedent result files separately; use retained input hashes and native source receipts.

## Record history

- 2026-12-04 · Retrospective notebook write-up from the existing report and retained evidence. The experiment date and any original frozen declarations are separate from this write-up; no new run is claimed.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/2026-12-04-gefs-week-two.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/2026-12-04-gefs-week-two.json)
