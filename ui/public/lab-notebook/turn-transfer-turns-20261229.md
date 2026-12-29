# Do the new turning estimates recover the direction of two-way exchange?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-turns-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

At the four new Bay stations, the calculation recovered 14 more opposing flows. Elsewhere it missed two more and made six additional false calls.

## Question

A smaller velocity error did not guarantee correct reversals on earlier surveys.

## Method

Keep the five forecasts and controls from the sealed velocity test. Compare spin with joint on the documented axis first. Apply the same missed-turn penalty and signed opposition rules to the two layers. Score all six-minute pairs plus the subset with a confirming neighbor on at least one side. Treat uncertain observations as sensitivity tests, never erase an unfavorable sample.

## Measured

Primary support uses both layers, the previously used flood axis and all but the uppermost bin. Require dates inside the recorded deployment, at least 80% of paired six-minute slots in each of two earlier fortnights and the target and complete window bounds as in the prior six surveys. No interpolation through gaps. No site replacements for poor coverage. Report all failures and include comparison with a held profile only where the last pair is valid. Require no worse penalized time in either direction, no lost signed hits overall or among adjacent detections, and no additional false calls for either cohort at 2 cm/s. Check 1 and 4 cm/s cutoffs separately and show missed turns. No transfer into a hydraulic solver from a direction result alone.

## Results

At 2 cm/s the Bay group recovered 88 of 280 signed pairs rather than 74, with 223 false alarms rather than 221. It recovered 75 of the 205 sustained pairs, up from 61. Flood and ebb penalties fell from 11.28 and 9.81 to 10.79 and 9.50 minutes.

The six external stations fell from 245 to 243 correct of 631, with 284 instead of 278 false alarms. Restoring one missed flood improved the flood penalty to 10.93 minutes. The ebb penalty rose from 11.47 to 11.60 minutes.

At 1 and 4 cm/s the external observations gained 11 and six correctly oriented pairs respectively, while false alarms rose by four and nine. The two-term acceleration fit made 93 correct calls and 209 false in the Bay but 270 correct and 283 false elsewhere.

## Physics

The direction of a weak velocity component depends on when and where the channel turns. A better estimate of average speed can still produce conflicting signs in the two layers.

## Prediction

Additional false calls and an external loss in correct and sustained detections fail the predeclared rule. The Bay gain survived removal of isolated observations.

## Decision

Reject an operating change based on these reversals. Keep all observations, including the weak and isolated pairs, in the record.

## Limitations

Use only raw weekly records for 28 historical days before each launch, the deployment metadata and tide times computed from the clock. Predict every minute in the next 14 days and save the predictions and their digests before requesting any target week. No later reading enters a fit. This is a replay with a historical instrument survey, not a contemporary issued forecast. There is no comparable DSM2 profile or USGS transverse channel here. Do not use previously opened profile sites or the reserved UWA or USGS periods.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-turns-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turn-transfer-turns-20261229.json)
