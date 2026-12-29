# Can a station's prior errors select a reliable temperature anchor?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-confidence-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Repeated clock errors are worth separating from abrupt failures.

## Question

Can we preserve the benefit of smoothing unusual starts without suppressing real river changes?

## Method

At each start use the preceding seven days of hourly records with the daily and semidiurnal cycles removed. Test the last 25-hour median when the most recent three-hour level is isolated from the preceding 22 hours by more than three normalized median absolute deviations, with 0.1°C scale floor. Separately use the previous seven non-overlapping daily residual differences at the same hour to detect a recurrent offset from the prior daily median, shrink by a typical absolute deviation and subtract only the remaining signed median bias. As an alternative estimate the one-day bias from 28 prior observed solar forecast errors matured by issue, median shrunk by its median standard error. Require 14 valid completed prior days. Same estimator for every station. Retain all targets and poison future inputs.

## Measured

Require all delta-thermal-anomalies gates against solar. Show changes without the most influential station, and show the paired thermal classification separately. A gain in daily temperature does not imply more reliable fish guidance.

## Results

The same-hour adjustment improved interior temperature by 0.57% but missed the day-14 river requirement. Completed one-day errors improved overall river and interior results by 0.70% and 0.14%.

The completed-error method lost on a spaced check. Isolated-event handling raised interior error 0.12%.

## Physics

Available forecast residuals include both model bias and real weather differences.

## Prediction

One partial season cannot separate the contributions reliably.

## Decision

Test the two biases separately and together in additional years.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Test the two biases separately and together in additional years.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-confidence-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-confidence-20261228.json)
