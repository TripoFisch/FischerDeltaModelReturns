# Is the small flow reversal real when both sides of a gate settle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-settling-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

In the six near-equilibrium cases the idealized continuous model settles without reversing in 8 to 24 milliseconds. The discrete time rule predicts a small reversal even when its nonlinear equations are solved very accurately. A different time rule avoided those reversals but worsened both ordinary controls.

## Question

At constant outside level, how does the continuous storage equation compare with a theta-weighted discrete step near equilibrium, and how should the end flow and the integrated exchange be interpreted?

## Method

Use the archived six all-gates pre-stop states and their earlier reference solutions in hope216-equilibrium. Include those six full steps and first 1/16 retry steps. Reuse all eleven manufactured cases, including exact rest and both ordinary two-centimetre offsets. No new measurements, field dates, reserved observations or live forecasts. The predicate is a constant outside stage over a single isolated step with all active weirs submerged and no imposed exchange other than those gates.

Compute the exact settling time from the volume curve and the active weir laws. Integrate the transformed differential equation on each piece of the actual area curve, split at storage knots, then invert time monotonically to find the end state. Verify times against independent numerical quadrature for both signs. Check no post-equilibrium overshoot, mass balance, stable endpoints and the time-varying role of dt. Retain any failed controls.

Compare the prior theta = 0.6 reference using recorded prior flows with a reconstructed theta = 0.6 using gate-law prior flows, a fully implicit endpoint diagnostic, and the continuous solution. Test whether the first two produce a change of flow direction without an imposed stage change. Compare end flow, theta-weighted net volume, full exchange scale if opposing terms were treated as gross flow, and actual storage difference. A weighted absolute sum is a diagnostic only. It is not a claim about how tracers were advanced.

At the two-centimetre offsets include a time-refinement control for the equation with the same constant stage. Reject a general change of time integration from these isolated tests even if a different rule performs better for the six flat boundary steps. Do not change production solvers, their tolerances, gate properties, releases or flags.

## Measured

Settling time, head, signed end inflow, one-step storage change, weighted flux terms, sign reversals, quadrature difference in seconds, exact-equilibrium controls and ordinary-flow time refinement. Require time agreement within 1e-7 seconds or 1e-9 relative and numerical water closure within 1e-6 cubic metres on the reduced equations.

## Results

The same six prescribed levels and pre-step states imply a continuous net water movement of just 6.8 to 61.2 millilitres. Exact integration to equilibrium took 0.00817 to 0.02425 seconds. The existing step lengths ranged from 75 to 300 seconds. Numerical quadrature confirmed settling times within two billionths of a second across all controls.

With the previous flow weighted at 40 percent, the weighted previous volume exceeded the gap to equilibrium. The calculation overshot in all six original intervals and the corresponding six shortened attempts. Reconstructing the previous gate flow directly from the head preserved the reversal. This same sign test matched all 23 intervals for each of the three discrete balances.

The existing time rule predicted an outward flow of 1.1 to 3.4 litres per second at the end of the original intervals. Net volume error was 3 to 27 millilitres. Adding the magnitudes of the two opposing weighted terms gives 0.10 to 0.90 cubic metres. That sum illustrates cancellation and is not an observation of transport.

The fully implicit control prevented overshoot. In the two ordinary cases with an initial two-centimetre difference in levels, it raised the absolute storage error from 421 and 436 cubic metres to 1,991 and 2,077 cubic metres over 150 seconds. Both rules improved with shorter steps. The existing rule kept the smaller error at every refinement.

## Physics

With a single constant exterior level, static settings, no other sources and the instantaneous weir law, the pool must approach equilibrium without crossing it. This conclusion is specific to the equation. A real gate may experience inertia and varying levels.

## Prediction

No forecast score or comparison to another model.

## Decision

Retain the existing time rule. Investigate a local calculation that stops flow at equilibrium under the restricted physical conditions verified here. The study changed no installed model code.

## Limitations

Prescribed stage may actually represent rounded or interpolated gauge readings. Real water may continue to move due to inertia, local head differences or variable stage. These tests use an instantaneous weir law and a single well-mixed storage curve.

The original and shorter attempts share starting states. The manufactured controls and time refinements test the numerical method. They do not measure field conditions or tracer transport.

## Reproduction

See the method guide for the environment. Add tools/validation/hope216_equilibrium_20261230 to PYTHONPATH and run python -B tools/validation/hope216_settling_20261230/verify216.py from the repository root. The previous numerical controls and their geometry are required.

## Record history

- 2026-12-30 · Registered 2026-12-30T19:18:52.602929+00:00 before evaluating new results.
- 2026-12-30 · Completed 2026-12-30T19:23:28.551772+00:00 after reproducing the source cases and verifying the registered comparisons. No adjustment to the model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-settling-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-settling-20261230.json)
