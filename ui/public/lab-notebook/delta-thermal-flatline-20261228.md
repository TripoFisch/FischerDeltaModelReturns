# Can an intake flag a stuck reading without relying on subsequent recovery?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-flatline-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

A narrowly defined abrupt plateau identified the Freeport start without broad smoothing.

## Question

Could issue-time checks avert a 14-day forecast dominated by a sustained jump?

## Method

Predeclare a portable screen on every one of the twelve streams using only hourly values before issue. Flag at least six equal consecutive hourly readings after a step larger than 2°C and six normalized median absolute deviations of prior hourly changes, using the existing 0.1°C floor. Keep the earlier week available and require at least 96 earlier hours. Compare de-cycled prior-day median recovery, a reconstruction from the preceding complete hour and fitted prior-week cycles, and a forecast carried forward from the corresponding previous solar issue on available leads. Carry the pre-jump estimate for any remaining lead. Also test 3 and 12 hours, jumps of 1°C and 3°C, and missing data. No new sensor input.

## Measured

Require identical original observations and verification masks. Check all overall, group, spaced, station, tail and range results. Report any unaffected groups and number of independent events. Keep a single event as a research safeguard only and distinguish it from general forecast skill.

## Results

Six identical recent readings after an extreme jump flagged just July 15 at Freeport. Three and twelve readings, or one and three degree minimum jumps, found the same issue. Disallowing the single gap missed it.

The previous clean cycle reduced inflow daily RMSE from 1.2273 to 1.0972°C and day-14 error from 1.5568 to 1.4509°C. No interior prediction changed.

## Physics

The rule uses preceding data and preserves every verification reading. One anomaly cannot establish a general fault rate.

## Prediction

The full benefit depends on one known event.

## Decision

Retain as a local data-quality experiment. Require repeated independent evidence for operational use.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain as a local data-quality experiment. Require repeated independent evidence for operational use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-flatline-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-flatline-20261228.json)
