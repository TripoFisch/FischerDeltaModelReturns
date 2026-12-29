# What changes when we give the model the real future currents?

How much of the forecast error comes from predicting the tide, predicting the gradient or moving salt between layers?

## Design

Keep the original prelaunch acoustic bin geometry fixed and the same first-fortnight spin-up. Compare forecasts to three explicitly retrospective calculations substituting observed future mean flow only, observed future horizontal gradient and midpoint only, or both. Mark every substituted result conditional. For missing future drivers use the predicted driver to maintain integration history and disclose where that happens.

Score comparison rows only when measured current, measured horizontal end members and the respective verification target exist. Compare to the preissue harmonic forecast and the first-fortnight mean salt control on the identical subset. Separately compare the archived bounded profile under the identical future drivers with gaps forcing the earlier state reset.

## Evidence and decision

Report errors separately at the three sites. Never add conditional scores to the causal leaderboard. Require exact equality of no-substitution forecast and previously sealed values.

## Calendar and protection

Source 6309a0b3d07a467502d90a16276b7fcfcb024f0d. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Up to two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests or deployment. Forecast issue 00 UTC on day 15 with inputs ending strictly earlier. These replays use revised historic archives and cannot establish as-issued availability. Each historical season has appeared in earlier diagnostic work.

## Limits

Holding the observed mean directly removes one component of velocity error. Conditional salt gradients share one gauge with the verification pair. These are mechanism checks only.
