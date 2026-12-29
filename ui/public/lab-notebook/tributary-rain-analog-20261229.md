# Can historical flood shapes replace a single storm rule?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-analog-20261229.html) · Weather and runoff · 2026-12-29 · completed

Joint storm shapes gained on the daily winter rule but did not match the issued river ensemble.

## Question

Could a joint analog approach capture a threshold response missing from independent basin curves?

## Method

Search only 2018–2022 for three-day hydrographs with comparable prior flow, recent trend and rain totals. Keep the most similar complete events in each basin, compare a median profile, inverse-distance mean and a rain-volume-scaled profile. Test a separate analog search on all three creeks together, preserving branch correlation. Retain low-neighbour support, peak and tail failures. These statistical trajectories do not represent conservation equations. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Use all matched daily means. Compare the same issues, station and elapsed verification days with previous-day means and a raw reading held if available. Compare independent forecasts additionally with NOAA mean HEFS and deterministic on exact common coverage and point identity. Also test the HEFS median. Require lower MAE and RMSE over all 14 days and separately week two, no higher day-14 RMSE or 90th percentile absolute error and no gauge over 5% worse than each primary control. Show support counts, timing and total water. Assess 80% interval width and actual coverage where available. Missing data stay missing. Report the real issue support of each baseline. No replacement on exploratory results.

## Results

The November volume-scaled analogue had 164.54 m³/s RMSE and the joint three-basin analogue 173.78, versus 150.78 for the simple daily response.

The order reversed in winter. Scaled profiles reached 148.1 and the joint search 148.6, versus 159.6 for the daily rule and 133.54 for HEFS mean. Day-14 errors for both analogues exceeded the daily model.

## Physics

Matching whole events can represent spatial correlation. The library contains relatively few extreme rain days. The profiles have no closed water budget.

## Prediction

The winter gain against the linear control is not robust across development and long lead. The median and weighted alternatives fail too.

## Decision

Keep the profile diagnostics. Reject the lookup model for forecasts.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-analog-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-analog-20261229.json)
