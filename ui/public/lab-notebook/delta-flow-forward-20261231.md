# Can we test the river-pulse decision on observations that have not arrived?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flow-forward-20261231.html) · Forecast verification · 2026-12-31 · running

The forecast crossed the earlier range of observed flows. The guard kept the existing salt estimate. We saved both alternatives as well to check whether the guard helped once measurements arrive.

## Question

Will the main-river flow envelope protect the next fork and upstream estimates, and how would the unused alternative have performed?

## Method

Reconstruct the December 31 04:45 UTC Sturgeon issue and its matched DSM2 targets from the prior study’s exact archive. Require the same pre-start snapshots and prove that every number in the earlier two locks is identical. Use the geometry digest from the earlier drift estimate. Check the discharge and conductivity locations and their units. Use only admissible earlier receipts, the main river’s issued flow at the same target times and the discharge rules registered in delta-flow-regime and delta-flow-event. Abort if the earlier inputs or site mappings cannot be verified. Do not adjust any earlier file.

For the Sacramento River above the Cross Channel and Georgiana Slough, with Freeport and Hood as transfer checks, register the historical-envelope choice with the steady slow estimate as primary and the 25-hour memory estimate as exploratory. Freeze both unguarded alternatives even if the guard would retain the previous estimate. Compare with lasting, the original Sturgeon and DSM2 forecasts and holding. Require a completed lock before December 31 12 UTC. All verification targets and their matching measurements must be later than that time. Use the first complete half-day cutoff after the full window, on January 14, 2027 at 12 UTC, or later. Preserve the partial first day and all support gaps.

Use the same observed-time, tie and duplicate rules as the earlier prospective study. On days 2–14 pooled and day 14 separately, require measurements each day at all four stations. Require the steady-envelope choice to beat DSM2, issued Sturgeon, holding and lasting in both typical RMSE and pooled absolute error over these four sites. Require both primary gauges to improve on lasting, with no transfer site losing over ten percent against it. Report the raw alternative, exact-time support and the memory study regardless of outcome. If the guard leaves the series unchanged, the historical choice cannot demonstrate a new win in this launch. A single new issue can motivate further independent starts only.

## Measured

Forecast count, registration time, continuity of the earlier estimates, envelope decision, future RMSE and absolute error by station and lead.

## Results

The file was locked at 11:33:06 UTC before the first eligible observation. The two earlier private prediction files reproduced exactly. Their digests and the method hashes were checked.

The registration used 27 supported earlier 25-hour blocks. All 356 future targets were retained at four stations. Without the guard, each alternative would change 284 of the 356 predictions. Neither guarded method changed any prediction.

Two synthetic checks passed. The new private forecast digest is 04f66d9f9a7f2ccee23196951a736381eaf17b99f006b2580ac763a5f7754767.

## Physics

An unusual discharge pulse can replace the water occupying a reach. The response of concentration to that pulse remains uncertain.

## Prediction

The guard retained the prior series. The comparison that remains open is whether either alternative would have done better during this pulse.

## Decision

Keep the forecasts sealed. An unchanged estimate cannot demonstrate a new improvement. Evaluate the two unguarded alternatives after the full observation window.

## Limitations

An earlier publication supplied the only model state. Multiple methods on it are correlated and the first day is incomplete. Upstream and downstream gauges are also correlated.

This supplement was selected after inspecting older experiments. It does not represent a second launch or an official forecast.

## Reproduction

After January 14 2027 at 12 UTC verify all three retained prediction files against the same settled measurement snapshot with score_flood.py. See README.md.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the forecasts sealed. An unchanged estimate cannot demonstrate a new improvement. Evaluate the two unguarded alternatives after the full observation window.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flow-forward-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flow-forward-20261231.json)
