# Does a depth or friction difference give the right kind of pressure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-driven-tide-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Changing effective inertia transferred better than changing drag, at an implausible cost.

## Question

An arbitrary local head is not a portable solution. Is the response consistent with an error in the resistance of a reach or its inertia?

## Method

Use only the pre-issue model q and measured discharges to fit separate contributions from drag and acceleration. Predict perturbations from the future modeled discharge. Require a positive effective inertia and resistance. Compare unconstrained and passivity-limited corrections with the original prediction and idealized pressure bound. Test held-out sections and the error magnitude from a single harmonic versus a semidiurnal plus diurnal basis. No future field data in the fit.

## Measured

Include zero forcing and sealed box checks. Keep the same four gauges, pre-issue cutoffs and exclusions, include the original prior in every comparison. No extra water or imposed future observations. Close volume to at most 1e-6 of gross flux and keep finite free-surface changes smaller than the measured tidal range and response current below the earlier screen at every channel. Compare site, date, week, day 14, derivative timing, omitted station and peak demand. Strictly diagnostic before any transport replay. No deployment.

## Results

Removing each target meter from calibration gave 255.61 m³/s against 265.82 for the baseline when varying inertia alone. Twelve of 24 improved. Drag alone rose to 273.38 and fitting both gave 265.60.

The combined unconstrained fit demanded a factor as low as −3.43. Even with positive coefficients the effective inertia-only fit required a factor of 9.14 on at least one reach and one full-period fitted loss above 5%.

## Physics

Inertia affects phase and resistance affects dissipation. Inferring extreme geometry or a negative resistance from a local fit is physically unsupported.

## Prediction

The omitted-location improvement under the inertia restriction merits a geometry test. It cannot justify the fitted coefficients.

## Decision

Reject parameter substitution. Compare survey-supported widths, depths and in-channel stage first.

## Limitations

The amplitudes bound the sum of two constituents. The correction is imposed on a historical simulation. Its harmonic pressure balance is separate from verification of any nonlinear hydraulic trajectory.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-driven-tide-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-driven-tide-20261229.json)
