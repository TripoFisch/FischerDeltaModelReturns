# Can every point in a reversing opening turn at the same instant as its section?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/crossclock-coherent-20261229.html) · Travel across a moving tidal interface · 2026-12-29 · completed

A continuous, divergence-free local transport update brought the mapped point and opening reversal together.

## Question

Can we correct the remaining local timing error without breaking continuity or adding an artificial source?

## Method

Freeze the previous joint spatial profiles. At each moving opening set the desired normal speed to the interpolation of endpoint mean transport divided by the moving mean depth. Pointwise transport interpolation conserves the section but allows different local reversal times. Its normal transport error is linear along the opening and has zero integral. Correct the difference by a polynomial lift over the incident triangles, keeping both endpoint velocity fields intact.

Test a divergence-free cubic streamfunction on a triangle split into three parts at the centroid. Set each vertex streamfunction to zero. Solve for endpoint gradient vectors supplying the prescribed normal transport, with no additional normal transport at shore edges where conditions permit. Use zero endpoint gradients away from openings. Match value and gradient traces along each shared edge. Specify a unique physical normal derivative at the midpoint from the endpoint gradients. The rotated gradient supplies a continuous correction with vanishing total flux on untouched edges.

As alternatives place a quadratic streamfunction in the aperture triangle alone, allowing tangential jumps, and place a continuous linear correction in the incident patch with a quadratic shared-edge bubble for each unintended integrated flow. Compare exact correction slopes, shared-face jumps, divergence and tangential effects, including the physical openings. Record geometry conditioning. Check independent interior points and edge samples. Reuse no field measurements.

## Measured

Require the earlier pressure budgets, integrated extra transport below 10⁻⁸ m³/s at every edge, correction jumps below 10⁻⁸ m/s at wet interfaces and divergence below 10⁻⁸ m/s in the supplemental transport. Compare the face reversal at each mapped axis to the interpolated endpoint target and retain every sign disagreement. Separate numerical snapshot error from between-snapshot error.

## Results

Across all 386 sign changes, the worst difference from the linear discharge reversal was below 0.007 s, including the four-hour stress case. No release or strict section budgets failed.

Shared-edge jumps and maximum residual integrated edge changes stayed below 10⁻⁸ in m/s and m³/s respectively. The transport divergence check stayed below 10⁻⁸ m/s. All 12 affected boundary nodes had supported gradient constraints.

A local quadratic had a tangential jump up to 0.009 m/s. The continuous linear alternative with moment correction still introduced divergence up to a computed bound of 0.00356 m/s.

## Physics

Matching one reversal clock was achieved by a piecewise cubic streamfunction whose rotated gradient adds transport without adding sources. This property applies to the supplemental field.

## Prediction

No instrument proves that synchronizing reversal is locally correct. Four-hour markers also hide real movement between frames.

## Decision

Keep the formulation as a passing research control, contingent on checking intermediate forcing and field observations.

## Limitations

Exactly matching simultaneous reversal is a numerical condition chosen for a one-section handoff. It is not an observed law for banks in real channels.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the formulation as a passing research control, contingent on checking intermediate forcing and field observations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/crossclock-coherent-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/crossclock-coherent-20261229.json)
