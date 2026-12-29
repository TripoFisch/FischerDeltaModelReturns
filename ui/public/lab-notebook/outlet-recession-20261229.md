# Can prior hydrographs identify when floodwater should drain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/outlet-recession-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A conservative ensemble reduced simulated daily outflow RMS by 1.2% against holding steady. Free drainage alone failed. The new estimate still needs a comparison with the actual extension fallback.

## Question

A permanently held boundary overstates part of a recession. Can a data-limited water store or a past-only comparison of drainage and persistence improve estimates across dry and wet years?

## Method

Repeat all 895 daily issues, targets, publication-delay assumptions and protections from the outlet issuance experiment. Reconstruct holding steady and the three earlier alternatives before scoring. Require exactly identical signed differences on the original support and the same cutoffs, gaps and analogue fallback count. No revised Dayflow or gauge input to the forecast. No fitting to dates or sites.

Use the lower quartile of the last 28 eligible signed daily DTO estimates as a local background. Treat discharge above that level as one freely draining reservoir. Estimate its daily retention from the one-day nonnegative excess series with least squares through the origin, constrained to [0,1]. A degenerate excess record means retention one. Extrapolate only when the last reading exceeds background, and preserve the measurement otherwise. This is a diagnostic for passive recession, without a rain forecast.

Fit a separate convex weight between the draining and held trajectories for each lead using only earlier DTO forecasts whose realized DTO is already eligible at launch. Minimize accumulated squared residuals over available preceding issues of the same delay, using zero weight until 14 complete past pairs exist. This estimates recurring inflow missing from free drainage. Contrast with a more adaptive convex combination of the original damped trend, median and analogue. Fit a separate one-dimensional fraction from hold toward each method and take their equal-weight mean with the reservoir response. No unrestricted extrapolation. Never let the forecast see trailing targets before the date cutoff.

Record every forecast coefficient, archive signed differences, and demonstrate that arbitrarily replacing withheld future input cannot change the drainage or blends. Test monotonicity and the exact geometric volume law of a passive recession. For disjoint launches retain the same selection as the original. Report separately over matching auxiliary targets.

Pre-score correction. The initial synthetic assertion assumed all 28 days of steadily falling discharge would still leave the final value above its own lower quartile. The stated rule holds a below-quartile value, so that assertion failed before any case ran. Preserve recession.py and the failed assertion. Require a constant final-value response in this example and a falling response when a pulse is still above a preceding low quartile. Run the original unaltered forecast implementation only after those tests.

## Measured

Record bias, mean absolute error, RMS, absolute-error wins, ties and losses, win and loss margins and sign changes on matched dates by lead and year. Report 14-day-average discharge errors, non-overlapping issue checks and a 28-day block resampling interval for paired squared-error changes. Block sampling is a dependence diagnostic only.

To warrant another experiment require lower Dayflow RMS and mean absolute error across all targets of the two-day lag run, lower Dayflow RMS on disjoint launches, no annual Dayflow RMS increase above two percent, no more than five percent RMS increase on either other reporting delay or on matched four-station windows when at least 28 launches exist. Include the day-fourteen score regardless. Do not promote any forecast without genuine release times and new forecast cases.

## Results

The original synthetic test failed before scoring. A steadily falling final value already lay below its lower quartile and correctly held constant. A registered correction tested both that limit and a pulse still above background. The forecast code remained identical.

On 895 starts at a two-day extra reporting delay, RMS changed from 523.66 to 517.36 m³/s and mean absolute error from 249.02 to 241.91. On day fourteen RMS fell from 641.93 to 631.36 and across disjoint starts from 538.73 to 531.49. Standalone drainage had 529.67 and its adaptive fraction 525.43 m³/s.

The ensemble won 6,468 individual comparisons by 23.36 m³/s on average, lost 5,426 by 11.44 and tied 636. Its 2021 RMS rose 0.68%. The 2023 and 2024 results improved 0.60% and 3.53%.

On 30 overlapping four-channel starts the same-delay RMS fell from 355.53 to 348.42 m³/s. The paired block sensitivity included no improvement, and the longest delay increased proxy error.

## Physics

The passive account cannot predict subsequent inflows. Partial adjustment toward four independently limited forecasts reduced the largest misses in these historical years.

## Prediction

Only the ensemble passed the registered screen against a one-value hold. This experiment lacks actual release vintages and direct runner outcomes.

## Decision

Retain the ensemble for comparison with the runner’s actual fallback and additional unseen forcing. Leave the extension unchanged.

## Limitations

Only the first approach represents a passive storage calculation, and even that process would require weather and withdrawal inputs for forecast validation. A calibrated mix can inherit old release revisions and season changes. The many overlapping test windows share forcing.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Pre-score correction. The initial synthetic assertion assumed all 28 days of steadily falling discharge would still leave the final value above its own lower quartile. The stated rule holds a below-quartile value, so that assertion failed before any case ran. Preserve recession.py and the failed assertion. Require a constant final-value response in this example and a falling response when a pulse is still above a preceding low quartile. Run the original unaltered forecast implementation only after those tests.
- 2026-12-29 · Retain the ensemble for comparison with the runner’s actual fallback and additional unseen forcing. Leave the extension unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/outlet-recession-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/outlet-recession-20261229.json)
