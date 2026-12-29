# Will a full-width side opening take the right fraction of a known inflow?

Registered on 29 December 2026 UTC. No new flume calculations have
been scored at registration. The [Concordia source selection](flume-evidence.md)
exposed three full sets of measurements. They are all public and
used for evaluation, with no fitting. The normalized transcription
digest is 28696f8797a5befeeb3fbc7aa602361c5d0154388872e3f3f60ee2eebf24a9b7.
No Bay archive, private period, forecast or deployment is touched.
The reported branch flow and upstream level are never prescribed
or used for initialization.

## Predefined hydraulics

Use Sturgeon's compiled Saint-Venant solver with three rectangular
channels meeting at one equal-level node. The artificial junction
is at the center of the 610 mm square intersection. Use a fixed
flat floor, the reported 305 mm wall height, full wetted perimeter
including side walls, and no leaks or storage. Set Manning n=0.009
for acrylic from the cited material range. Repeat with 0.008 and
0.010. The upstream flow, not the split, is specified at the
entrance. Impose the width means of the measured main X/B=−3
and branch Y/B=−2.951 or −3 sections at their observed distances.
Neither imposed depth is a target. Each downstream virtual reach
begins at the junction center with the appropriate half-width
correction. Use zero pressure slope at rest and equal initial
outflow shares, not the observed split.

Start at common depth equal to the mean of both outlet stages.
Ramp the supplied inflow and both prescribed tail levels together
over ten seconds. Make no concession for a forward-only outlet.
If a solution sends water upstream from one outlet, report a
direction failure. Keep the pressure at both controls and check
all depths and the net junction residual. Do not select parameters
by measured split or water level.

## Control and two alternative mechanisms

* **Level** uses the original closure, with no added loss.
* **Deflection** adds one velocity head at the side entrance,
  representing removal of the incoming streamwise direction in a
  right-angle turn. Convert the unit loss to equivalent resistance
  along the branch using the reference hydraulic radius at the
  measured downstream *control* stage. This uses side-channel speed
  in the loss calculation, which may underestimate the energy
  involved at small withdrawals.
* **Jet** assumes a contracted free jet at the sharp inner corner.
  Treat contraction as a hydraulic limit, not as observed width.
  Use the classical two-dimensional sharp slit coefficient
  C=π/(π+2). The kinetic depression is K=1/C²−1 velocity heads.
  Convert it to side-channel resistance in the same manner. A side
  intake is not a plane slit, so this tests a deliberately stronger
  and physically distinct contraction hypothesis. No contraction
  is applied in the main stream.

Set n_eff²=n²+K R^(4/3)/(2gL), with L the exact branch length and
R the downstream branch area divided by the wetted perimeter.
Neither loss alternative restores the downstream momentum carried
by the straight jet. If they fail, a further two-dimensional
experiment can test that effect separately.

## Diagnostics and rejection

Use a 0.05-second step, about 8 intervals per width, implicit weight
0.7 and 1e−9 convergence tolerance. Repeat at twice the resolution
and half the step. Run 120 s with a fixed maximum extension to
240 s only for unresolved settling. Require the last 10 s to
have branch share range under 0.0001 and a maximum stage change
under 0.01 mm, and mean inflow closure within 0.0001 of inflow,
with junction continuity to one part per million. If there is a
solve failure, report it. Include a still-water check, a symmetric
equal-tail control and a reversed-tail symmetry check without any
altered friction. Check the prescribed stages on every step.

Compare predicted side flow fraction with table 9.1, and depth
with each of the eight independent width means per protocol.
Report the upstream section and branch trough separately, plus
relative flow error, absolute split error in percentage points,
all-section RMSE, stage sign and any reverse flows. Check simple
mean and median tail sensitivity at central roughness, and a 3%
inflow perturbation each way. Use a conservative fraction interval
obtained by shifting the two outlet flows oppositely by 3%, allowing
0.0005 for tabulated fraction rounding. It is an engineering
sensitivity, not a statistical confidence band. Flag independent
level errors larger than widthwise spread plus 0.405 mm. Compare
with always dividing equally as the reference for split prediction.

A feasible alternative must converge to physical outflow with
no reverse or overtopping in all three reference cases at both
resolutions, with differences under 0.5 percentage point between
meshes. Require better split errors and lower stage RMSE than the
unmodified equations on at least two cases and in aggregate,
likewise at both roughness limits. If the control is invalid but
a candidate is valid, report this without assigning an accuracy
improvement. Never infer a verified split unless each central
fraction lies inside the sensitivity band. A flume success alone
cannot justify a change in the tidal Delta or a forecast claim.
