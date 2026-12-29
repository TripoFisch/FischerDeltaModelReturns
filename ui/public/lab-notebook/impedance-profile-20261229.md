# Does the local inlet profile survive a moving tide and ambient current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-profile-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Keeping the correction in one triangle nearly eliminated reversed launches but created abrupt changes parallel to the bank.

## Question

Can the existing depth-aware launch prescription preserve local sign and water budget when a current already passes along a bank?

## Method

Use the six openings and the original full-precision geometry with no new case selection. Pair the earlier cubic local transport prescription with the actual variable depth and the native moving-background correction. Compare the original fixed launch, the earlier 7.5-second adaptive travel distance at mean depth, and that same rule evaluated using each time’s actual mean opening depth. Use the same offset floor and cap. For a second alternative center the entry halfway along the edge before applying the same distance rule. Keep a moved location only when it still occupies the same triangle and returns to the same named crossing.

Apply the full-depth trace and integrate volume with Simpson’s rule along the three triangle edges. Test interior normal continuity, the difference between face mean and depth-weighted velocity, peak speed and local velocity gradients. In addition to the earlier 171 interior samples per changed triangle, check the analytical velocity gradient at each vertex against a finite difference. Keep the full-field reference peak, both mean and maximum within-cell gradient and magnitude of the typical tangential jump before and after the change. Require all three nodes to have at least the tracer’s 0.1 m depth. Track every unavailable opening.

Use the development tide first. Freeze the main candidate, its fixed alternatives, and all tests now. Then assess the mixed tide and pressure on the same later rows already reserved for pressure-space comparison. Retain all three resolutions. Neither the development nor the extended model fields are gauge measurements.

## Measured

Require every eligible opening to pass the same signed discharge, zero wrong-way launch and no new lateral flux tests as before. Fail peak increases over 10%. Report separately a gradient screen of twice the original largest velocity-gradient magnitude within the touched triangles at each time. Reject a change that increases total squared tangential discontinuities across the adjacent interior edges. Retain phase, rounding and geometry failures in full. No numerical pass suffices for promotion.

## Results

The mild scenario had 56 opposing velocities at the original release points. The local profile removed all 56 with the depth-aware offset. Its tangential jump reached 0.257 m/s, speed ratio 1.121 and gradient ratio 2.94.

The stronger original mesh had 390 opposing point velocities. One remained with the dynamic offset. Tangential jump reached 0.434, 0.501 and 0.471 m/s across the three meshes.

The midpoint alternative passed direction. The edge integrations used four-point Gauss quadrature, exact for these transport polynomials. The registered Simpson rule is exact for the local polynomial as well, but no separate Simpson calculation is reported.

## Physics

Local normal continuity does not guarantee a consistent velocity along the shared edges.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Reject the isolated cell profile. Extend the correction to the triangles around both ends of the opening.

## Limitations

Sign reversal may be a true countercurrent in a bend. A uniform normal profile tests the model’s internal assumptions, and does not establish the natural velocity across a wide section. The proposed formulas do not change the production interpolator.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the isolated cell profile. Extend the correction to the triangles around both ends of the opening.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-profile-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-profile-20261229.json)
