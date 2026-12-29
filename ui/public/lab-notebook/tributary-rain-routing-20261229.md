# Can an independent junction forecast add the missing water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-routing-20261229.html) · Weather and runoff · 2026-12-29 · completed

Rebuilding Bend flow from the three upstream forecasts helped slightly against the mean in winter. It did not beat the median.

## Question

Do NOAA tributary forecasts explain Bend Bridge without reusing the NOAA downstream forecast?

## Method

Route the three verified QINE inflows and hold the two regulated gauges. Test a simple sum and a fixed one-day transition blend. Test a fitted distributed lag with weights constrained to conserve the inflow and a local runoff term bounded by the intervening area. Compare constant downstream residual with a decaying residual and with upstream storm amplification capped by the drainage area difference. No future Cow, Cottonwood or Battle observations. Compare against unadjusted BDBC1 and held controls explicitly as shared-source trials. Quantify routed peak and volume, not just the mean. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Use all matched daily means. Compare the same issues, station and elapsed verification days with previous-day means and a raw reading held if available. Compare independent forecasts additionally with NOAA mean HEFS and deterministic on exact common coverage and point identity. Also test the HEFS median. Require lower MAE and RMSE over all 14 days and separately week two, no higher day-14 RMSE or 90th percentile absolute error and no gauge over 5% worse than each primary control. Show support counts, timing and total water. Assess 80% interval width and actual coverage where available. Missing data stay missing. Report the real issue support of each baseline. No replacement on exploratory results.

## Results

On 112 winter Bend days fitted routing gave 167.66 m³/s RMSE against 169.31 for the native HEFS mean, 161.76 for the median and 313.53 holding the last reading.

November routing gave 286.41 versus 283.79 for the mean. Direct summation and the half-day blend gave 303.84 and 311.03. Fitted lag reached zero and the storm contribution hit its maximum allowed drainage fraction.

## Physics

The boundary fit does not isolate transit and storage. It signals missing lateral drainage or subdaily timing. The maximum-gain test and fitted trial coincide.

## Prediction

The same-source route did not beat the native river reference consistently across periods or uncertainty controls.

## Decision

Reject the current route replacement. Carry the timing and lateral-volume question downstream.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-routing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-routing-20261229.json)
