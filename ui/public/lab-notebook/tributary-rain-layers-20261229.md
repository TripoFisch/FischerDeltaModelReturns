# Do separate low-flow, storm and operations errors need different corrections?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-layers-20261229.html) · Weather and runoff · 2026-12-29 · completed

Correcting the initial discharge did little to fix the subsequent flood.

## Question

Can pre-event bias correction improve forecasts on both shoulders of the hydrograph without moving the actual pulse?

## Method

Test conventional 24-hour additive anchoring and a slower 3-day blend of that correction, then separate forecast base flow from excess water, correct the base alone using prior observed discharge and test a log-amplitude correction of the storm component limited to the initial forecast. Evaluate each point and the mainstem separately. Do not combine improvements after scoring. All candidates share native NOAA inputs. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Use all matched daily means. Compare the same issues, station and elapsed verification days with previous-day means and a raw reading held if available. Compare independent forecasts additionally with NOAA mean HEFS and deterministic on exact common coverage and point identity. Also test the HEFS median. Require lower MAE and RMSE over all 14 days and separately week two, no higher day-14 RMSE or 90th percentile absolute error and no gauge over 5% worse than each primary control. Show support counts, timing and total water. Assess 80% interval width and actual coverage where available. Missing data stay missing. Report the real issue support of each baseline. No replacement on exploratory results.

## Results

On 448 winter gauge-days the short-lived ratio trial gave 91.55 m³/s RMSE versus 91.66 for the HEFS mean. Daily anchoring gave 91.67, slow adjustment 92.00 and the base-only trial 92.41.

The ratio case changed November from about 157.01 to 156.99. Its common-support failures include other error measures and long lead.

## Physics

A forecast-base adjustment cannot recover unforecast storm rainfall or arrival times. Errors at the nominal source hour do not persist uniformly.

## Prediction

Small changes in overall RMSE did not lower all primary errors. Even the ratio variant failed the matched checks.

## Decision

Reject these adjustments. Keep the archived native boundaries unchanged.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-layers-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-layers-20261229.json)
