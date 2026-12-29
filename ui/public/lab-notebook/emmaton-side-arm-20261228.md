# Does sampling the Emmaton side channel recover the observed tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-side-arm-20261228.html) · Delta salinity · 2026-12-28 · completed

Reading the Emmaton side channel reduced error in all six runs. Salt peaks still arrived early.

## Question

How much of the error at Emmaton comes from treating a bank instrument as a fully mixed junction?

## Method

Use the branch in the station registry. Project the gauge onto its mapped axis, normalize by arc length and sample at the matching solver distance. Keep original sampling as control and record the two adjacent cell centres to bound spatial uncertainty. No change to salt, flows or correction. Quantify 12.4206 h amplitude and peak time by joint least squares with intercept, trend, 12 h and diurnal constituents on exactly the observed timestamps. Positive time means model peaks late. Require 75% support to interpret tide. Show the raw profile across the bank. Previous four-case probe used older starts so these are repeat checks on new controls, not independent validation.

## Measured

Require no change to the other 42 stations. Promote the sampled position only for this station in local research if whole and week-two RMSE improve in a majority of starts and median absolute timing and amplitude errors both improve with enough observations in at least four starts. No choosing a different cell from the results. Report root mean square error (RMSE), mean absolute error and bias at all 43 sites including eight withheld, exact matching every 15 minutes, minimum 24 readings per comparison, full, 0-48, 48-120, 120-240, 240-336, week two and day 14 hours. Preserve times, water, forcing and holdout, nonnegative tracer and relative budget below 1e-6. Block adoption on any full-run or week-two RMSE regression above 5% on a supported gauge, worsening median paired relative RMSE or loss of aggregate wins over holding on either all sites or the withheld group for whole and week two. Show adverse bands including the last day. No tuning to these results. Only local research promotion.

## Results

The mapped point is 1,002.74 m along the 1,273.15 m model reach. The gauge is 126.64 m off the mapped axis. The terrain grid gives about −5.76 m NAVD88 at the point and below −13 m nearby.

Moving the comparison from the mixed junction cut median paired error by 15.50% across full runs and 14.89% in week two. All six starts improved in both periods. The other 42 station outputs stayed unchanged.

The median absolute timing error fell from 1.77 to 1.62 hours and the amplitude error from 596 to 391 µS/cm. Week-two wins against holding rose from 21 to 23 of 48 at the excluded gauges.

## Physics

The branch distance follows the mapped gauge and leaves the hydraulic and tracer calculation intact. Position explains only part of the timing discrepancy.

## Prediction

The original and projected point both beat holding in two of six full runs. The full-run regional count stayed at 94 of 231.

## Decision

Select the projected point for Emmaton in the joint local replay. Leave the other stations alone.

## Limitations

Use Sturgeon 2.1.3 d4fb95ab plus the registered Franks Tract prior-tide trial. Freeze the cases, observations and historical controls from bay_franks_20261228/receipts.json and native-scores.json (local notebook e9bfa627). Use 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours, Nov 19 at 12 UTC for 332. No information after issue for starting corrections. Eight evaluation sites excluded from the corrections. Every start has been seen. Preserve the protected reserve. Historical forcing can include later reconstruction. Holding uses the latest reading in six hours before issue. No matched DSM2 conductivity prediction here. Report no forecast or production gain from replays.

The side channel is not laterally uniform. Weak tides and two weeks of measurements limit separation of closely spaced constituents.

## Reproduction

Follow reproduce.md in tools/validation/bay_west_delta_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Select the projected point for Emmaton in the joint local replay. Leave the other stations alone.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-side-arm-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-side-arm-20261228.json)
