# Is there a forecast of the missing inflow above Bend Bridge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-supply-20261229.html) · Weather and runoff · 2026-12-29 · completed

NOAA archived actual river forecasts for three of the four tributaries and for Bend Bridge.

## Question

Can archived forecasts reach the November 2024 flood on Cow, Cottonwood, Battle and Clear creeks at useful lead times, and which claims can the source chronology support?

## Method

Check two 12 UTC California Nevada River Forecast Center deterministic and HEFS issues on November 18 and 19, archived NOAA GEFS control rain on November 18, seasonal public station metadata and daily USGS means. Preserve point IDs, time basis, native valid horizon, archive content, Last-Modified and acquisition time independently. Use no forecast or weather available after the replay launch. A subsequent experiment must register dates and weights before judging flow accuracy.

## Measured

Require verifiable unambiguous site, quantity and time coverage before a comparison. Preserve unavailable URLs with status. Reject an entire incomplete rainfall issue, leave missed observations missing and never fill with zero. A truncated archive does not score day 14.

## Results

The November 18 and 19, 2024 archives retained Cow, Cottonwood, Battle and Bend as distinct discharge points. HEFS covers 30 nominal days. The deterministic product covers ten nominal days, enough for nine complete daily averages after waiting 20 hours for publication.

A separate NOAA GEFS control precipitation message at forecast hour 348 was available by about 05:51 UTC for the November 18 midnight issue. The scored tests subsequently used the noon runs. USGS Cow daily flow records show later revisions in 2026.

## Physics

The tributary gauges have clear, site-specific external points. Whiskeytown inflow and local Keswick runoff do not measure the two regulated outlet flows we need.

## Prediction

This establishes time and point support only. A source timestamp cannot prove receipt on the issue date.

## Decision

Use the exact external points and their own horizons. Leave the regulated outlet comparisons unavailable.

## Limitations

Sturgeon 2.1.3 diagnostic on the upper Sacramento main stem and four gauged tributaries. Flow in cubic metres per second. Pre-2024 calibration only. 2024 and the previously examined 2026 dates remain development. Exclude 2025 and all protected records. Require conservative post-publication origins and exclude post-origin observations from forecast input. Historical source modification times cannot prove actual receipt. No live changes or replacement recommendation on exploratory results.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-supply-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-supply-20261229.json)
