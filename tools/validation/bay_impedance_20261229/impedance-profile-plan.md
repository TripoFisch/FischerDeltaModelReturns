# Does the local inlet profile survive a moving tide and ambient current?

Can the existing depth-aware launch prescription preserve local sign and water budget when a current already passes along a bank?

## Design

Use the six openings and the original full-precision geometry with no new case selection. Pair the earlier cubic local transport prescription with the actual variable depth and the native moving-background correction. Compare the original fixed launch, the earlier 7.5-second adaptive travel distance at mean depth, and that same rule evaluated using each time’s actual mean opening depth. Use the same offset floor and cap. For a second alternative center the entry halfway along the edge before applying the same distance rule. Keep a moved location only when it still occupies the same triangle and returns to the same named crossing.

Apply the full-depth trace and integrate volume with Simpson’s rule along the three triangle edges. Test interior normal continuity, the difference between face mean and depth-weighted velocity, peak speed and local velocity gradients. In addition to the earlier 171 interior samples per changed triangle, check the analytical velocity gradient at each vertex against a finite difference. Keep the full-field reference peak, both mean and maximum within-cell gradient and magnitude of the typical tangential jump before and after the change. Require all three nodes to have at least the tracer’s 0.1 m depth. Track every unavailable opening.

Use the development tide first. Freeze the main candidate, its fixed alternatives, and all tests now. Then assess the mixed tide and pressure on the same later rows already reserved for pressure-space comparison. Retain all three resolutions. Neither the development nor the extended model fields are gauge measurements.

## Evidence and decision

Require every eligible opening to pass the same signed discharge, zero wrong-way launch and no new lateral flux tests as before. Fail peak increases over 10%. Report separately a gradient screen of twice the original largest velocity-gradient magnitude within the touched triangles at each time. Reject a change that increases total squared tangential discontinuities across the adjacent interior edges. Retain phase, rounding and geometry failures in full. No numerical pass suffices for promotion.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

Sign reversal may be a true countercurrent in a bend. A uniform normal profile tests the model’s internal assumptions, and does not establish the natural velocity across a wide section. The proposed formulas do not change the production interpolator.
