# Does recent inflow still surround the Tom Paine pump platform?

Registered 29 December 2026 UTC after the old demand and September
loss studies. The platform is in the first 20 m of a small slough in the
[imagery and station study](tp-map.md). Open-looking water begins
approximately another 39 m west. There is no evidence of a new connected
canal or a measured residence volume. Test a *subcell* memory of existing
water. Do not add a boundary or alter storage in the solver. All six 2026
development periods, 15-minute forecasts, unaltered timestamps, same
CDEC calibration and quality rules as [the demand plan](demand-switch-plan.md).
Never move a point to improve a score. Separate the 332-hour case with
later readings unavailable at launch. Exclude all restricted dates.

## First test what can actually arrive

Reconstruct source EC and sign with the archived connections at 151.
Check that channel 185, the exogenous source and represented withdrawals
close the node budget. Preserve unknowns. At each verified time form the
minimum and maximum conductivity of positive incoming sources from the
first cell and the boundary. Report no inflow, single source and multiple
sources separately. Count the fraction inside the simultaneous range,
also under ±0.5% and ±3% reading stress. Repeat with the junction and
cell endpoint pair regardless of direction as a less restrictive diagnostic.
Compare the implied source ranges with the local sensor average by date
and with the loss on the last day of the September 3 start. Direction
matters. This is a discrete model source diagnostic, not an envelope for
all real water. If the raw source series is unavailable, retain a distinct
junction and cell analysis and describe the lost information. Never
derive an input concentration from the observations under test.

## Equal-volume memory sensitivity

Sample an ideal mixed pocket at the dead end. Use the preceding known
state through warmup, or the first simulated endpoint before scoring
if no spinup trace survives. Neither initialization may read future
observations. Use a fixed volume from the first available stored cell
volume, scaled by (19.77 + 39) / 196.60. Report the bounds from actual
volume variation and any times the pocket exceeds available water.
Check a shorter 19.77 m region and the half-cell length 98.30 m
without selection. Drive the turnover with incoming volume integrated
over each 900 s interval, using all three 300 s water records.
Use the modeled mixing-node EC as the concentration for the interval.
Compare a channel-excursion exchange using the absolute channel
volume swept in either direction. If a source-only pulse can be
isolated, include the directional mixture separately.

At volume V, resident EC P, entering EC C and exchange volume F, mixed
EC advances by (C-P) times 1-exp(-F/V). Return a packet of equal
volume at C minus the resident change times V/F. If F is zero, conserve
the pocket as is. Check boundedness and the integrated mass of the
exchange ledger to one part per million with a constant-state, a
single-event and repeated exchange controls. Report frozen reservoir and
zero-storage limits, both the point and the existing end interpolation,
and retain the official model trace unmodified. Check whether the pocket
represents plausible water throughout. This calculation is a sensor
support sensitivity only. It cannot change any boundary input, bank,
downstream concentration or flow and does not prove that coupling this
exchange to the channel would retain the same skill.

Use original histories and the two pilot common-head controls
(dcommon, drelay) only, including the two verified unchanged aliases.
Compare each against its own forecast and holding on paired readings
where available. Score day bands through day 14, centered and mean
errors, whole hours, isolated influence and both scale checks. Keep all
failed cases. To merit a later coupled trial require positive mean
whole-window change at both locations across primary periods, independent
improvement on at least three starts, no new >5% lead-band loss,
no additional hold losses, credible storage and observed turnover
support. The previously inspected August and September dates cannot
supply independent confirmation. Do not publish a replacement product.
