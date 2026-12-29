# Do the measured Dutch shares follow conveyance, pressure or velocity head?

Registered 29 December 2026 UTC after examining the eight estimated
[water shares](sill-observations.json) and
[uncertainties](sill-evidence.md). This is an exploratory hydraulic
diagnostic. The results are visible at registration. Do not optimize
against them or describe these tests as blind or as field forecasts.
Use only channel dimensions, material, observed flow regimes and
the laser ratio for geometrical forcing. The figures serve as four
paired conditions per stage. No use of working forecasts or river
measurements. These short calculations are independent reduced
models. A Sturgeon block, if attempted, needs its own registration.

## Conditions

Use 1.60 and 0.70 m as the main and side widths, taken from the
crest and bank footprints around x = 12 m in the RF4 plan. These
are rectangular waterway approximations. The residual width
(0.30 m) is occupied by the divider. Test narrowing each channel
by 0.10 m separately, and widening each separately by 0.10 m.
Apply B1 and B2 approach depths and discharges in all four runs
of their respective regime. Use horizontal levels throughout to
form mean depths, with a common unmeasured tail. Measure friction
over 12 minus the midpoint of the 4.00–7.95 m interval, equally for
each branch. Use depth and area from [the evidence](sill-evidence.md).
For the first test the rise of the sill is 0.10 m times one minus
the measured fraction of the reference area. Count the over-crest
path from x = 7.95 to 12 m only where submerged.
The elevated strip upstream of x = 4 m is closed. Resolve
the additional overtopping path separately from a blocked control.
Use 0.100 m as the nominal crest and 0.092 m as the alternative.
An additional check uses the latter height with low water
explicitly restricted to the inlet as described in the text.

Take the Strickler-style exploratory value n = d90^(1/6)/26 with
d90 = 0.0029 m. Apply 75% and 125% to both branches as alternatives.
This is a sensitivity assumption, without an independent estimate
of mobile-bed form drag. Check depths and flows at ±5% independently.
Keep all these factors separate, including any change in the low
flow crest state. Check the 25 and 75 mm design heights in place
of reconstructed bed heights, integrating B and C along the
sill. Do not force the low water opening to vanish.

## Equal head to the common tail

Use the central widths at each stage. Compare all of the following.
Use g = 9.80665 m/s². In each formula Qs + Qm equals inflow exactly.

1. **Parallel conveyance.** Give both branches the same friction
   slope. Set Manning flow losses equal, with each rectangular
   hydraulic radius evaluated separately. Do not account for the
   divider. It provides a simple baseline. DSM2 does not enter this test.
2. **Face exchange.** Add the kinetic energy of transverse flow
   through all submerged faces to the side path. In head units
   this is (Qs/Awet)²/(2g), consistent with one full mixing loss.
   The two faces can supply water in parallel. The measured sill
   and wetted crest heights control the area. Include axial
   outlet velocity head plus Manning losses in both arms.
3. **Incoming stream loss.** Keep those head terms, adding a
   full approach velocity head to the side path when water must
   turn into a constrained side passage. This tests a strong form
   of the passing-current hypothesis under a parallel diversion.
   Permit straight entry through a submerged crest by reducing this
   loss in proportion to the inlet's share of available wet area.
   If no positive interior root is possible, record failure and
   the reason. No clipping or fitting.
4. **Direction of entry.** Retain the second method but scale
   transverse kinetic resistance by converging flow towards the
   end of the inlet. Assume each wetted strip turns around the
   downstream nose. Its available velocity normal to the sill is
   reduced by the projected cosine for the distance to the end,
   equivalent to a transverse travel width of half the side
   channel over the hypotenuse of this width and remaining distance.
   Integrate the projected wetted heights, treating an overtopped
   downstream dam as direct exchange. This directional hypothesis
   has no fitted length. Repeat with full side width and with
   coordinate reflection as controls. Reflection should reverse
   tilted design cases B and C but leave uniform beds unchanged.
   Keep the measured laser area while representing the directional
   slope by a linear ±25 mm ramp in B and C. A mean-rise-only
   variant discards that direction. Use at least 128 slices and
   double their number as a convergence check.

## Screen

Report all signed predictions, mean absolute share errors in
percentage points and inclusion in the published spans for each
stage. Check mass closure below 1e-10 m³/s, positive areas and
0 to 1 interior splits. Flag refinement changes above 0.05 point.
Call an approach conditionally useful only if it improves on
the reference for all eight trials combined, improves the low-flow
mean, places all high-flow estimates inside the plotted ranges,
and recovers at least 75% of the observed A1–D1 difference with
both B1 and C1 in between. Require the mean share at high water to
exceed that at low water for each test and high-water variation
between largest and smallest to remain under five points.
Do not optimize the sign of the B1–C1 difference. Preserve all
sensitivity failures. Verify if a useful result survives the
height convention, submergence status and width brackets before
applying it anywhere else. All eight inlet shares must enter the
plotted ranges before claiming even a conditional match. The
field network and published settings remain untouched.
