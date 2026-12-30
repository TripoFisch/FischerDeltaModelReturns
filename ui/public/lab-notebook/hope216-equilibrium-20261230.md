# Can a pool that nearly matches river level still reverse flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-equilibrium-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The numerical solver stalled while dividing a tiny reversing flow between parallel openings. An independent calculation using the difference in level solved all six interrupted steps and all six shorter retries. The original time integration still predicted a slight reversal, which needs a separate physical check.

## Question

Why does the isolated gate solver stall at tight tolerances near equal heads? Can the same physical equations be satisfied without changing operating tolerances or abandoning small reversing flows?

## Method

Use only the six all-gates stops previously reported in pool-precision-transition, backed by the same prescribed BEN stages and operating geometry from the local archive. Do not read new field or image outcomes, closed-gate results for selection or any protected period. This is a numerical replay, with no forecast issue or withheld score. Reproduce the pre-stop state and native failure before interpreting it. Keep the same time step, theta, gravity, storage curve, geometry and original diagnostic tolerances. Do not change operational settings.

At a common prescribed boundary, reduce the opening equations to one scalar volume balance after exactly evaluating the device laws. Compare ordinary bisection in absolute stage, an independent signed square-root head coordinate with a safeguarded root or bracket and a high-precision reference where geometry permits. Check head quantization with adjacent representable stages and conservation with a local integral of storage. Check exact balance, positive and negative ordinary heads, reversals and small differences. Compare laws directly against native flows and include at least one case away from equal heads.

Independently eliminate linearized device increments at an imposed common stage to inspect the role of the flow derivative floor and stage or volume cancellation. Compare the original slope, a local unfloored derivative diagnostic where nonsingular and a separate remedy based on a common head. Check whether the coupled error saturates or decays, retaining inconclusive cases. Attribute an adaptive failure specifically to a reproduced path only. A full-step calculation alone cannot prove the cause of a subdivided retry.

Keep exact-rest and regular flow controls. Prefer a proposed scalar reference only if it preserves the constitutive law in both directions, a unique bracket for admissible inputs and storage closure. Require flow agreement within 1e-8 cubic metres per second and absolute one-step closure within 1e-6 cubic metres in the reduced comparison, report any failure, and report the separate error when converting back to absolute stage. No general solver, tolerance or scientific model change here.

## Measured

First native failure, stage and flow state, adjacent level spacing, signed exchange by opening, device consistency, remaining flow update after 40 iterations, stepwise water error and differences among candidate roots. Report both the numerical and physical scale of the differences.

## Results

Reproduced the six previously reported stops at the same time, with the same state and error message. The stage supplied to the three outside nodes was constant during each step. One weir at node 258 and three at 260 were already submerged. The other four were dry.

A reduction of the original equations reproduced every failed step and its four successive shorter attempts. The last failed head matched exactly. Correcting the subtraction of nearby levels and large volumes alone did not resolve the stalls. The minimum slope used to keep the resting system solvable delayed redistribution between parallel devices.

Removing the minimum slope at nonzero flow passed the solver update test in two or three iterations, yet only three of six full steps met the separate flow target. The unguarded system was singular at exact rest. Bisection on the absolute water level also missed the flow target in all six interrupted steps.

Two alternatives met the flow and storage targets in all six full steps, six shortened retries and eleven manufactured controls. Bisection on the difference in levels took 88 to 92 iterations on the full steps. The signed square-root calculation took three. Its largest discrepancy in flow through one opening was below 7 × 10⁻¹⁵ m³/s on the full steps.

Recomputing the flow from the rounded absolute level can reintroduce a discrepancy of 1.75 × 10⁻⁷ m³/s. The two ordinary controls started two centimetres above and below the boundary and agreed with the native solver. Both manufactured cases at about one picometre of head also reproduced a tight-tolerance stop.

## Physics

A small total water imbalance can hide opposite errors at different openings. At iteration 40 the worst opening error was about 0.000021 m³/s while the largest error in the sum was only 0.0000000022 m³/s. These are numerical differences in a model that prescribes one outside level for all gates.

## Prediction

No forecast score or comparison to another model.

## Decision

Retain the local-head reference and signed square-root calculation as diagnostic controls. Keep the resting-flow safeguard and all operating tolerances unchanged. Check whether the discrete reversals persist in the continuous equation before assigning physical meaning.

## Limitations

This is the prescribed single-pool problem with fixed settings and no intervening channels. It has no independent observation of local head or flow. Numerical precision alone cannot establish field accuracy or a benefit for connected networks.

The signed square-root diagnostic checks that the bracket keeps the same active submerged devices. A network with dry transitions, different node levels or unknown exterior stages has additional equations. This result is specific to the isolated balance.

## Reproduction

From the project root use the project environment and run python -B tools/validation/hope216_equilibrium_20261230/verify216.py with TMPDIR set to a private scratch folder. The first replay verifies the input identities and matched native build. The remaining calculations need no new observations.

## Record history

- 2026-12-30 · Registered 2026-12-30T19:14:29.199221+00:00 before evaluating new results.
- 2026-12-30 · Completed 2026-12-30T19:20:14.876508+00:00 after reproducing the source cases and verifying the registered comparisons. No adjustment to the model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-equilibrium-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-equilibrium-20261230.json)
