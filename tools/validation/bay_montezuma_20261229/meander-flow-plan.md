# Which meander mechanisms travel between the UK and U.S. flumes?

Registered 29 December 2026 UTC after the
[source audit](meander-evidence.md), before numerical comparisons.
The 42 discharge values were visible. This is a fixed transfer test,
without a blind claim, new fit or deployed change. Use B20 and B21
for the development check and VB201, VB204 and VB207 solely as
an external challenge of the identical formulas. Neither site may
supply a tuned friction parameter. No station, private or forecast
data enter here.

## Inputs and controls

Use [the reduced archive](meander-observations.json), corrected
depth and printed slope per row. Inputs are roughness, plan and
cross-section, slope and water depth. Output is total m³/s.
Use n = 0.010288586637464764 and exchange coefficient
k = 0.014131587447341037 from the already completed straight
FCF laboratory study, fitted.exchange under
[diagnostics](../bay_compound_flume_20261229/diagnostics.json).
The smooth surfaces take the same n on both sides. Never apply
the rod drag to the Vicksburg concrete. Values from related
apparatus made this an internal transfer in the UK. Also calculate
with n = 0.012, the published but unverified U.S. value. Preserve
the same shape, depth and length conventions between facilities.

For a path of hydraulic radius R and total travel length L per
valley wavelength W, let its resistance be
`a = n² L / R^(4/3) + K/(2g)`. Head drop per wave is
`H = W S`, g = 9.80665 m/s². With no coupling,
`U = sqrt(H/a)`. Distance along the main channel is W times
the printed sinuosity. Straight floodwater travels W.

* **Single path** is the reference. Use total wetted section,
  all wetted solid boundaries and the main path length. No
  added losses. Include a straight valley control ignoring
  excess distance to reveal the size of the path correction.
* **Divided section** carries the main flow in the wetted
  trapezoid plus the column over its top. The rest of the
  rectangular valley above the banks flows separately with
  the floodplain bed and outer walls supplying drag. At bankfull
  and below, only the main path exists.
* **Turning loss** adds `sum(sin(delta)^2)` in the main path.
  For a periodic idealized bend plan, integrate the signed
  rotation of the tangent over successive sections spaced
  one nominal bankfull width apart, rounding the count to a
  whole number of sections per wave. Average over four offsets,
  0, 1/4, 1/2 and 3/4 of that section. Opposite bends cancel
  only within a given section. Normalize arc and tangent travel
  by the reconstructed wave length before placing cuts. This
  tests the same loss idea as the survey-derived Montezuma trial
  under known geometry. Do not add extra length again.
* **Vector exchange** additionally transfers momentum between
  the main stream and overbank water. Approximate their mean
  direction cosine by 1 / sinuosity. The impulse per density
  is k times contact area times relative speed times vector
  velocity difference. Project that vector onto each path
  with opposite signs. For a divided section the two contact
  curtains each have height above bank and meander length.
  Include a collinear control and a vector-only version with
  no extra bend loss.
* **Upper sheet** is the high-risk alternative. Below bankfull
  depth, water takes the full meander. Above it, let the whole
  upper sheet cross the meander in a straight path, with
  bed friction only on the benches and outer walls. Couple
  along the horizontal channel opening of width equal to
  bankfull top width and length equal to the meander. Suppress
  this contact linearly as sheet depth goes to zero, reaching
  full strength at sheet depth equal to bank depth. Retain
  the independent vector exchange, both with and without
  added bend drag. This deliberately compares two different
  hypotheses for the location of momentum transfer.

For two streams solve for positive speeds satisfying their
separate head budgets multiplied by cross-section. Vector
exchange must remove a total power per density of k times
interface area times cubed relative speed. Require normalized
residuals under 1e-8 for power and momentum. Verify single
path at bankfull against adjacent states within 0.1% using
a 1e-7 m depth perturbation for the continuous divided and
upper-sheet formulas. Ensure positive conveyance, forward
flow, sign invariance of turning losses, monotone discharge
versus depth at fixed slope, and no discrimination between
labels for identical physical inputs. The single path can
have a mathematical jump when the full floodplain perimeter
enters. Record this limitation explicitly.

## Tests and transfer

Report each geometry separately with discharge error in physical
units, median and mean absolute percent errors, signed bias
and counts within 5% and 10%. Compare primary mean absolute
percentage error in each UK series and the three U.S. geometries
separately and with each geometry weighted equally. Show every
individual estimate. At the three matched U.S. depths check
ordering and the ratio of predicted to observed capacity loss
from sinuosity 1.2 to 1.571. Require correct ordering and
50% to 150% of that contrast for each depth. Also check
the observed path-length-plus-shape effect against a control
using sinuosity alone.

Repeat at 0.012, half and twice the coupling coefficient, half
and twice the turning interval, raw depth in place of corrected
depth, nominal slope with the corrected depth, and ±1 mm
uniform depth shifts. The latter bounds sensitivity only. Actual instrument accuracy
was not established in the audit. Keep failed numerical runs
visible. An alternative merits a field hypothesis only if it
passes the numerical checks and U.S. contrast, lowers average
absolute percentage error over both the single path and divided
controls at **each facility**, and does not worsen an individual
series by more than two percentage points against the divided
control. Require both facility gains to survive the roughness,
depth, length and shear checks. No extrapolated 14-day claim.
Any test with native software or Bay data gets a new record.
