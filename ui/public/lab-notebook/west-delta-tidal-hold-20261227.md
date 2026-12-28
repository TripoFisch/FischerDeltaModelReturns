# Which Delta stations benefit from remembering the previous tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/west-delta-tidal-hold-20261227.html) · Forecast verification · 2026-12-27 · completed

The two-frequency estimate missed Martinez by 2,637 µS/cm RMS versus 4,150 for Sturgeon and 4,167 for DSM2. At Emmaton the simple repeat scored 825 versus 1,311 and 1,309.

## Question

Are the western Delta misses also visible when a simple tidal boundary predictor is applied directly to each gauge?

## Method

Use the four archived December groups already scored in match.py. For MAL, PCT, MRZ, CLL and EMM reconstruct a measured-only history from unique earlier measurement times contained in those scored rows. Keep no forecasts in the history. Stop on conflicting reading values. With seven days of hourly coverage through the last known hour at least one full hour before each issue, forecast to the actual observation second. Require 90% hourly coverage, no gap over six hours and no interpolation past the last reading. Pair with aligned Sturgeon and DSM2, holding that reading, mean of the preceding 25 hourly slots, previous lunar-day repeat, and M2/K1 as in the Martinez trial.

## Measured

Compare RMSE on common targets through 119 nominal hours, split into 6–23, 24–47 and 48–119 hour targets, by station and by cohort. Record eligibility, subhourly offsets and coverage without adding zeroes for unsupported days. Treat all five as diagnostics, with no stationwise selection or solver change.

## Results

The two-frequency estimate missed Martinez by 2,637 µS/cm RMS versus 4,150 for Sturgeon and 4,167 for DSM2. At Emmaton the simple repeat scored 825 versus 1,311 and 1,309.

At Mallard Island and Collinsville both hydraulic models beat both tidal predictions. The repeated tide was worse than the hydraulic forecasts at Port Chicago.

## Physics

The oscillation is predictable at some gauges. Each gauge-only predictor has no water or salt budget.

## Prediction

The weaker performance at neighboring stations rules out a blanket substitution.

## Decision

Keep local predictors as diagnostics of boundary and transport errors.

## Limitations

History uses earlier timestamps assembled retrospectively. The Dec 11–25 development records overlap. Prior availability at each forecast issue is unverified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep local predictors as diagnostics of boundary and transport errors.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/west-delta-tidal-hold-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/west-delta-tidal-hold-20261227.json)
