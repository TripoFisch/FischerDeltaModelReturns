# Can a daily rainfall response put the missing pulse back?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-linear-20261229.html) · Weather and runoff · 2026-12-29 · completed

The linear rain response improves strongly over holding still and loses to the forecast ensemble in winter.

## Question

Can a conventional nonnegative rainfall–runoff model forecast local creeks and account for the missing Bend Bridge volume before the November flood?

## Method

Fit a recession term and nonnegative input from the present and prior day of precipitation to each creek on approved Jan 2018–Dec 2022 daily data. Estimate discharge in mm/day to respect drainage area and explicitly cap total long-run storm gain at one. In inference replace all training precipitation with the matching GEFS control, disaggregate six-hour totals uniformly at the 08 UTC day boundary and use gauge histories only up to the issue cutoff. Route changes in the three tributaries through a common lag plus an initial downstream residual. Hold regulated releases. Compare polygon weights and single centroid forcing. Preserve every issue. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Use all matched daily means. Compare the same issues, station and elapsed verification days with previous-day means and a raw reading held if available. Compare independent forecasts additionally with NOAA mean HEFS and deterministic on exact common coverage and point identity. Also test the HEFS median. Require lower MAE and RMSE over all 14 days and separately week two, no higher day-14 RMSE or 90th percentile absolute error and no gauge over 5% worse than each primary control. Show support counts, timing and total water. Assess 80% interval width and actual coverage where available. Missing data stay missing. Report the real issue support of each baseline. No replacement on exploratory results.

## Results

Across the November storm cases the polygon response gave 150.78 m³/s RMSE versus 151.71 for the centroid, 153.47 for the HEFS mean and 412.22 holding the last reading. Each has 168 gauge-days.

Winter error was 159.62 for polygon weighting, 162.5 for a single cell, 133.54 for HEFS mean and 260.87 for the raw hold. The linear rule missed a large share of the winter flow.

## Physics

Area weighting consistently helped slightly. A fixed response receives no direct information about antecedent soil storage beyond the discharge state.

## Prediction

Neither spatial treatment displaced the river ensemble. The full November forecast also lost absolute error to HEFS despite its lower RMSE.

## Decision

Keep the linear calculation as a research control only. Reject it as a replacement.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-linear-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-linear-20261229.json)
