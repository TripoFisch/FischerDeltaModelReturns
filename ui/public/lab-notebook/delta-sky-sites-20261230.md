# Is the dry bias caused by comparing one Delta point with distant airports?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-sites-20261230.html) · Weather and runoff · 2026-12-30 · completed

Moving the forecast point to each airport did little to explain the dry bias.

## Question

Does sampling the same individual GFS runs at the three configured airport stations remove the dew point deficit?

## Method

Use the same six frozen cycles and all preselected six-hourly targets. Obtain NOAA station positions for KSAC, KSCK and KSUU, the three configured airport stations with regular observations. Request one single-run GFS global extraction per cycle containing all three stations, retaining the original output settings and no terrain correction. Never place measurements in the driver. Compare forecast residuals at the served GFS grid points against the central point residual on the exact same measurement for each airport and issue. Leave Rush Ranch out of both arms because it lacks the same observation period and cloud record.

## Measured

Report paired mean and absolute error with individual station and issue support for all four fields. Assess changes in six-hourly mean dew point bias across each cycle and in pooled errors. Keep station spread and unsuccessful extractions visible. Record grid offsets.

## Results

Across 950 paired observations, the forecast dew point was 3.14 °C low at the centre and 3.16 °C low using local forecasts. Both were dry in every run. Mean absolute error rose from 3.89 to 3.94 °C.

Mean absolute air error fell from 3.46 to 3.34 °C. Wind error fell from 1.92 to 1.79 m/s on 949 pairs. Cloud error fell from 30.87 to 30.20 percentage points on 946 pairs.

## Physics

A location mismatch explains some air and wind error. The humidity deficit persists across the sampled airport grids.

## Prediction

Historical weather experiment only. No issued Sturgeon water forecast comparison or score change.

## Decision

Leave the central weather driver unchanged. Investigate humidity timing and measurement support before adjusting the heat model.

## Limitations

Airport readings are scored individually. The 950 pairs are correlated across stations and forecast times. Marsh conditions can differ.

This diagnostic uses only the six opened issues. No protected observations were opened.

## Reproduction

Collect the three airport point series using sites.py. Run paired.py offline with the reference archive and inspect the common pairs.

The replay guide lists source URLs and commands. The verification receipt covers ten reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-sites-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-sites-20261230.json)
