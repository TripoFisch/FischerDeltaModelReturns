# How good were the operational river forecasts by themselves?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-external-20261229.html) · Weather and runoff · 2026-12-29 · completed

The ensemble mean beat held readings over both full periods. The deterministic forecast was weaker on the common winter days.

## Question

Where is improvement needed after accounting for what NOAA actually issued?

## Method

Verify native CNRFC HEFS hourly ensembles as member-wise daily means, score their mean and median against measurements, compare the deterministic stream on its available days and compare both held expectations. Preserve native days 1–14 and exact common 1–9 where the deterministic forecast ends. Evaluate central 80% coverage, peak size and day, misses and false high-flow forecasts using historical local 95th-percentile thresholds from the fitting period. No shifting dates to rescue an outcome. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Report all supported issue-site-days and missing slots, exact issued hours and lead after publication allowance. Score MAE and RMSE, week two and day 14 separately. Require all 24 hourly values in all ensemble members. Use only exact point identities. No competitor score at the two regulated gauges without an equivalent NOAA forecast.

## Results

On 448 winter gauge-days HEFS mean error was 91.66 m³/s versus 169.32 for the raw hold. On the matching nine complete days it was 86.80 versus 123.79 for the deterministic forecast.

On all November cases HEFS mean error was 157.01 versus 304.86 holding the last reading. It caught 75 of 132 high-flow days and produced 24 false positives. Winter counts were 96 of 103 and 63 false positives.

## Physics

These native forecasts provide real tributary and downstream flow inputs. They can miss a large peak or forecast a high day incorrectly.

## Prediction

Three selected winter weather issues were harder than the full eight-issue set. Only the same matched rows can support an independent model comparison.

## Decision

Keep the native mean, median and deterministic product as distinct controls. This comparison alone changes no model.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-external-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-external-20261229.json)
