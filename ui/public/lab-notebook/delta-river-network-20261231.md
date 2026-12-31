# Will the same salt forecast beat DSM2 across the whole Delta network on a new issue?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-river-network-20261231.html) · Forecast verification · 2026-12-31 · running

We combined the four sealed studies into a single selection for 23 conductivity gauges and two salinity records. All the choices are fixed in advance. The earlier experiments use the same start, so they count only once.

## Question

How should we count every station after making different estimates in the two river corridors?

## Method

Use the existing four sealed predictions for December 31 04:45 UTC. No new estimates, station selection by outcome, offsets, leads or observations. Require the same gridded times, original controls and network as the first seal. Use the registered steady-envelope rule from the four-station file wherever available, then the excess rule at Mossdale and Freeport. Confirm that their common Freeport reference agreed exactly. At all other gauges use the lasting estimate, which is also the unchanged combined estimate on the two salinity records. Require a digest of this exact selection before noon UTC. Restrict scoring to targets and readings after noon and wait for the first mature half-day on January 14 at 12 UTC. Never replace the four files.

Repeat all four source validations and reconstruct the same digest before opening a settled observation copy. Use the original time matching, including the half-hour tolerance, one use of each observation within each issue and exact-time sensitivity. Report every day including partial day one. Compare specific conductance and salinity separately at their actual sensors. Count wins, ties and losses against both issued models, holding and the earlier lasting estimate. For each comparison give the magnitude and both the median station RMS error and pooled mean absolute error. Show all unsupported days. Require all 23 conductivity gauges on every day from 2 to 14, lower values of both errors than the two issued models and holding for days 2–14 and day 14, a majority of those gauges with smaller RMS error than each, and no loss above ten percent against the lasting control. Report whether all 23 beat DSM2 again as a separate, stricter question. Test exact matches as a sensitivity check. Do not generalize from a single start or count the supplements as repeated forecasts.

## Measured

Digest, targets, continuity, paired station errors, counts and magnitude of wins and losses, missing observations, sensitivity to exact times.

## Results

The selection fixed 2,225 station targets at 11:48:28 UTC before the noon boundary. It differs from the earlier slow correction on 40 targets, all at Mossdale.

The selection digest is 8dac34baa850afff77b7bd949abc63493012e75899949220a0370665210e7181. Three synthetic checks passed, including missing days and a zero-error comparison.

## Physics

The two river corrections estimate changes in local concentration. These forecasts cannot prove that the model transfers the right mass of salt through the estuary.

## Prediction

Future measurements are required. The network check distinguishes an overall gain from the stronger claim of smaller error at every station.

## Decision

Retain the complete selection without further changes and wait for the registered verification window. Do not count it on the operational scorecard.

## Limitations

All choices were developed with the benefit of historical experiments. This single prospective start does not supply a long-term win rate.

The results are station corrections and do not demonstrate better hydraulic transport. A large percentage can describe a very small absolute change.

## Reproduction

Use network.py as described in README.md with the four original sealed forecasts and a settled measurement snapshot at or after January 14, 2027 at 12 UTC.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Retain the complete selection without further changes and wait for the registered verification window. Do not count it on the operational scorecard.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-river-network-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-river-network-20261231.json)
