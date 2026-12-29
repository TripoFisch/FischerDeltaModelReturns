# How often does the measured conductivity stay inside a forecast interval?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-bands-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The historical interval reached its 80% target in the later spring and summer test but covered only about two thirds of the 2026 observations.

## Question

Can earlier station errors supply an honest 80% interval across seasons and sites?

## Method

Construct lower and upper limits from the 10th and 90th percentiles of signed measured minus forecast errors. Calibrate only on the four earlier 2017 and 2018 starts. Use day-specific errors normalized by prelaunch variability, the larger of 5 µS/cm, 3% of the last weekly mean or its standard deviation. Pool all qualifying site-days and also test separate spring and late-summer calibrations. Require 80% target availability per day. Each qualifying station day carries equal weight when assessing coverage.

Compare pooled, same-season and fixed normal limits of ±1.28155 times prelaunch scale. Check constant absolute error limits as an alternative. Score the held forecast with the same calibration procedure. Preserve earlier-only calibration, cutoff and target separation. Apply to the frozen five-day blend before tuning or changing estimates. Label autumn 2026 as a transfer without a same-season November sample and show late-summer intervals separately as a nearest-season proxy.

Compare observed coverage, width, tail balance and mean interval score. The interval score is width plus ten times distance outside either limit. Use matched station days by calendar, first five days, remaining days, day fourteen and Port Chicago.

## Measured

Look for approximately 80% coverage and lower mean interval score than holding outside the calibration years. A result outside 75–85% or only attainable through excessive width requires further work. Do not equate percentiles of forecast errors with the manufacturer's measurement uncertainty.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

Pairing requirements left 4,956 station days across development and comparison dates. The interval was fitted only on the first four launches. It contained 82.29% of observations on average across 1,483 qualifying 2022–23 station days. On 1,847 recent station days it contained 65.96%. Readings fell below it 16.74% of the time and above it 17.30% in the latter group.

Average width was 1,184.59 and 1,892.17 µS/cm. The mean interval scores were 1,340.36 and 2,343.12, both better than the corresponding held estimates at 1,530.17 and 2,713.16. A lower score penalizes unnecessary width and missed observations less.

Using the late-summer calibration on the recent group gave 64.21% coverage. Fixed normal limits gave 48.61% and fixed absolute limits gave 54.82%. At Port Chicago the pooled interval covered 98.29% in 2026 with a mean width of 15,984.13 µS/cm, too broad to guide use.

## Physics

Large salt variation at a station can be a predictable tide. Treating its entire range as uncertainty gives a misleading interval.

## Prediction

An appealing regional average can mask opposite problems. Several stations missed the interval often while Port Chicago rarely approached its edges.

## Decision

Do not publish these as calibrated uncertainty estimates. Keep the signed errors for a test of typical residual variation.

## Limitations

Four launch periods are few independent seasonal events. A large sample of quarter hours cannot remove shared errors in rainfall, tide or instrument behavior.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Do not publish these as calibrated uncertainty estimates. Keep the signed errors for a test of typical residual variation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-bands-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-bands-20261229.json)
