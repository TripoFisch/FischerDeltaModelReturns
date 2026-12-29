# Can a correction confined to the mouth respect the original sloping bed?

Can we repair the point current and the discrepancy between section-mean flux and integrated depth transport without touching any interior interface?

## Design

Tests on the first 25 hourly samples found that the velocity correction alters the exact integral of depth times velocity by up to 25 m³/s. The affine transport reconstruction fixes the discretized budget when used everywhere but cannot be dropped into one triangle in isolation. Keep the same samples for development and reserve all subsequent hours for frozen transfer.

Start with the original bilinear product of linear depth and linear velocity inside each touched triangle. Along the target edge let s run from zero to one. For the main candidate require a constant normal transport per unit width equal to the signed discharge divided by width. Derive the quadratic difference from the original trace. Extend the part with zero mean over the edge by rotating the gradient of a cubic scalar function proportional to the two endpoint barycentric coordinates times a linear factor. On the other two edges that correction has zero normal flux.

Carry only the required mean correction through an affine vector proportional to displacement from the opposite vertex. Its normal component is unity on the selected face and zero on both others. Any integrated mass change must equal the correction of the difference between the original linearly varying depth times velocity and the original product of means. Evaluate in double precision and as coefficients and output rounded to single precision. Repeat on flat, unequal and constant-velocity triangles.

Alternative A uses the same calculation but targets uniform normal velocity rather than uniform transport. These are not equivalent on a sloping bed. Alternative B omits the mean correction, maintaining the original integrated transport instead. It must still pass the original published discharge target. Preserve any incompatibility between these conditions.

## Evidence and decision

Require desired direction at launch and everywhere on a forced edge, matched integral within 0.0001 m³/s plus 0.00001 of target, unchanged neighboring normal transport, local volume change attributable entirely to the corrected target, no mid-edge or integrated mismatch at the other edges, and peak speed no more than 10% above the maximum original speed. Compare at least 100 interior samples per triangle and calculate the signed divergence integral separately. If multiple choices pass prefer a velocity target only when its mean speed perturbation is smaller, otherwise choose the transport target. No production changes.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

A constant velocity or transport profile is a stress assumption. A true slough can have competing surface and bottom currents. No measured normal profile or shear supports either simplification.
