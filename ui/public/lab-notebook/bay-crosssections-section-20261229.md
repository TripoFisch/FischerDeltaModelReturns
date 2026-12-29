# Does flow through the gauge look like the section the crew measured?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-section-20261229.html) · Field hydraulics · 2026-12-29 · completed

Many sections were measured away from the gauge, and one bypass accounts for most continuity discrepancies.

## Question

How far may visits move from the gauge, and could local water speed, section changes or field methods explain some large residuals?

## Method

Preserve original measurement and section descriptors if available. Check measured velocity against measured flow divided by area, observed visits per station, missing locations, channel count, known distances and directions. Show residuals by motion or instrument type, near and far classes, and width-to-depth ratio only as diagnostics after predictions are fixed. Use the older training records for any predictive filter. Retain raw full results and do not infer an instrument fault solely from a miss.

## Measured

Locations and instrument type supplied on a future visit are forbidden inputs to prospective shape estimation. Report whether continuity discrepancies exceed 5% and 10%, with all originals retained.

## Results

Reported section offset was available on 1,730 of 1,983 positive complete keyed rows. Of those, 503 exceeded 100 metres. Among 1,978 reported velocity pairs, 27 differed from discharge divided by area by more than 5 percent and nine by more than 10 percent.

Yolo Bypass supplied 23 of those 27 larger discrepancies. In 2023 area log error was 0.255 near the gauge and 0.425 farther away. In 2024 the respective errors were 0.359 and 0.457. The samples differ by many variables.

## Physics

The section measured by the crew may differ from a nearby cross section or have several independent flow paths. The data do not identify hardware failure.

## Prediction

Distance alone cannot support an operational correction. Later visit locations were unavailable to the estimates.

## Decision

Retain all quality flags. Prioritize a closer look at how Yolo Bypass flow is divided among measured channels.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-section-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-section-20261229.json)
