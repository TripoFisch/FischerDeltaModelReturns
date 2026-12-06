# Gate operator ladder results

Production spatial averaging modestly reduces cell-weighted error, but sigma-first averaging worsens equal-profile error. Physical-first averaging reduces residual vertical-shape error on its smaller supported mask. Neither result validates full published current views or identifies a justified Gate production repair. The native vertical-profile mismatch survives this operator separation.

All numbers are retrospective conditional diagnostics from the same exposed February campaign, with unresolved acquisition-averaging endpoints and geographic realization. They are not independent forecast validation.

## Matched cells and weighting

Vector RMSE is in m/s. Every row below uses one shared mask; comparisons across different rows are not operator gains.

| Shared mask | Cells | Native | Physical first | Sigma first | Uniform native | Zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prior native support, unchanged | 670,138 | 0.573130 | — | — | 0.530664 | 0.920039 |
| Native and sigma common | 660,682 | 0.573089 | — | 0.555552 | 0.530982 | 0.922442 |
| All four operators common | 297,755 | 0.629919 | 0.613550 | 0.617263 | 0.565289 | 1.067028 |
| All four, percent-good 100 | 281,684 | 0.624699 | 0.609103 | 0.612751 | 0.558943 | — |
| All four, 30–60 m | 44,207 | 0.603345 | 0.546328 | 0.560448 | 0.500222 | 0.901316 |

The native/sigma percent-good-100 mask contains 621,939 cells: native / sigma / uniform RMSE is 0.568126 / 0.549927 / 0.525563. The finding does not depend on admitting lower-percent-good cells alone.

Equal-profile weighting reverses the native-to-sigma aggregate gain: 0.600343 to 0.607387 on the 660,682-cell mask. On the all-four mask, native / physical / sigma / uniform equal-profile RMSE is 0.688768 / 0.687600 / 0.696213 / 0.611959. Equal-transect values are 0.630764 / 0.614081 / 0.618390 / 0.569508. Dense profiles and deep cells must not be treated as independent replications.

Physical-first support covers 297,755 of the 683,208 finite measured cells and rejects 385,453. Requiring every donor's entire water column to cover the measured cell is intentionally strict; a shallow donor can invalidate a deep cell. Sigma-first has 671,299 supported cells and 11,909 failures; common support with native reduces this to 660,682. All 32 transects remain in both new common masks. The physical all-common mask has 9,824 profiles, compared with 9,826 on the sigma mask; 17 original ensembles had no finite observation cells.

## Vertical structure

On 9,824 common profiles and 297,755 cells, equal-profile bulk / residual-shape MSE in m²/s² is:

| Operator | Bulk | Residual shape | Total |
| --- | ---: | ---: | ---: |
| Native | 0.395124 | 0.079277 | 0.474402 |
| Physical first | 0.404592 | 0.068202 | 0.472794 |
| Sigma first | 0.414631 | 0.070082 | 0.484713 |
| Uniform native | 0.317386 | 0.057107 | 0.374493 |

In the 1,349 common profiles with both 2–10 m and 30–60 m observations, native / physical / sigma / uniform deep-minus-shallow contrast RMSE is 0.951050 / 0.829386 / 0.845766 / 0.686210 m/s. Averaging reduces some shape error but increases profile bulk error. The uniform control still improves aggregate error, yet it changes both the observed-subset mean and the residual shape because it preserves the full modeled-column mean. It remains a diagnostic control, not a proposed production override.

## Every published full view is unsupported

Zero profiles fully cover the mean, surface or bed kernel at both time brackets. No full-view accuracy score is claimed. The separately normalized measured-part diagnostics have the following support and same-kernel comparisons:

| Partial view | Positive-support profiles | Median minimum kernel coverage | Native-common profiles | Coarse / native / zero RMSE, m/s |
| --- | ---: | ---: | ---: | --- |
| Mean | 9,826 | 0.807919 | 8,433 | 0.482007 / 0.485547 / 0.793920 |
| Surface | 9,824 | 0.440532 | 9,824 | 0.817959 / 0.822408 / 1.019577 |
| Bed | 9,161 | 0.458391 | 7,828 | 0.512224 / 0.521410 / 0.670334 |

Surface coverage never exceeds 0.591671 and bed coverage never exceeds 0.901520; full-column coverage never exceeds 0.969547. Two profiles have zero surface overlap and 665 have zero bed overlap. These are mixtures of donor-specific physical kernels. Both brackets' coverages and every partial-view harm remain in the full results; none is a depth assignment to an unobserved surface or bed.

## Harms remain visible

Indices below are zero-based transect indices mapped to original names in `inventory.json`. On the native/sigma common mask, sigma harms native by cell weighting in 06, 07, 08, 09, 10, 11, 12, 13, 31 (9 transects); equal-profile harms are 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 23, 30, 31 (14).

On the all-four common mask, physical-first cell-weighted harms are 01, 06, 07, 08, 25, 30, 31 (7); equal-profile harms are 00, 01, 05, 06, 07, 08, 09, 10, 23, 24, 25, 27, 30, 31 (14). Sigma-first cell-weighted harms are 00, 01, 06, 07, 08, 10, 31 (7); equal-profile harms are 00, 01, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 23, 24, 25, 27, 30, 31 (18).

The machine-readable harm ledger retains all-depth and deep harms against native, uniform and zero; the complete panel table retains every other depth, quality, third and view comparison. The preceding native/uniform results, their individual harms, and the original one-snapshot deep harm remain unchanged. Larger-cohort native deep currents beat zero in aggregate; that does not erase the earlier local harm.

## Boundary and independent checks

The historical metric-coordinate failure, pre-score amendment, original and borrowed-source hashes, prior all-hour geometry identity and new complete-file SHA linkage are retained. No historical crossing-hour forcing was admitted: bounded official archive requests returned 403, so the published barotropic correction remains unscored against ADCP. Four manufactured production cases close signed ±3 m³/s targets at two water levels with maximum residual 1.20e-7 m³/s. Common current increments preserve view contrasts within 5.97e-8 m/s. A common barotropic increment cannot remove a vertical contrast error.

Ten focused tests pass. Three independent read-only audits have distinct scopes: 364,111 scalar checks reconstruct all 79 donor/kernel witnesses and 158 time brackets (maximum full-view difference 5.23e-8 m/s from float32 rounding); 68,801 checks independently reconstruct all 3,240 cell/view panels, masks, coverage, decomposition and contrasts; 39,324 checks verify every retained profile identity and aggregate summary from the CSVs (maximum difference 5.33e-15). No observation-score claim is inferred from the geometry-only audit.

No Gate parameter or production current implementation change is justified by this round. The next discriminant is an independently specified full-view observation with known acquisition intervals and geographic reference, accompanied by a separate metric-versus-EN flux/correction contract test. If historical crossing-hour forcing becomes available, score the actual common barotropic increment on the existing frozen masks; do not fit it to this campaign. Until then, upstream profile shape, support mixing and unresolved observation conventions remain distinct explanations.
