# Can a local two-dimensional tee preserve the momentum of the throughflow?

Registered 29 December 2026 UTC. The measured [Qu conditions](flume-evidence.md)
and [failure of the one-dimensional junction](flume-one.md) were
known. No two-dimensional flume runs had been inspected. Use only
the three indexed section sets received and checked in
[flume-sections.json](flume-sections.json). No station archives.
No parameter optimization or addition to a deployed model.

## Physical calculation

Use the actual Sturgeon 2.1.3 shallow-water block inside the
native Saint-Venant network. Represent the full approach, tee and
main and branch outlets to the measured control sections on a
square grid. The source X axis increases towards the inlet and the
Y axis points away from the branch. The bed is level and the
openings, with no sill or weir, span the full width. Land and walls
are inactive. Use one inflow node supplying only the reported total,
and two prescribed-stage nodes with the same section mean tail
levels as the one-dimensional experiment. Ramp from rest in ten
seconds. Do not supply the split, associated velocities or any
internal level. Keep the source width at exactly 610 mm, with the
longitudinal position of openings rounded to within half a cell.
Track the actual truncation and check both level assignments.

* Primary prediction uses the native explicit staggered momentum and
  gravity update with eight cells across each channel and a 0.05 s
  network step, stepped internally by the Courant limit. Use n=0.009
  and implicit network weight 0.7. Check sixteen cells and half the
  step. No wind, sediment or vegetation.
* Alternative one uses the native semi-implicit free surface with
  the same geometry, both resolutions and step durations. Hold
  measurement support and roughness fixed.
* Alternative two tests whether resolving the advancing jet
  depends on operator splitting at the openings. Use an explicit
  outer step four times shorter on the original grid. This leaves
  the measurement distances unchanged. It cannot count as an
  independent validation site.

Keep all nominal trials regardless of pressure fit. For a solver
that reaches stable physical forward outflow on all three coarse
cases, repeat n=0.008 and n=0.010, arithmetic mean and median
tails and 3% higher and lower total inflow on that grid at the
original step. Do not change the full-width split or selectively
discard a condition in response to an unfavorable result. Failed
integrations or dry, reversed or overtopped results are failures.

## Numerical and physical gates

Check still water in an equal tee. Mirror the whole grid
horizontally in the representative 30.8% case at nominal resolution
and compare shares and widthwise levels. Exchanges use the
accumulated signed native face transfers and screen against
independent changes in water volume. Include the full 10-second
ramp and preserve rejected steps. Require continuity within one
part per million relative to total throughput, boundary stages
within 1e−9 m, strictly positive water below the walls, still levels
within 1e−8 m and mirror residuals below 0.05 share points and
0.05 mm in width means. Stop trying to qualify a scheme if its
basic symmetry or still-water test fails. Continue diagnostics.

Align the measurement coordinates with widths of cells, using
linear interpolation of section-mean levels between neighboring
rows or columns. Preserve all eight non-control section errors
and the two differences between internal edge cells and imposed
control stage. Withhold any claim of measured split accuracy if
an internal edge mean differs by more than that control's
widthwise spread plus 0.405 mm. Compute the physical split from
the sum of signed transfers across the branch outlet divided by
measured total inflow, averaged over the final ten seconds. Compare
normal and reversed flows on net, not individual eddies. Record
transient and mean pressure and the main-outlet volume.

Inspect after 120 seconds and extend once to 240 seconds if needed.
Use one-second interval discharges and section means. Apply the same
settling thresholds as the previous trial, one part in 10,000 in
share and final discharge closure, 0.01 mm in mean section heights.
If unsteady, keep the final ten-second diagnostic and report that
it fails the steady comparison. Never average away a false return
flow. The measured three-percent bands and internal-stage tests
are inherited from [the one-dimensional protocol](flume-one-plan.md).

Require the correct split direction on all three settings and a
mean absolute share error below both an even split and the
one-dimensional jet calculation. Require lower combined section
RMSE than the one-dimensional jet calculation. Require these at
both resolutions, under the roughness checks and on both solved
schemes, as well as a share change under 0.5 percentage point
with refinement and with reduced coupling interval. All three
nominal splits must enter their measured uncertainty ranges to
claim verification. Report near misses separately. A diagnostic
failure still informs later tests but does not justify a permanent
change to any river junction.
