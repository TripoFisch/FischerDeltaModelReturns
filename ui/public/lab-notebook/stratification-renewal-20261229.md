# Does a finite salt supply stop the deep layer from accumulating too much salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-renewal-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Replacing the old water keeps Van Sickle from accumulating salt but also washes out too much at Bay Point.

## Question

A weak scalar diffusivity allows a large contrast to build at Van Sickle. Does replacement of the original two layers by through-flow avoid this drift?

## Method

Use an adjacent-reach box centered at the station. In each layer start at the same imposed midpoint concentration plus or minus half the previous vertical jump. Each inflowing end member has the observed lower concentration at that end. Compare full replacement over a full chord with a half-chord distance to either boundary. With lower and upper speeds U ± δ, compute the residence loss using their average absolute speed, allowing two ends to feed during opposition.

Compare an exact constant-source differential equation dJ/dt = 2 δ G − (K + (|U+δ|+|U−δ|)/L) J with the corresponding explicit two-box inflow calculation using exponential replacement by west or east end members over half a chord. Include the finite bound |J| ≤ |Cwest−Ceast| alone and an open-memory control. Use the 1981 scalar, 300-second primary and 60-second sensitivity updates, actual pressure, sampled thickness and the 7.92 m gauge separation at CM24. Test an additional scalar limit with mean throughflow only. No fitted residence time.

Track the imported and exported salt explicitly during exponential replacement. Preserve the incoming column mean for the signed anomaly step. Check that reversing both station order and velocity leaves the vertical prediction unchanged. Preserve equal end members, nonnegative concentrations and a declining or constant scalar spread under neutral renewal.

## Measured

Require consistent velocity and concentration gains against both the split and open-memory controls, acceptable comparable timing and no evidence of the accumulating layer at CM31. Report all gauge support and pressure sensitivities.

## Results

In August at Van Sickle the unrestricted calculation had a 21,677 µS/cm difference. A finite range reduced it to 1,583. Half-reach renewal and explicit replacement gave 130 and 124 respectively.

Bay Point salt error rose from 2,556 to 2,743 µS/cm with half-reach renewal and to 2,751 with explicit replacement. A range bound alone gave 2,562. End swapping and mass accounting checks passed.

## Physics

Wholesale replacement assumes the entering water has no layering. Restricting the available range is less aggressive.

## Prediction

No two-layer renewal method met the common transfer standard.

## Decision

Carry the finite-supply alternatives into the resolved column without adopting them.

## Limitations

A local renewal model discards actual incoming vertical structure and the diagnosed midpoint concentration is reimposed. Vertical conservation alone does not validate a network salt budget.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry the finite-supply alternatives into the resolved column without adopting them.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-renewal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-renewal-20261229.json)
