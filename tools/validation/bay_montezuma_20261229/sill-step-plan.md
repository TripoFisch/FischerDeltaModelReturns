# Why do two updates give different branch shares at one Dutch sill?

Registered 29 December 2026 UTC after discovering that the
[coarse physical setup](sill-grid-plan.md) gave roughly 23%
diversion on A1 with the semi-implicit update, and about 3%
with the explicit update, both under their settling limits.
Similar differences appeared for D1. This is a numerical
diagnostic with fixed inputs. The observed fractions will
not determine a preferred scheme or tolerance. No calibration
or river records. Preserve all earlier numbers.

## Paired controls

Use the unmodified Sturgeon 2.1.3 native build. The momentum
form, adaptive steps and pressure treatment under review are
in crates/fdmr-math/src/shallow2d.rs. Keep the same open faces,
water density, roughness, terminal levels and flow ramp as in
the previous study, unless one of these explicit controls
says otherwise. Always compare the two schemes on equal cell
arrays.

* Start with the measured A1 condition on the original 0.1 m grid,
  including the outlet threshold y = 1 m at x = 12 m.
  Continue from rest for 960 s even if earlier blocks appear
  settled. Report one-second net discharges and approach pressures
  in 20 s windows ending at 120, 240, 480, 720 and 960 s. Include
  internal crest-to-side and dam-to-side fluxes, stage peak and
  velocity proxies from the signed transfers. Retain previous
  boundary, mirror, and whole-system closure checks and compare
  480 s output to the original. Non-reproducibility beyond
  0.05 share point blocks interpretation.
* Set the main-grid step to 0.025 s for the identical A1 run.
  Both acoustic and advective substeps should fit inside one
  network step at this spacing for low current. If they agree
  within 0.5 share point on that run, check 0.0125 s as a further
  time test. If they disagree, retain both and continue isolating
  geometry.
* Remove all topographic relief. Preserve the closed-bank entrance
  and the sudden 1.6-to-2.6 m expansion. Then remove the bank
  and open the full width at inflow. In the latter case equal
  depths, stages and side-by-side outlet nodes must give the
  width share 1.0 / 2.6 within 0.05 point, and cross-channel
  range of velocity at equal x under 1e-4 m/s. Compare at
  480 s and 960 s.
* Another control keeps the full 2.6 m rectangular bed, but
  supplies only the 1.6 m inlet opening on the main side. This
  separates incoming momentum distribution from the mask.
  A further control keeps the bank and raises the downstream
  dividing ridge only, with no entrance sill. If needed, compare
  a mirrored bank and offset dam. Avoid attributing an inlet
  effect to a solver error in advance.

Identify the first geometry that makes the schemes differ
by over one point. Check cross-stream exchange as a fraction
of the supplied flow and head differences at sections x =
2, 4, 6, 8, 10 and 12 m with the same mask and sign conventions.
A failure of closure or side reversal must be reported as such.
Spatially uniform controls should keep their symmetry under
reversed across-channel coordinates. Do not label a solver
defect from a difference on a particular grid alone. Check
time step, approach flow, loss at wet boundaries, inlet support
and trend over the long repetition before deciding. If invariant
tests expose a mechanism, register a separate instrumented-build
test in a private scratch tree. Do not change any live binary,
shared solver source or earlier scientific study.
