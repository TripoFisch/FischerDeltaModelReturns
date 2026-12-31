# Do fine faces and vertical structure matter before velocity averaging?

Registered before obtaining or scoring full-resolution currents. This follows the independent water-budget tests on the already archived fields. It is a separately scoped research question. No production access or later verifying observations.

## Inputs

First seek the NOAA SFBOFS forecast cycle of 03:00 UTC on 31 December 2026, starting at f004. This was the documented input to the archived 04:45 issue. The private coarsened archive already covers 45 supported post-publication samples. Obtain 14 consecutive original samples, f004 through f017, if available, to cover 13 complete intervals. Use the provider's public NOAA OFS object store or the equivalent NOAA CO-OPS OPeNDAP endpoint. Use a single bounded worker, no simultaneous requests, a total download ceiling of 320 million bytes and owner-only storage. Capture identity, time, shape, hashes and provider URL. Keep the original archived samples untouched. There is no local matching full hourly source in the inspected study paths. The historical static mesh from a different year is not a substitute for a matching forecast.

Validate the exact issue, forecast hour, static geometry, time units, vector axes, layer widths, element ownership and fine-to-coarse correspondence. Compare the existing remap with the archived input. If unavailable or materially different, withhold the paired claim. A distinct support or historical experiment will require a separate registration. Never treat an analysis, observation or later weather as a forecast input.

## Frozen comparisons

1. The existing adapter averages each fine velocity through the vertical first, then over the area of the fine elements assigned to each coarse node. The archived coarse water level and bed use a separate patch of fine vertices. Evaluate the affine depth times velocity integral on each coarse edge and the triangular interval residual. Test the actual source layer widths against equal weighting.
2. Project the element's resolved depth times velocity before averaging. Use the original element ownership and area weights, with the documented nearest-element rule only where the old patch has no owner. Integrate the resulting continuous coarse transport on the identical faces.
3. A higher-risk direct face operator. Intersect each native coarse edge with the actual fine triangles and integrate the fine affine depth and the fine element's normal current only along the wet, geometrically supported pieces. On an exactly coincident interior fine edge share the mean of its two traces. Never extend a water segment through an unsupported or dry gap. Compute one signed transfer for adjoining cells. Compare to the two methods above. A separate fine-node transport reconstruction may be used as a continuity alternative if this fails.
4. Intersect the two meshes for the volume check. Require a complete supported footprint. Use integrated fine surface storage on that common footprint, report any material effect of substituting the original coarse water storage, and give the exact number withheld. Compare the Gate-cut cells from the previous study, the exterior, the interior and the one earlier selected cell individually. It is exploratory, and not a separate holdout. Include all common fully wet hours and report local RMS depth residual and signed volume rates. Do not average a reversal away in reporting a net result.

## Deep channels

Compare direct vertical summation of signed water transport to the single depth-mean transport. Report loss of gross counterflow and opposing upper and lower flow. Treat the deeper half of wet Gate interfaces by length-weighted mean depth as deep and the remainder as shallow. Examine salinity and temperature transport from the source layers at f004, f008, f012 and f016 when the data budget permits. Compare the integral of velocity times each property to using its depth mean times the mean current at the same sections. Report physical units and avoid relative ratios when the denominator is effectively zero. Check the weighted-mean identity and same-time coverage independently.

## Decision

Require verified time and common geometry, positive wet support, a consistent orientation of all paired faces, and signed depth-summation agreement to double-precision tolerance. An approach can be recommended for further work only if it reduces the Gate depth-equivalent RMS water residual without worsening either the interior or exterior overall. Retain all negative results and report residual magnitudes, reversals and coverage. A spatial water improvement alone cannot establish accuracy of the original forecast or the real current. Preserve the issued product.
