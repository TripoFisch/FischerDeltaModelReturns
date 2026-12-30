# How close were the original Delta weather forecasts to measured air conditions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-truth-20261230.html) · Weather and runoff · 2026-12-30 · completed

The regional air forecast missed by 2.00 °C on average in the first two days and 4.33 °C in the second week.

## Question

Did the dated forecasts predict air conditions better than holding the last reading, and where are measurements missing?

## Method

Verify the six selected public GFS runs on the MTR 116,114 footprint. Score six-hourly targets from the first valid six-hour cycle after each origin to the last supported one at or before 336 hours. Request only configured airport and marsh station air fields in these windows from the open verification archive. Use those observations for verification only. Respect the Delta station definitions and source units. Do not use future observations, retroactive fetches or the reference archive in the driver or for a hold baseline. Only compare a pre-origin hold if an independently dated issue-time snapshot supports it.

## Measured

Per issue and horizon bucket report matched rows, mean error, MAE and RMS error for each auditable field. Use station-specific averages from readings within 30 minutes of a target, then equal weight across stations with at least two stations present. Include station spread or site-specific errors. Separate first 48 hours, through day five, through day seven and the rest to day fourteen. Report missing values, mismatched units, station count and coverage. Distinguish regional station averages from a gauge exactly inside this field.

## Results

Each field had 322 usable six-hour comparisons among 336 targets. Fourteen lacked enough observations in the 2 November run. For air temperature the average number of stations was 3.50 with a 2.40 °C mean range.

Mean absolute air error was 3.35 °C and the forecast averaged 1.33 °C too warm. Dew point was 3.28 °C too low with 3.82 °C mean absolute error. All six runs had a dry bias.

Wind missed by 1.42 m/s and cloud cover by 30.5 percentage points on average. The hold control requires a separate availability test.

## Physics

A dry forecast can exaggerate evaporative cooling. A warm forecast can simultaneously reduce sensible heat loss.

## Prediction

Historical weather experiment only. No issued Sturgeon water forecast comparison or score change.

## Decision

Check the persistent dew point error with individual stations before proposing any correction.

## Limitations

The observations represent a regional mean with changing coverage. Cloud observations have different support. Six development runs do not measure annual forecast accuracy.

This diagnostic uses only the six opened issues. No protected observations were opened.

## Reproduction

Run truth.py offline with the verification store. Inspect each horizon, omissions and station spreads.

The replay guide lists source URLs and commands. The verification receipt covers ten reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-truth-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-truth-20261230.json)
