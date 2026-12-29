# Can local tidal noise separate unreliable salt forecasts from broad, predictable tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-scales-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Removing the fitted tide from the uncertainty calculation more than halved the mean interval width at Port Chicago in 2026. Many other stations still fell outside their intervals too often.

## Question

A historical 80% interval was too wide at Port Chicago but too narrow across the region. Can we make the width respond to the unpredictable part of station variation?

## Method

After opening pooled coverage, register an uncertainty follow-up. Keep the five-day blend and its support unchanged. Fit all interval quantiles only on 2017 and 2018. Recreate prelaunch variability using the standard deviation left after removing the local product-tide fit from the last week. Include the original 5 µS/cm or 3% floor. Compare removing only the basic astronomical tide and estimating uncertainty from the difference between two daily averages.

Test a second approach separating typical absolute uncertainty and local scale. Use the square root of the product of local variance scale in µS/cm and the median such scale across stations in the same launch, an absolute/relative compromise. Add the disagreement between the two components at that future day in quadrature as a distinct alternative. Compare the direct influence of using the average absolute deviation of actual prelaunch weekly values as well as upper and lower limits based on crude 3% sensitivity alone.

Retain pooled 10th and 90th signed percentiles by forecast day, no learning from transfer dates. Look at 80% bands on all eligible station days, Port Chicago, first five days and days 6–14. Preserve tail direction, width, interval scores and each launch.

## Measured

Seek 75–85% coverage for both regional periods and Port Chicago, with a lower interval score than the prior pooled bands in both groups. Retain methods that fail.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

Matched the earlier method on all 4,956 qualifying station days. At Port Chicago over 48 recent station days the original 80% band had 98.29% coverage and a mean width of 15,984.13 µS/cm. Scaling by the residual after subtracting the fitted tidal interaction produced 84.02% coverage at a width of 7,374.87 and improved the interval score from 16,066.44 to 8,798.87.

Regionally the alternative covered 81.74% on the earlier calendar test but only 63.56% in 2026. On that later group the two-frequency residual gave 63.88%, a change in daily means 64.68%, the regional and local geometric mean 65.09%, component disagreement 67.47% and mean absolute deviation 67.83%.

The 3% scale floor alone covered 76.60% at Port Chicago over the recent period. It covered only 61.99% across the recent region. During the first five days at Port Chicago even the interaction residual covered only 67.65%.

## Physics

Predictable oscillations broaden intervals when total variation is used. Residual variation at one pier does not capture regional changes in salt supply.

## Prediction

No tested uncertainty scaling passed the coverage requirement across locations and lead times. The percentile reader initially omitted its file suffix. The corrected replay reached identical historical bounds before assessing alternatives.

## Decision

Do not use these bands as calibrated forecasts. Compare issued residuals over more independent seasonal events before choosing a scale.

## Limitations

The prediction error envelopes do not represent instrument specifications. Every new scaling proposal here was motivated by prior inspection of coverage.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Do not use these bands as calibrated forecasts. Compare issued residuals over more independent seasonal events before choosing a scale.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-scales-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-scales-20261229.json)
