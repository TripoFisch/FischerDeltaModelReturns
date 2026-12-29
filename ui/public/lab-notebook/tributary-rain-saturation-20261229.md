# Does a catchment remember that it is wet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-saturation-20261229.html) · Weather and runoff · 2026-12-29 · completed

Close peak size at Bend masked an error of more than 250 m³/s in one tributary.

## Question

Can explicit wet-up and depletion improve on linear rain conversion?

## Method

Compare three distinct storage hypotheses. Run a predeclared conventional curve number 77 and the drier/wetter variants 59.2/89.3 from the prior Dry Creek example without local optimization, as stress controls only. Fit a variable saturated-area response with threshold calibrated to the historical antecedent discharge and up to two days of rainfall. Separately fit a soil deficit store recharged by storm rain, drained at a fixed rate, whose runoff fraction rises continuously and whose storage is initialized from the prior 14 days of measured flow rank. Constrain every storm conversion to at most supplied rainfall and route quick flow separately from the discharge recession. No future observation or daily reanalysis in evaluation. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Use all matched daily means. Compare the same issues, station and elapsed verification days with previous-day means and a raw reading held if available. Compare independent forecasts additionally with NOAA mean HEFS and deterministic on exact common coverage and point identity. Also test the HEFS median. Require lower MAE and RMSE over all 14 days and separately week two, no higher day-14 RMSE or 90th percentile absolute error and no gauge over 5% worse than each primary control. Show support counts, timing and total water. Assess 80% interval width and actual coverage where available. Missing data stay missing. Report the real issue support of each baseline. No replacement on exploratory results.

## Results

The local reservoir forecast on November 18 reached 1,387 at Bend against 1,396 measured, but on the next day. Its Cottonwood peak was about 597 against 343 m³/s.

Winter RMSE was 180.2 for the soil reservoir and 221.6 for the variable threshold. Fixed curve-number variants reached 299.8 to 466.8 against the linear model’s 159.6 and the ensemble mean’s 133.5.

## Physics

Runoff production varied with antecedent discharge. The reservoir and threshold implementations do not establish the right storage distribution. Historical fitting reached the highest trial storage limit in all three basins.

## Prediction

Crest coincidence cannot excuse branch volume error. All of these alternatives increased the winter RMSE over the conventional control.

## Decision

Reject these runoff conversions. Diagnose where the weather itself fails before further soil calibration.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-saturation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-saturation-20261229.json)
