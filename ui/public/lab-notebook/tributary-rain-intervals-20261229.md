# Were the forecast ranges honest about this risk?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-intervals-20261229.html) · Weather and runoff · 2026-12-29 · completed

Nominal 80% bands missed more than half the winter readings.

## Question

Can missing initial-state and water-routing uncertainty be quantified alongside HEFS weather uncertainty?

## Method

Retain unaltered central 80% HEFS member ranges and compare (i) forecast ranges anchored to the last measured pre-issue value over 24 hours, (ii) the envelope of anchored and native ranges, (iii) the union with a no-change path and (iv) a hydrology floor bracket from historical one-day and lead-dependent recession errors. Keep the native member order and never claim member identity between stations. Report absolute width, central interval score with miss penalty ten and actual coverage for each lead, site and storm days. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Require no wider intervals at comparable 80% or greater coverage, lower mean interval score by site, over all days and at day 14, with no reduction below baseline coverage at high flow. Do not fit uncertainty on the scoring window. Small samples cannot establish a calibrated warning.

## Results

The winter archive covered 43.3% of 448 gauge-days and 46.9% on day 14. November coverage was 50.0% overall and 46.9% at day 14.

Adding historical variability lifted winter coverage to about 75% but increased the interval score from 208.57 to 238.04 m³/s. Including persistence covered roughly 55%. The alternative physical bracket was tested separately on three issues.

## Physics

Meteorological spread alone cannot represent all uncertainty in flow conversion, timing and regulated releases. These results cannot isolate the missing component.

## Prediction

None of the full-archive bands delivered the desired coverage with equal or narrower widths and better interval scores.

## Decision

Do not describe the raw or adjusted ranges as calibrated. Test process disagreement separately.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-intervals-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-intervals-20261229.json)
