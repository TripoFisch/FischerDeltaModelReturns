# Can uncertainty improve warnings at the same rate of false alarms?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-rank-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Ranking the same number of predicted warnings recovered 19 more true cases in the latest Bay group and lost 24 elsewhere.

## Question

Direct calls and equal-cost probability calls make very different numbers of predictions. Does the calibrated forecast rank actual reversals higher at the same warning budget?

## Method

Use the largest predicted directional probability from the week of earlier errors, preserving the more likely sign. Allocate exactly the number of warnings the sharp joint calculation would have issued over each station's 14 days of predicted clock times at 2 cm/s. Break equal scores by earlier time and equal signs by predicted axial contrast. Allocate before joining observations. Compare the whole forecast against dividing the same calculation into daily budgets. Count wrong signs as both a miss and an error. No threshold is fitted against outcomes.

## Measured

Require more correct calls and no more false ones in all groups, clock-matched at each station, with no station loss exceeding five correctly oriented observations and sensitivity at 1 and 4 cm/s. Alert ranking only. The budget is set from forecasts, without using observed counts or verification masks. Retain results even with gaps.

## Results

The 14-day daily-interaction ranking in the four Bay instruments recovered 93 of 280 opposing pairs with 202 false calls. The direct joint control recovered 74 with 221 false. In the six newest non-Bay instruments these were 221 of 631 with 306 false against 245 with 278 false.

Across all 30 instruments that ranking added 31 correct calls at 2 cm/s, four at 1 cm/s and 13 at 4 cm/s. At 2 cm/s the largest individual decline was seven correct calls. Using a daily budget instead added six overall and lost eight at the worst instrument.

The signed turning alternative added seven correct calls across all sites at 2 cm/s and lost 19 at its worst site. Complete forecast schedules had identical budgets. Actual pairs can fall on different six-minute offsets or be missing.

## Physics

Paired probabilities can identify the more likely direction around slack water. A uniform warning budget does not transfer equally to different entrances.

## Prediction

The equal-budget comparison failed both the regional and the individual loss limits.

## Decision

Keep probabilistic scoring separate from a public reversal alert. Reject both ranking rules.

## Limitations

Reopen the same thirty six-minute NOAA survey instruments from the four previously examined groups. This is development only. Retain the two-layer orientation, raw units and tidal clocks. Forecast only with 28 days before each historical issue and test 14 days. Simulated launch assumes archived observations available immediately. Exclude missing readings in pairs. Reject unsupported cases below 80% history or target and require the last seven training days at 80%. No matched two-layer DSM2 forecast, no new experimental holdout, no evidence about performance with future weather or about any discharge or salinity model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-rank-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-rank-20261229.json)
