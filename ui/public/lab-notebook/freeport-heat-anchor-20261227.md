# Can a recent median avoid carrying a faulty temperature into a forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-heat-anchor-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

At Freeport a six-hour median barely changed the error. The cold episode lasted longer.

## Question

Can a bounded short-window median reduce temperature error when the most recent reading is unrepresentative?

## Method

Apply one identical rule across all twelve sites. Compare against carrying the last reading, the earlier 25-hour mean and the anchored short cycles. For each recorded start use the median of all readings in the six hours ending at the latest observation when at least four distinct hours have readings. Compare the median alone and a daily and lunar forecast anchored to the median residual over those same readings. Keep all targets unmodified. Score the two Freeport predictions independently against the simultaneous USGS measuring clock too, when supported.

## Measured

Require lower overall and week-two RMS and MAE than latest at both groups, both at Freeport and away from it. Require no site RMS or MAE loss above five percent for sites with at least 14 days. No replacement if a gain comes from one unusual event or if first-day skill is lost.

## Results

At Freeport a six-hour median barely changed the error. The cold episode lasted longer.

Across 83 days mean absolute error changed from 3.257 to 3.247 °C. Adding daily and tidal changes to a median residual gave 3.166 °C. USGS RMS changed from 6.332 to 6.086 °C. BDL mean absolute error rose 15.4% across days.

## Physics

Recent history may be entirely within one sensor disagreement.

## Prediction

Improvements do not extend to every station.

## Decision

Reject the six-hour substitution.

## Limitations

This is a historical measurement-time comparison. Original receipt times cannot be confirmed. The feeds may not be independent. No outside forecast was available on the same issues.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject the six-hour substitution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-heat-anchor-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-heat-anchor-20261227.json)
