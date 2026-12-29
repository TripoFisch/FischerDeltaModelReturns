# Can a finite slough cell represent a bank instrument better?

Registered 29 December 2026 UTC after the [map study](tp-map.md)
and the [switch diagnosis](tom-paine-switch-plan.md), before testing
these support choices against the station history. Use the six shared
2026 [development replays](gate-replay-plan.md) and prior site's
quarter-hour observation mask, no protected dates, extra operations,
new data fitting or shifts of the observation clock. This is a
conditional retrospective test. It cannot establish live forecast
skill or recalibrate the instrument. Retain all raw station evidence,
candidate definitions and the current deployment.

## Primary and two alternate reconstructions

Keep channel 185 and the current seven-cell calculation. Do not alter
water, concentration, station inventory, control logic, initialization
or observation timestamps. Use the same instantaneous model state for
every station operator. Score 177 ft legacy interpolation as control
in every case.

1. The primary finite-volume representation is the first channel
   cell's mean (existing channel_cell). It tests a bank sonde viewing
   slough water, rather than the instantaneous endpoint blend.
2. Use the same legacy interpolation but locate it at DWR's documented
   platform, 19.77 m along the source axis, instead of 53.95 m.
3. Keep the documented position, but use conservative limited linear
   reconstruction about the first cell center. In cell units use
   minmod of twice the first-minus-node value and second-minus-first.
   Mixed node water is an inflow constraint only when flow points
   from the node into the channel. At zero or outward flow keep the
   resident cell mean. This correction integrates to zero over the
   first cell and cannot introduce a maximum or minimum. Repeat without
   the direction condition as a physical sensitivity.

Use exact physical positions from tp-map-points.json. Apply the same
two alternate formulas at the surveyed stage coordinate, the deployed
distance and ends of the 10 m and 50 m uncertainty projections.
The farthest position still lies in the first half-cell. Keep the
node itself as a separate stress test. Do not choose any coordinate
from measured outcomes.

## Numerical and forecast criteria

Check the simulator's observation against the explicit linear weights.
Require all unchanged forecasts and ledger controls within 0.00001
µS/cm of the existing histories in a new no-edit replay, with the
previous 1 ppm balance checks. Compare numerical exposure to the
independent parallel 477 control in October, August and November,
recording peaks and errors both before and after a switch. A result
cannot waive any water, stage or EC veto of that experiment.

At TPP measure RMSE, MAE, bias, mean and de-meaned error against
the recorded station. Compare to the held start reading and DSM2 only
when both cover that station on the identical clock. Retain each full
case, first 120 hours, second week, each forecast day and 25 h means.
Report coverage, gaps, isolated extrema and sensitivity to deleting
the single largest difference in squared errors and to scaling observed
EC by ±0.5% and ±3%. The latter scenarios are sensitivity tests, not
confidence limits. Include transfer to Nov 19 only where the original
station mask has support. Preserve the original regional average over
233 site-start pairs and hold comparisons, and show the change without
counting any hypothetical score at another site. Do not infer another
model's error at TPP from the regional DSM2 result.

Require at least 24 observations per band in supported full cases
and 12 per reported day. Screen for at least 1% lower unweighted
mean full-window RMSE, lower MAE, wins in at least four cases and a
majority of those with coverage, no >5% case or lead band regression
against the original, no loss in count versus persistence, and the
same aggregate sign under each observation stress. Keep missing or
sparse dates separate. Withhold point improvement if conclusions
depend on a 10 m displacement. Inspect 50 m sensitivity separately.
Check whether a changed operator moves closer only by suppressing
swings. Any candidate needs a separate tracer resolution experiment
and independent station or period before adoption. No production
change or generalization to other sites here.
