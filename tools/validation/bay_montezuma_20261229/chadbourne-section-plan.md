# Divide the Chadbourne section without manufacturing a second volume

Registered 29 December 2026 UTC before inspecting the detailed 477
hydraulic sections in this investigation. The [source lines](axis-source.md)
and [independent terrain checks](chadbourne.md) identify a 689 m
northern and a 631 m southern arm inside one 1,303 m model reach.
The nominal width of the single reach appears comparable to the
two combined. DWR centerline length alone cannot establish
whether the existing section table includes both arms.

## Inputs and first checks

For reach 477 only, examine the two distinct frozen 2026 branch
geometries used for the [six development replays](gate-replay-plan.md).
Read the channel ID, directed nodes, hydraulic points, true section
knots, length, roughness, external and gate incidence at nearby nodes
and whether any station falls inside the proposed division.
Do not use dynamic stage, velocity, flow or salinity responses.
Require consistency of IDs and the actual release section projection.
Check the virtual top widths at the +0.5, +1 and +1.5 m screens,
and the upstream, middle and downstream elevations, independently
from the one-foot land surface. Compare their approximate position
on the full DWR line, accounting for its orientation and preserving
the photographed bounds.

## Candidate parameterizations

Use the mean of the two median width estimates at +1 m on
each arm, without reference to any forecast. Use width fraction
f = ws/(wn+ws). Check the same construction at the alternate
land-surface levels. No manufactured bed profile. Neither a
tributary nor a screening prism is added.

* **Exact split control.** Duplicate the entire 477 path in
  parallel between the same two nodes. Scale widths and wetted
  perimeters by 1−f and f at every supplied knot, keep elevations
  and hydraulic lengths unchanged and scale the initial branch
  flows by the same factors. Pressure and flow should be unchanged
  in the symmetric mathematical limit.
* **Shorter route.** Keep hydraulic length identical so area and
  volume still sum exactly. In the shorter arm only, account for
  the 58 m path difference in frictional length by multiplying
  n by the square root of (L−Ln+Ls)/L, using the measured length
  difference, not the rounded 58 m. Do not shorten unsteady
  inertia or implicitly rescale the branch storage.
* **Two additional banks.** Keep the preceding split and length
  effect. As a bracket only, count one extra vertical bank per
  arm over the separated length. Add its vertical wetted height
  above the existing bed to each arm's scaled perimeter, weighted
  by the measured divided length over the total 477 length. Test
  separately if the existing stored perimeter or cross-section
  cut already accounts for those banks. The two-bank bracket
  is ineligible if the interpretation is uncertain.
* **Different curvature.** Keep the top widths, volume and
  shorter frictional length. In place of extra banks measure
  direction mismatch over each photographed axis, using
  [the test of continuous turn history](bend-memory-plan.md).
  Add the derived velocity-head cost only over the measured
  portion. Report 0.5, 1 and 2 width response lengths and
  pressure-free geometric uncertainty. No transfer if the
  response length sensitivity exceeds 25%, or if one turn
  contributes more than half the isolated cost.

The 477 geometry may not have a hydraulic node at each side of
the secondary arm. Avoid inventing junction levels. Treat the
full-reach parallel flow as a homogenized comparison with
common equivalent end sections. It cannot imply an exact split
location, observed mass transfer or independent storage in the
shared portions.

## Numerical safeguards and decisions

Verify summed area, volume and top width to one part in a trillion
relative to the observed maxima at all knots and common test
stages, nonnegative resistance, continuity of the split and
positive width when wet. Check static parallel conveyance and
its ratio from +0.5 to +1.5 m. The symmetric control must match
the original conveyance. No separate branch-width combination
may use new measured skill as input. Require total width within
25% of the two-arm combination near the fork, one unambiguous
inlet and outlet ID and one inherited control assignment, and
report other obstructions. If eligible, register a separate
replay challenge. Keep the current model unchanged pending
that test.
