# Can terrain tell us which rain conversion to trust?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-orography-20261229.html) · Weather and runoff · 2026-12-29 · completed

Seasonal snow allowance helped slightly in November and hurt the simpler forecast in winter.

## Question

Are cold upland basins losing rain to snow or is one grid cell hiding where the water falls?

## Method

Use training-only station-day precipitation and air temperatures at three mapped locations per basin. Test one monthly liquid-precipitation fraction using the share falling on days averaging above freezing. Contrast an elevation-area-weighted partition over the measured terrain and an all-liquid control. Carry the nonliquid share into a separate frozen ledger without inventing melt. Compare baseline and soil-reservoir models. Results are sensitivities with no claim to forecast snow level. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Use all matched daily means. Compare the same issues, station and elapsed verification days with previous-day means and a raw reading held if available. Compare independent forecasts additionally with NOAA mean HEFS and deterministic on exact common coverage and point identity. Also test the HEFS median. Require lower MAE and RMSE over all 14 days and separately week two, no higher day-14 RMSE or 90th percentile absolute error and no gauge over 5% worse than each primary control. Show support counts, timing and total water. Assess 80% interval width and actual coverage where available. Missing data stay missing. Report the real issue support of each baseline. No replacement on exploratory results.

## Results

The terrain-weighted linear rule lowered November RMSE from 150.78 to 150.68 m³/s. Its 78.04 at Cottonwood still exceeded NOAA's 69.62. Equal weights gave 150.71 overall.

In winter the same correction increased RMSE from 159.62 to 169.53. Equal weights gave about 169.8. The corresponding soil-reservoir correction helped against its own control but still lost to the ensemble.

## Physics

A monthly phase fraction can withhold water on a warm winter storm. It does not identify actual snowfall or subsequent melt.

## Prediction

The preselected terrain version worsened both full-window and second-week winter errors despite a lower day-14 value.

## Decision

Reject the monthly snow correction. Any further phase experiment should test real storm conditions and melt timing.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-orography-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-orography-20261229.json)
