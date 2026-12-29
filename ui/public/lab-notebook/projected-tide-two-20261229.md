# Does weighting both clocks for slack help more than replacing one?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-two-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using both clocks to estimate slack improved 14-day velocity error and both reversal times on the earlier NOAA and USGS records.

## Question

The astronomically weighted forecast uses one description of tide and channel friction. Do the two clocks provide complementary timing information near reversal?

## Method

Calculate the same prior-only slack weighting on both the locally distorted seven-constituent and astronomical designs. Use the residual from each prior fit to the mean as that clock’s scale. Compare uniform averaging of the weighted predictions with a smooth return toward each unweighted estimate away from slack. Also check a blend that uses the speed of the unweighted two-clock mean and residual RMS across both clocks. Refit both layers on the same dates.

## Measured

Reproduce the prior dual-clock current error, hits and false calls, original seven-frequency estimate, earlier agreement method and all available holding controls on identical timestamps. Require a lower average two-layer velocity RMS error across issues, lower day-14 error, no issue regression above 5%, no loss of correctly oriented detections, no increase in false opposing calls or missed-turn penalties for flood or ebb against the dual-clock result in both samples. Compare opposing directions at 2 cm/s in both layers and charge missed observed turns 90 minutes. Reconstruct the layer mean to 1e−12 m/s. Keep losses. No promotions on reused dates.

## Results

The shared blend improved 13 of 14 NOAA and 24 of 27 USGS issues against the unweighted pair. The largest losses were 0.34% and 1.21%. Mean errors went from 10.42 to 10.08 cm/s and 9.96 to 9.78. Day 14 improved from 9.71 to 9.56 and 10.35 to 10.23. It beat holding on all 40 matched starts.

NOAA correctly oriented detections rose from 510 to 582 of 1,425 and USGS from 265 to 318 of 1,199. False calls fell from 529 to 509 and from 404 to 402. NOAA flood and ebb penalties fell from 14.75 and 14.30 to 12.12 and 11.26 minutes. USGS fell from 17.25 and 15.95 to 16.20 and 14.25.

Keeping each clock’s separate weight gave marginally lower velocity error but increased false calls to 555 and 433. Using the weighted fits everywhere caused five NOAA and 21 USGS losses over 5%.

## Physics

The two tide estimates agree more closely when the calculation accounts for the weaker currents near a reversal separately from the faster portions of a tide.

## Prediction

The shared blend met the primary development criteria. It still missed most opposing observations and the same periods informed its design.

## Decision

Freeze the shared blend before obtaining velocity targets at different sites. Keep the original seven frequencies and holding in the comparison.

## Limitations

Results are on earlier development periods. The 40 holding comparisons exclude one USGS issue lacking a last reading.

Use the same 14 primary NOAA and 27 USGS issues from the previous two-clock tests. Each has 28 days of earlier measurements and 14 forecast days. Use the original coverage rules and time offsets including the USGS held-out months and overlapping history exclusions. No observed target velocity enters any forecast. All these records are development data. Observation timing may differ from actual availability. No simultaneous third-party two-layer forecast is available on this support.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/projected-tide-two-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/projected-tide-two-20261229.json)
