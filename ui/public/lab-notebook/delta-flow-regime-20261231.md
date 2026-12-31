# When does a river pulse justify carrying a salt trend forward?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flow-regime-20261231.html) · Forecast verification · 2026-12-31 · completed

Every alternative lowered day 14 error at both sides of the fork. Keeping the tide but holding the average concentration steady did best there. The same approach lost ground on later starts, especially at the main-river gauge.

## Question

Does using the same main-river hydrograph help at the fork and at two upstream gauges without hiding a later flood?

## Method

Use the pinned Delta flow-memory file and the earlier study’s admission rules for histories, publication and signed discharge. Verify the actual modeled path from Freeport to Hood, the Sacramento above the Cross Channel and Georgiana Slough. Use the direction of the channel graph only to identify the monitored corridor. A downstream hydrograph can indicate a common freshwater pulse, but cannot send salt back upstream. Test Freeport and Hood as transfer sites. Leave the closed canal and all other sites unchanged. Retain the original forecast if the common gauge lacks usable input.

Use 25-hour pieces of the issued main-river hydrograph as in the earlier experiment. On this scale the fraction of a supply replaced by an increase or decrease is bounded by one minus the smaller discharge divided by the larger. Use that fraction to interpolate between the flat control and the model drift. Compare with the same rule using branch flow where it is observed. Also test a pulse threshold. Map absolute log flow change from zero to full weight at the central 80 percent span of historical log flows, retaining the original forecast beyond the observed span. In a fourth experiment smooth the main-channel flow response using a 25-hour relaxation time for low-amplitude changes. Use the prior empirical concentration response when available, limited to the observed range and reduced as the hydrograph leaves its previous range. Compare every method with keeping the level flat and with the earlier lasting rule. Preserve the first day and fade over the next 25 hours as before.

Seal all values before joining observations. Apply the retained methods to both sides of the fork and both geographically separate transfer gauges, never changing the other sites. Verify every prediction on day one and all 350 original lead-day controls. Require a reduction relative to lasting at each primary gauge for the full set and day 14, both also below the originally issued model and DSM2. Require no larger three-day error than lasting at those gauges. Require one or more clear day 14 gains relative to flat at the primary pair. Reject if either transfer gauge regresses by over 10 percent versus lasting in any main comparison or if full and day 14 median gauge or pooled absolute error increases. Separately report days 8–14 and exclusion of December 15–17. Report a hold comparison only where an earlier observation exists. These are historical diagnostic comparisons.

## Measured

Along-network path, station and issue coverage, common and branch flow response, individual and overall errors, sensitivity to the December pulse.

## Results

Verified a connected ten-channel path and 129 supported station starts. Three manufactured tests passed. All 56,418 original full-window pairs reproduced. The first day and every other station were unchanged.

At Georgiana Slough the steady background reduced day 14 RMSE from 14.76 to 12.52 µS/cm and at the Sacramento from 14.96 to 13.24. DSM2 scored 14.26 and 14.34 respectively. The 25-hour response reached 12.62 and 13.30. No flow rule beat the steady control on day 14.

All five adjustments brought the historical day 14 conductivity count to 21 of 23 closer than DSM2, up from 19. The remaining losses were Freeport and Mossdale. The network median stayed at 57.57 µS/cm. On the full period the steady control improved Freeport and Hood, but day 14 error rose at both.

On the later three-day sample the steady control raised station RMSE from 7.66 to 8.32 at Georgiana and 7.75 to 8.56 at Sacramento. The flow-range rule held these to 7.80 and 7.94. None met every requirement.

## Physics

A shared supply can explain common movement along the river. The local branch split need not determine concentration. The delayed signal reduced some errors, but these tests did not justify replacing the existing changes during a transition.

## Prediction

The steady control was best on day 14 at the two primary sites. No flow indicator passed the later-start and transfer checks as well.

## Decision

Keep the steady-background alternative for a prospective test only. Test how forecast pulses outside the normal range change the decision. Do not modify predictions already issued or scores displayed on the web.

## Limitations

A river flow indicator does not measure upstream concentration. Withdrawals, timing differences and channel splits can decouple the signals. The two transfer sites share a river and therefore do not constitute independent weather.

## Reproduction

Verify the flow-memory forecast and geometry. Use lock_regime.py and the separate scorer as shown in README.md.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the steady-background alternative for a prospective test only. Test how forecast pulses outside the normal range change the decision. Do not modify predictions already issued or scores displayed on the web.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flow-regime-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flow-regime-20261231.json)
