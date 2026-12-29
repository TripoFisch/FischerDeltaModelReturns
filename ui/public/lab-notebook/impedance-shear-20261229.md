# Can a higher-order edge shape keep both flow accounting rules without the steep velocity gradients?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-shear-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Two higher-order edge shapes reduced the worst gradients, but neither met the limit.

## Question

Can we use the free shape along an edge to reduce artificial shear while preserving the opening and neighboring flows?

## Method

The continuous quartic candidate passed discharge and jump checks, yet its largest gradient ratio was 3.57 against a limit of two. Leave all nodal changes and target edges fixed. On each neighboring edge use a sixth-degree basis that vanishes at its endpoints and midpoint and integrates to zero even when multiplied by linear depth. For edge coordinate s, the basis is s(1−s) times the difference between (2s−1)⁴ and three sevenths of (2s−1)². Extend using the same two barycentric coordinates on both sides.

Consider two separate choices for the free coefficient. First set the added bubble derivative to zero at both endpoints, so the change there is only the ordinary nodal linear interpolation. Second minimize the integrated squared along-edge derivative using six-point Gauss quadrature, independently on each edge. These formulas depend on local geometry and imposed currents alone. Keep a zero-change control to reproduce the original quartic result.

Repeat the first 97 time steps on the original grid. Check all previous endpoint, moment, trace, gradient and volume criteria and record failures. The four-point Gauss rule integrates the seventh-degree velocity times depth exactly. Extend any passing candidate to the two other layouts and the later original-grid subset without tuning.

## Measured

Keep the original ratio of two, all speed, normal and tangential continuity, direction and budget tests. No selection on a failed gate. Retain both comparisons even when neither passes.

## Results

With quartic edges the peak ratio reached 3.57. Removing the added term's endpoint slope reduced it to 2.29. Minimizing edge derivative energy gave 2.35.

Both alternatives met the other registered checks. The failed mild scenario prevented promotion to the stronger scenario.

## Physics

The edge adjustment can have zero depth-weighted mean and midpoint yet change local velocity gradients.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Reject both shapes on their own. Evaluate freedom inside the cells.

## Limitations

The original forcing is already known. A derivative at a vertex is not a direct measure of turbulence. The screen is intended to prevent an artificial steepening from entering a particle calculation.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject both shapes on their own. Evaluate freedom inside the cells.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-shear-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-shear-20261229.json)
