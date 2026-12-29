# Can contrary physical hypotheses improve peak forecasts and uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-consensus-20261229.html) · Weather and runoff · 2026-12-29 · completed

A mixed forecast nearly matched the river ensemble. Physical disagreement improved range coverage but required wider bands.

## Question

Can weather-runoff alternatives add independent information to the NOAA mean without erasing rare peaks?

## Method

On the common 3-issue calendar compare an unweighted ensemble median and mean from the independent linear, variable threshold, explicit tank and volume analogue. Also compare a fixed half-and-half average of the independent mean with the native HEFS mean, a geometric combination and a product conditioned on normalized pre-issue high flow. These hybrids are shared-source and will never count as beating an independent competitor. Compare native HEFS 80% intervals with a bracket spanning physical alternatives and uncertainty inflated by disagreement at each station. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Use all matched daily means. Compare the same issues, station and elapsed verification days with previous-day means and a raw reading held if available. Compare independent forecasts additionally with NOAA mean HEFS and deterministic on exact common coverage and point identity. Also test the HEFS median. Require lower MAE and RMSE over all 14 days and separately week two, no higher day-14 RMSE or 90th percentile absolute error and no gauge over 5% worse than each primary control. Show support counts, timing and total water. Assess 80% interval width and actual coverage where available. Missing data stay missing. Report the real issue support of each baseline. No replacement on exploratory results.

## Results

The geometric combination lowered November error to 148.67 m³/s from 153.47 for HEFS mean. Winter increased from 133.54 to 134.35. The state-weighted alternative gave about 131.0 but lost at week two and day 14.

On the three winter weather cases, the physical envelope lifted nominal 80% coverage from 63.7% to 82.1%, widening from 217 to 254 m³/s. Day 14 improved from 8 to 11 of 12 inside. November reached only 76.8% overall.

## Physics

The independent rainfall responses provide useful disagreement about downstream flow. The mixed point estimate and expanded intervals still include NOAA river predictions.

## Prediction

The bracket improved interval score slightly on the weather subset and failed the width test. None of the mixed variants cleared the full forecast criteria.

## Decision

Retain the disagreement diagnosis for research. No point or range replacement.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-consensus-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-consensus-20261229.json)
