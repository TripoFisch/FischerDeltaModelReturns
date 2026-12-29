# Test the Tom Paine demand safeguard at two distinct hydraulic nodes

Registered on December 29 2026 before any new controller output.
The [field study](tom-paine-hydraulics-plan.md) found the water level
fell below 2 ft much more often in the existing August 19 and October 3
model than at TPP. The original [DWR demand](tp-hydro-demand.json) is
not a measured pump volume. The [agency modeling study](https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_3_MSSModelingAssumptionsDraft_ADA.pdf#page=44)
uses the TPP dry limit differently, and older studies describe
multiple irrigation points and vegetated channels. The TPP
instrument is 24 m from node 151. Node 152 is about 896 m from
the instrument by air and 1,376 m along the modeled channel.
No CTL assumption is a verified operation.

## Hypotheses

Keep the [original six 2026 starts](gate-replay-plan.md), 300-second
controls, gate, Manning resistance, channel geometry, all demand
time series, thermal and marine boundaries, warm-up data and
conservative transport. Change **only** the four instantaneous
withdrawals for diversion and seepage at nodes 151 and 152.
Scheduled seepage at 152 is zero in the inputs checked so far.
Every trial uses only the prior solved state, applied at the next
step. Preserve the initial applied command until the first update
and both time-centered water histories. No interpolation in time
of a future measurement. Compute the controls for the entire
seven-day hydraulic warm-up as well as the evaluation. Use the
original solver, except for a separately identified robustness
check using the minimum inlet equation. No new monitor corrections,
unobserved operation inference, protected year or reserved test.

1. Reconstruct the published archive shut and resume rule at the
   original common reach head. Verify exact withdrawal identity
   against **each** saved original at all steps. Require the pilot
   reconstruction to recover the full model outputs before
   interpreting changed withdrawals.
2. **Documented alternative**. Apply the 1.0 and 1.3 ft surrogate
   discussed in the agency study to the same four sources. Off
   at or below the low endpoint, resume above the high endpoint.
   This bounds the dry-cell treatment only, not the full DWR
   implementation. No accompanying change to diversion allocation,
   roughness or observed opening status.
3. **Separate heads**. Give each node its own feedback, using the
   same 2.0/2.2 ft deadband and prior memory. Use the upstream and
   downstream ends of 185. Keep each original demand and no new
   pump connection. Pressure and channel drawdown can differ at
   these two locations.
4. **Distributed activation**. Test a continuous fraction of the
   local rated demand between the existing two limits. This is
   the aggregate behavior of a continuum of equal-capacity
   withdrawals activating at thresholds spread uniformly from
   2.0 to 2.2 ft. Unlike previous rules it has no hysteresis.
   Use each node's own last level. Test the same fractional model
   driven only by the common head as a control. These are limiting
   cases without measured pump elevations. No fitted smoothing
   width or phase. Never smooth the stage output itself.

## Pilot and rejection

Screen all six archived model heads by replaying commands on fixed
water before changing simulations. After the first exact archived
reconstruction (August 19) test the four methods dynamically on
that date and on October 3. Use November 2 as the high-stage
check. Where none of the proposed rules changes any applied flow
over warm-up and the forecast, the archived trajectory is also
its exact counterfactual, with a digest and equality check. For
any different source, simulate the complete water and tracer
network. Preserve failed numerical results. Reject nonfinite or
negative salt, prohibited positive withdrawal, flow greater than
scheduled demand, dry-state failure, changed imposed stage,
unexplained initial storage, any 1 ppm mass or continuity breach.
Require unambiguous local command identity, timing, volumes and
step counts. Count retries and compare branches before attributing
a change to a physical process.

Require lower average raw and mean-removed stage error and lower
average conductivity error on the two drawdown pilots for a
forecast improvement. Include local and wider harm, error after
excluding the single most influential sample, hourly support,
demand shortfall and threshold crossings. An approach reducing at
least one of stage, conductivity or exposure to an arbitrarily
small stage difference can continue as a mechanism check if no
identity or physical check failed. Use the remaining dates and the
full [competitor and regional checks](discovery-entrance-plan.md)
for such challengers. Report the actual lead-band checks, nearby
station counts, and paired comparisons only where supported.
Require robustness to the equivalent 477 ordering and minimum
inlet formulation, no over-5% harm at any historical station-band,
no fewer wins against DSM2 or persistence, no worsening of spread,
and independent support for the trigger before any promotion.
No release change.
