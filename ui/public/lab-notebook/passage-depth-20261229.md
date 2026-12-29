# Can a correction confined to the mouth respect the original sloping bed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-depth-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A local cubic correction recovered every development launch and profile direction on the three layouts while retaining the prescribed discharge.

## Question

Can we repair the point current and the discrepancy between section-mean flux and integrated depth transport without touching any interior interface?

## Method

Tests on the first 25 hourly samples found that the velocity correction alters the exact integral of depth times velocity by up to 25 m³/s. The affine transport reconstruction fixes the discretized budget when used everywhere but cannot be dropped into one triangle in isolation. Keep the same samples for development and reserve all subsequent hours for frozen transfer.

Start with the original bilinear product of linear depth and linear velocity inside each touched triangle. Along the target edge let s run from zero to one. For the main candidate require a constant normal transport per unit width equal to the signed discharge divided by width. Derive the quadratic difference from the original trace. Extend the part with zero mean over the edge by rotating the gradient of a cubic scalar function proportional to the two endpoint barycentric coordinates times a linear factor. On the other two edges that correction has zero normal flux.

Carry only the required mean correction through an affine vector proportional to displacement from the opposite vertex. Its normal component is unity on the selected face and zero on both others. Any integrated mass change must equal the correction of the difference between the original linearly varying depth times velocity and the original product of means. Evaluate in double precision and as coefficients and output rounded to single precision. Repeat on flat, unequal and constant-velocity triangles.

Alternative A uses the same calculation but targets uniform normal velocity rather than uniform transport. These are not equivalent on a sloping bed. Alternative B omits the mean correction, maintaining the original integrated transport instead. It must still pass the original published discharge target. Preserve any incompatibility between these conditions.

## Measured

Require desired direction at launch and everywhere on a forced edge, matched integral within 0.0001 m³/s plus 0.00001 of target, unchanged neighboring normal transport, local volume change attributable entirely to the corrected target, no mid-edge or integrated mismatch at the other edges, and peak speed no more than 10% above the maximum original speed. Compare at least 100 interior samples per triangle and calculate the signed divergence integral separately. If multiple choices pass prefer a velocity target only when its mean speed perturbation is smaller, otherwise choose the transport target. No production changes.

## Results

The transport target with an explicit mean correction passed all 150 opening samples on each grid in double and single precision. The numerical check included 171 points per touched triangle.

At full precision the original-grid maximum neighboring integrated change was below 0.000001 m³/s. At reduced precision the largest residual in local closure was 0.0000963 m³/s, very close to the 0.0001 limit.

The constant-velocity alternative exceeded the single-precision closure limit. Keeping the prior exact volume integral instead missed all 150 targets on the original grid. A constant velocity over a sloping synthetic bed exposed a limitation of forcing uniform transport even when the original profile is simple.

## Physics

The first part redistributes transport with zero net contribution. The second corrects only the difference between the product of mean speed and mean depth and the integral of their varying product. This changes the local divergence by an explicitly measured amount.

## Prediction

These are operator tests on the first 25 hourly records. The solver does not yet use this polynomial for parcel movement.

## Decision

Freeze the uniform transport candidate for the untouched later hours. Keep the local closure residual and alternative results visible.

## Limitations

A constant velocity or transport profile is a stress assumption. A true slough can have competing surface and bottom currents. No measured normal profile or shear supports either simplification.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Freeze the uniform transport candidate for the untouched later hours. Keep the local closure residual and alternative results visible.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-depth-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-depth-20261229.json)
