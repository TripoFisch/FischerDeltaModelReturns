# Let already known forecast errors decide whether to route a new pulse

Registered 31 December 2026 UTC after the paired forecast replay and the dry-threshold experiment. This is an explicitly exploratory test using the same releases. The earlier river_response study used a recent forecast to infer local amplitude. Here the choice is between specific routes applied along an entire gauge pair, an issued calculation and a held reading.

## Evidence and controls

Use the same verified public issues at all six pairs. Reproduce their exact earlier calculation digests. Consider five numerical tracks from the preceding two experiments, namely issued, strict holding, one and two store dry-gated handovers and the one-store upstream change. No as-published hold enters estimation. For each current launch use only histories previously frozen at that launch. A past track must have been published by the current nominal start. Its target must be strictly after its own publication, no later than the new nominal issue, within its first 24 released hours and within the most recent 96 hours. Require an exact prior measurement time and a value demonstrably acquired by this nominal issue using the same provenance rules. For a shared target keep only the most recent admissible publication. Use the very same targets for all alternatives. Never open the verification database to make a prediction.

## Candidate rules

Require six distinct prior measured times. Otherwise use the issued forecast. Apply changes only to the first 24 hours after publication. Preserve all later predictions without adjustment and check equality at those times.

1. Winner uses the smallest sum of squared errors in the recent matched record. In an exact tie prefer the held gauge, then issued, then the fixed order of the three routes.
2. Pool gives each candidate weight inversely proportional to that sum of squares. If one or more tracks were exact, weight only those exact tracks equally. No parameter is tuned to a station.
3. Dry wave override. Use the pooled estimate on wet reaches. For 24 reported hours of zero discharge, do not wait for an earlier gauge forecast to have scored well in a similar storm. Test for an independently visible rise in the upstream water already travelling down the channel. Define the interval still travelling by the mapped 13-hour distance-scaled time. Use only pre-issue upstream samples in that interval. If they exceed the maximum upstream discharge during the preceding part of the 96-hour record, switch to the one-store dry-gated handover. Otherwise hold zero.
4. A conservative version of the same override requires the increase above that maximum to exceed three times the scaled median absolute deviation of the earlier six-hour upstream changes. Use the conventional scale 1.4826. Compare the same trigger applied over the winner instead of the pool.
5. An upstream change version of the conservative override sends the published change through one store if that upstream wave is visible. Use the wet pooled estimate otherwise on wet reaches and zero on quiet dry reaches.

Report prior match availability, concentration of chosen methods and dry signals. Score by the timing, exact observations, cohorts and gates already frozen in cache_forecast_20261231. Keep wins, losses and ties against the issued and both held forecasts. The pooled rule is the main comparison. Separate gains from calling a dry reach dry and gains from matching a changing river. Several hundred overlapping issue tracks remain evidence from one short month, not an independent operational test. No promotion.
