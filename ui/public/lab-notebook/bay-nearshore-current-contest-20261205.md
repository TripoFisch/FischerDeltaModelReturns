# Bay-owned nearshore: closing the radar comparison gap

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-nearshore-current-contest-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

All 17,755 near-Gate radar pairs belong to the Bay mesh, so the earlier offshore contest omitted this water despite available observations. The new frozen comparison exposes weak near-Gate surface-current accuracy, particularly inside the Gate, while Bay-owned Pacifica/Half Moon performs better than zero and prior-day repeat. Exact source sampling and all common masks pass independent review. No carrier is changed or promoted.

## Question

How do raw and corrected Bay currents compare with radar in Bay-owned nearshore water carrying the retained dye, and was the previous near-Gate absence caused by ownership masking or missing observations?

## Method

Freeze the comparison before new scores. Reuse the same immutable fresh NCSS radar archive, 336-hour model window, five regions and five exposed blocks as the coastal contest. Acquire no additional observations and fit no lag, coefficient or geometry.

Map original radar longitude/latitude through the frozen source-plane cubic transform, then locate actual serialized owned Bay triangles and barycentric weights. Preserve the original bay_used mapping for both raw and corrected SFBOFS fields. Count raw radar support before Bay/coast masks, then containment, wet/finite support and repeat-common support separately.

Use the retained surface-2m view as primary, with depth-mean carrier scores explicitly marked as a radar-depth mismatch. Bay top-level velocities are absent from the frozen archive, so no top-level result is fabricated. Do not extrapolate coastal WCOFS into near-Gate cells outside its mesh.

Compare raw Bay, corrected Bay and zero current on identical masks, and observed 24-hour repeat on a separate all-model common mask. Compute repeat on the full observation clock before cropping. Keep instantaneous primary and fixed centered-hour/preceding-hour sensitivity on the same stricter adjacent-hour mask.

Retain all Bay-owned water and separate physical-Gate-inside/outside panels, every region/block and insufficient-support result. Independently reconstruct every model pair from frozen fields and verify direct score arithmetic without importing producer metrics. Reproduce the public paired-array and geometry calculations offline.

Supplement: inspect the retained original SFBOFS template and matching cache at 2026-11-25 15:00 UTC without modifying either. Then freeze a one-hour operator-only protocol over all 420 existing Bay-owned radar grid locations before comparing native containing-face top/2m velocities with existing coarsened/barycentric 2m velocities. Retain native-face absences, wet support and original finite-radar flags; use no observed velocity values or fitted lag, rotation or gain.

## Measured

Radar pairs, observed cells and hours before and after actual ownership, wet/finite and prior-day-repeat masks, with exact coordinates and source mapping identities.

Vector RMSE, east/north component bias, speed bias/MAE, complex correlation magnitude and angle, directional error and per-cell temporal-anomaly correlation on fixed support.

All three physical-Gate partitions, unchanged regional/time blocks, raw/control/zero/repeat comparisons and fixed time-operator sensitivities; geometry/field reconstruction and independent arithmetic residuals.

Supplement only: original-source metadata, exact extraction/cache parity, independent physical-metre layer-overlap arithmetic and one-hour native-face versus coarse-vector differences, separate from observation error.

## Results

The near-Gate box has 17,755 finite radar pairs over 59 observed cells and all 336 hours. Every pair belongs to the Bay mesh; the coastal mesh contains no grid cell in the box. The previous offshore absence was a geographic mask omission, not absent radar. No near-Gate pair is lost to the declared wet or finite-field mask.

All sampled Bay-owned water supplies 66,760 common pairs over 227 observed cells. The original bay_used map has 8,170 unique source nodes; source-to-serialized XY error is at most 0.07071 m and bed rounding at most 0.005 m. The Bay cubic coordinate fit has maximum source-node residual 0.07058 m.

Near-Gate primary surface-2m vector RMSE is 0.40099 m/s for raw SFBOFS, 0.40257 for corrected Bay and 0.38584 for zero current on the same 17,755 pairs. On 16,746 repeat-common pairs, corrected Bay is 0.38836 versus zero at 0.37878 and observed 24-hour repeat at 0.26743 m/s.

The strongest weakness is inside the physical Gate: corrected surface-2m RMSE is 0.49513 versus zero at 0.32900 m/s on 4,366 primary pairs, and the corrected field loses to zero in every declared block there. Outside the Gate but still Bay-owned, corrected RMSE is 0.36738 versus zero at 0.40265. The physical Gate and the mesh ownership boundary must not be conflated.

The Bay-owned Pacifica/Half Moon panel performs better: on 11,382 repeat-common pairs, corrected surface-2m RMSE is 0.18669 versus raw 0.18714, zero 0.21103 and repeat 0.20181 m/s. The Bay-owned north-coast panel is poor but spatially sparse, with 13 observed cells and nine on repeat-common support. The outer shelf has no Bay-owned support.

On the same stricter 16,340-pair near-Gate time mask, corrected surface-2m RMSE is 0.38730 instantaneous, 0.37734 centered-hour and 0.38949 preceding-hour, versus zero at 0.37571. All fixed interpretations are reported; none is selected after outcomes. Lower depth-mean error does not validate a depth-mean carrier against surface radar.

Four analytical contracts pass. Independent review reproduces 18,792 direct scalar checks with maximum difference 1.23e-15, every raw/control paired vector with zero difference, and exact observations, prior-day repeat, wet masks and Gate flags. Public-only reproduction checks 48 payload files and 32,405 reported scalars, with maximum difference 4.98e-14, plus all ownership and coverage stages.

The supplemental retained-template audit confirms east/north m/s components, the UTC epoch and uniform sigma layers. Byte-range reads equal HDF5 reads exactly, and re-extraction reproduces frozen cached u/v/level and both views bit for bit. Independent physical-metre surface overlaps agree within 2.96e-8 m/s. No extraction, component-swap, unit or clock defect is demonstrated for this hour.

The one-hour operator comparison retains all 420 Bay-owned grid locations; four lack native containing faces, all without radar at that hour. All 209 radar-finite Bay points and all 52 near-Gate points remain supported. Near-Gate coarse2m-minus-native-face2m vector RMS is 0.021882 m/s, with 0.028784 inside Gate on 13 points and 0.019033 outside on 39. Native-face 2m-minus-top-layer RMS is 0.005727 m/s. These are operator differences, not observed errors or an attribution of the 14-day radar RMSE.

The supplemental public arithmetic reproducer checks all 420 point records/support flags and 144 summary scalars, with maximum discrepancy 3.47e-18. It is not a second independent original-NetCDF decode. The original contest archive, manifest and score arrays remain unchanged.

## Physics

The actual ownership and source-sampling contract is verified. Weak observed surface-current agreement remains in Bay-owned near-Gate water; this diagnosis does not identify a unique dynamical cause, validate depth-mean transport or repair absolute water-volume continuity.

## Prediction

Current agreement is geographically mixed: poor near the Gate, especially inside, but useful relative to simple controls in Bay-owned Pacifica/Half Moon. These reused retrospective fields establish no new forecast improvement or independently validated dye plume. The raw-to-corrected difference is small compared with the main near-Gate error.

## Decision

Add the Bay-owned panels to the permanent matched contest. Prioritize near-Gate source/operator/phase and geometry diagnosis alongside offshore conservation, while preserving the stronger regional results. Do not tune faster flushing or assume an offshore correction repairs Bay-owned currents. No production carrier or default changes; the separately rejected coastal candidate remains unscored and unpromoted.

## Limitations

Radar samples approximately the upper metre, while the model primary view averages the upper 2 m. Depth-mean is a separate mismatched diagnostic. Bay top-level fields were not retained.

Finite radar support and retained quality metadata do not imply full QARTOD validation. Spatial footprint, unresolved shear, time averaging and source-model assimilation dependence remain material. Every geographic region has different support; errors cannot be compared across masks as if the observations were identical.

All dates and source fields are already exposed development evidence, not an independent holdout or as-issued forecast contest. The shared radar request box does not cover the entire Bay/Delta.

Independent arithmetic checks cover counts, RMSE and direct biases/speed errors; correlation and direction calculations are reproduced by the public fixed methods but were not separately recomputed by that independent reviewer.

Figure outlines use original source-node longitude/latitude and approximate the rounded serialized boundary at sub-metre scale. Actual point ownership and scores use the serialized XY triangles. Colored figure dots represent radar locations, not dye or concentration.

Raw SFBOFS includes our area-patch coarsening and barycentric interpolation, not an unprocessed native-grid validation. The nominal 2m view uses the whole top source layer where thicker. The supplement adds only one retained hour of native-face operator diagnosis; no top-layer observational score, new validation event or contribution to the 14-day RMSE is inferred.

Native transport uses true-east/north source components as projected x/y displacement, with an approximately 0.279-degree basis difference near the Gate. This small coordinate inconsistency merits a consistent future vector/flux contract but does not explain the raw radar discrepancy, which already compares true-east/north components. No coordinate repair or predictive improvement is claimed.

## Reproduction

Download the three Bay-control archives and manifest, verify each SHA-256/byte size, and extract all into one empty directory. Python and NumPy reproduce all score panels and geometry/coverage stages offline; the README gives complete commands.

Run the extracted reproduce.py with payload directory, manifest and output receipt. Original environmental and NCSS archives remain hash-bound to their retained studies and are not needed for public paired-array arithmetic.

Use plot_ownership.py with the extracted geometry.npz, ownership.npz and coverage.json to regenerate the figure. NumPy and Matplotlib are required; no map tiles or external network are used. The delivered image was visually inspected.

A fresh source-sampling run requires the original frozen series, geometry and restored normalized radar paths listed in the plan. Use the retained methods tree and run the four analytical contracts before evaluate.py under the declared compute limits. Do not substitute new provider data for this frozen cohort.

For the separate source/operator supplement, verify source-operator-supplement.tar.gz SHA-256 03740491ad20c445e569e375a5993efd1ab152c93ab192c4694609a495d7fe19, extract it, verify its internal manifest, then run python reproduce_remap.py EXTRACTED_DIRECTORY. README supplies complete commands. Original-NetCDF re-extraction requires the retained 56.6MB template and matching cache/mesh by the plan hashes; these are not duplicated in the compact public package.

## Record history

- 2026-12-05 · Completed the frozen Bay-owned comparison, independent full source/mask arithmetic review and public-only reproduction. Shared radar acquisition and original studies remain immutable. No production code, carrier, default, commit or deployment changed in this study.
- 2026-12-05 · Added a read-only retained-template extraction audit and separately frozen one-hour operator comparison over all 420 existing Bay-owned radar grid locations. Kept all native-unsupported points and reported zero loss of radar-finite support. Published compact metadata, exact cache parity, point vectors, source and offline arithmetic reproduction as a supplement; no observed-value fitting, 14-day error attribution, original-package mutation or production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-nearshore-current-contest-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-nearshore-current-contest-20261205.json)
