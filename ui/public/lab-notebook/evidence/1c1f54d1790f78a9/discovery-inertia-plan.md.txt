# Can the measured tide drive the residential basin without a calibrated delay?

Registered 29 December 2026 UTC after the [single October stage check](discovery-preflight-summary.json).
At DBI, near the eastern entrance, the original model's principal lunar
semidiurnal constituent (M2) is early and large. At DBD in the residential
interior, the error is still larger in time. The full October 3 measured
M2 amplitude was 1.056 ft near the entrance and 1.078 ft inside. Simulated
water lost amplitude instead. Test whether part of this reversal follows
from inertia of water in the approaches. Do not use the observed phase
or amplitude to select a coefficient, alignment or opening.

## Independent forced-water experiment

Use the [verified station pair](discovery-gauge-support.json),
[instrument interpretation](discovery-measurement.md), the archived
pool hypsometry and the existing entrance traces. Treat measured DBI
as an imposed history in this laboratory-style reconstruction only.
Measure accuracy against DBD. Do not call this a forecast. Do not use
a measured future or target to initialize, tune, interpolate an opening,
fill missing targets or supply a live model. The October 3 case motivated
the study. Report August 19 and November 2 as separate development
challenges followed by September 3, October 18 and November 19. No
other dates or observations.

In the absence of measured west levels, both openings see the
same DBI forcing in the primary experiment. Keep this limitation
explicit. Shift only the second forcing by a physically bounded ±5
and ±10 min to check whether plausible propagation across the
1.62 km reach reverses a conclusion. Do not shift the target or
the primary forcing. These sensitivity runs are conditional and
must not be selected by error. Reconstruct substeps by linear
interpolation between paired quarter-hours. Use contiguous forcing.
Start the pool at the first measured exterior level with zero
flux. Omit a full day for startup. Stop at the last common eligible
forcing. Omit missing validation records. Require at least 400
observations per reported period. Check a two-day startup omission
and hourly subsampling separately.

## Registered physics

Use the original Discovery Bay volume from the integral of linearly
interpolated tabulated water area. Measure level in metres, volume in
m³, time in s and Q positive into the body. The existing effective
opening area C is 1125 ft² at each connection. Keep it fixed. A
static open connection obeys H − z = Q |Q| / (2 g C²), with H the
imposed level and z the basin level. A closed direction has zero
discharge. Enforce that condition in the constitutive law.
Compare the following without fitting.

* The archived east-only inflow and two-way west entrance, the
  fully open pair and the pair preserving total flood and total
  ebb conductances separately. Include direct DBI as a no-basin
  reference.
* Add only plug inertia at each entrance. The additional head is
  L/(g A) dQ/dt. Use the two registered visible full lengths
  from [the inlet geometry](node-197-geometry.json), rounding
  neither length. Use A = C as the effective moving area. A larger
  true section may have less inertia. Repeat at A = 1.5 C and
  A = 2 C. Test the two-way pair first. Check the earlier
  directional-total alternative independently. Keep the same
  A for opposite directions, so that momentum is continuous
  through peak stage. Remove no dissipative head.
* As a separate storage hypothesis, represent distributed interior
  inertia by adding one third of the straight distance from each
  traced mouth endpoint to DBD to the respective entrance length.
  In a constant-width uniformly filling reach Q falls linearly
  from entrance to blind end. Its integrated kinetic energy scales
  as the integral of (1 − x/L)², giving L/3 for an equivalent
  moving plug. The straight distance is a lower-bound path,
  not a bathymetric measurement. Use A = C and the same two
  larger-area checks. Use both direction policies above. Do not
  claim the actual neighborhood has constant width or that the
  bathymetric mask supports its length.

Integrate coupled storage and both openings with backward Euler
using the analytic quadratic root for each permitted direction
and a monotone scalar volume solve at each substep. Use 60 s,
30 s and 15 s steps, with 30 s as primary. Require closure
under 1 part per million of gross traffic, nonnegative storage,
finite states, stage within the supplied table, no work from
orifice losses and no lost discharge on a sign change. Compare
the 30 and 15 s interior levels within 1 mm RMS, and report any
larger discrepancy. Quantify sensitivity to ±0.15 m common
vertical reference shift to test table sensitivity. Reject a
solution outside the actual table.

## Interpretation

Measure centered RMSE and MAE in ft, unadjusted bias for context,
signed M2 phase and amplitude and the DBD/DBI amplitude ratio.
Compare over the full post-start interval, first 120 h where
supported and the second week. Require a 1% lower across-start
mean full RMSE and lower MAE versus both the static pair of
the same directional law and the archived law. Require wins
on a majority of all dates, including more than half of the
five later comparisons, no 5% per-case or supported band loss,
smaller median absolute M2 phase and amplitude errors, and
the same aggregate sign under startup, influential-observation,
clock resolution and area checks. Report whether the sign
changes under unequal water levels or vertical reference.
A failure to transfer is evidence against a portable claim, not
cause to change constants. No material benefit claim if an
unobserved western wave can reverse the conclusion. Any success
would still need a conservative full-network implementation,
mass, TPP, regional gauges and matched comparator checks, and
real flow observations before promotion.
