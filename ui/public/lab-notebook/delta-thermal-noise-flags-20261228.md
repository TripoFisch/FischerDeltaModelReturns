# Would a more robust issue temperature reduce misleading range flags?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-noise-flags-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Smoother starts did not consistently improve range checks.

## Question

Does a robust issue estimate reduce thermal flag errors and large misses even at stations with small mean bias?

## Method

Use exactly the flag definitions and sensitivity margin in delta-thermal-crossings on all alternative issue estimators. Compare inside and outside separately and by lead and group. Report upper-tail absolute error with the unchanged control.

## Measured

Require improved balanced error where both classes have 20 or more station-days. Do not equate an observed range with fish presence or absence.

## Results

The 25-hour correction improved two river checks and three interior checks. The combined outlier rule improved three and two.

Trend adjustment improved no river checks. The full paired tallies preserve missing and near-threshold cases.

## Physics

The temperature interval is a limited habitat indicator.

## Prediction

No consistent change in false or missed warnings was established.

## Decision

Leave the warnings as they are.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Leave the warnings as they are.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-noise-flags-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-noise-flags-20261228.json)
