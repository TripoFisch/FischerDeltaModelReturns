# Do forecasts actually cover two elapsed weeks on the tributaries?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-support-20261229.html) · Weather and runoff · 2026-12-29 · completed

All sixteen issued river forecasts support a 14-day test. Six have the separately sampled weather control.

## Question

Do the public archive timestamps, source points and measured stream calendars support a fair daily comparison at the four gauged tributaries, Keswick and Bend Bridge?

## Method

Acquire USGS discharge parameter 00060 from official daily means (statistic 00003) in 2018–22 for historical context and in the evaluation windows, plus on-hour flow around each 12 UTC issue. Test completeness at the four official CNRFC QINE IDs CWCC1, CWAC1, COTC1 and BDBC1. Require all 24 consecutive hourly forecasts for each 08–08 UTC daily value. GEFS control precipitation follows the same 12 UTC run. Preserve source chronology and native member columns. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Require unambiguous time, unit, station and provenance. No scoring before the challenge lock. Evaluable daily windows in standard time only. Flag estimates, keep them in primary results, recheck after excluding flagged targets and allowing 5% flow error. No precision claims from daily means.

## Results

Eight development and eight winter issues each have four points and 56 daily gauge comparisons. Six additional weather extractions each contain 60 six-hour precipitation messages through nominal hour 360. The source timestamps precede the 20-hour allowance.

The winter HEFS files use 42 native members versus 44 in the November 2024 sample. The deterministic product supplies nine complete days after allowance. All 448 scored targets in each eight-issue window are unflagged.

## Physics

Upper Sacramento forecasts and measurements can be paired at the four named gauges. There are no equivalent issued points here for Keswick release or Clear Creek at Igo.

## Prediction

Complete historical support does not establish live readiness. Archive updates do not prove local publication receipt.

## Decision

Keep these calendars separate. Do not fill the deterministic tail or invent missing release forecasts.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-support-20261229.json)
