# How far up and down the coast does the pressure result transfer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-neighbors-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The pressure response also helped at Arena Cove, Monterey and Port San Luis. Mean 14-day error fell from 6.66 to 5.91 cm.

## Question

Does a different California coastline show similar tidal residuals if its weather and barometer are chosen locally?

## Method

Use Arena Cove (9416841), Monterey (9413450) and Port San Luis (9412110) as a separate spatial panel with the same 2020 annual tide method and 2021 station checks. Never pool them into the Bay score. Use the nearest half-degree forecast pressure cell at or west of each station and its own earlier barometer. Report actual coordinates and whether the selected barometer works. Keep a common San Francisco pressure treatment and a regional forecast using the atmospheric model’s initial pressure and 00–08 UTC history as alternatives. Keep the same seven-day weight and 24-hour smoothing for the principal test.

At each 09 UTC launch use only the NOAA GEFS c00 initialized at 00 UTC, at 12-hour leads from 0 through 348. Record exact host identity, file name, successful byte ranges, archive modification clocks for both index and ranged object, hashes, GRIB reference and valid time and SI units. Demand that all weather timestamps be no later than issue. Read the 38°N 123°W shelf cell at each lead. Exclude any incomplete launch from weather scoring. Use the 72 preceding hours at the San Francisco barometer, requiring 58 valid hourly means with at least eight unflagged six-minute samples each. Use the trailing hour through the named time, with the latest hour no later than the measurement cutoff.

## Measured

On the 14 fixed dates, require 90% of the exact hourly targets per station per band. Report errors for all 14 days, hours 1–48, days 3–7, week two and day 14, plus daily results and start-deletion sensitivity. Use station-equal RMSE over common eligible launches per site, MAE and signed bias in metres. The primary panel requires at least four starts per station in every band, with an additional simultaneous-gauge comparison. Keep data-poor sites visible. A successful pressure replication requires at least 1% lower 14-day and week-two station-mean RMSE than the unaltered tide, no increase during hours 1–48 or day 14, no station deterioration over 5% in any band, and some improvement over 14 days with each single launch removed. The improvement must stay positive on delayed inputs and all finite targets. No new pressure coefficient may be fitted to 2021 observations.

For this panel require all three independent stations for any coast-wide conclusion. A station without a compatible pressure source can support the unaltered tide and common-pressure diagnostic only.

## Results

All three stations improved. Forecast days 8–14 improved by 5.1% and day 14 by 2.7%. The weighted local version won 12 of the 14 starts.

Using the Bay correction for all three gave 5.95 cm. Using forecast pressure with no observed barometer gave 6.16 cm. A full-strength treatment lost 5.10% on day 14 at Arena Cove.

An equally weather-adjusted published harmonic was more accurate overall at these sites, 5.71 versus 5.91 cm. They do not enter the Bay average.

## Physics

The local pressure response remains useful across separate coastal sites. All are on the same California coast, so a broader geographic claim requires additional testing.

## Prediction

Each coastal station passed the weighted-pressure comparison against the same local tide without weather. The local astronomical fit did not beat the adjusted harmonic everywhere.

## Decision

Retain the local pressure method for further coastal study. Keep the stronger harmonic reference.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

A nearby weather grid cell can partly cover land. A response at an exposed coast can differ from an estuary, even on the same clock.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the local pressure method for further coastal study. Keep the stronger harmonic reference.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-neighbors-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-neighbors-20261229.json)
