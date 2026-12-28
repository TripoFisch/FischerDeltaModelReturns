# Gate current operators: spatial averaging helps some errors, full-view validation remains unsupported

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-operator-ladder-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

The frozen 32-transect ladder separates physical-depth sampling, production spatial patches and actual current-view kernels. Spatial averaging modestly lowers cell-weighted error but sigma-first averaging harms equal-profile error. No measured profile fully supports a published mean, surface or bed view. Historical barotropic corrections remain unscored because crossing-hour forcing was not admitted; no Gate production change or forecast-gain claim.

## Question

How much of the Gate vertical-profile error comes from spatial patches and depth-operator ordering, and can these observations honestly validate the published current views?

## Method

Freeze all 32 February transects, native/uniform controls, physical-first and sigma-first patches, exact view kernels, common masks, all harms and manufactured correction invariants before new scores.

Preserve the original historical x/y-coordinate failure. A pre-score amendment borrows only metric coordinates after exact lon/lat/connectivity/bathymetry identity, retaining original 2017 areas and fields.

Use actual time brackets, original east/north components and positive-down physical depth below the instantaneous surface. Physical-first cells require every positive-weight donor to cover the complete observed interval.

Require complete kernel coverage at both brackets for a published full-view score. Separately normalize measured-part kernels at each bracket and interpolate those normalized vectors; retain both coverage masses.

Audit retained forcing and make bounded official archive requests. Leave the historical barotropic correction unscored when crossing-hour forcing is unavailable. Test common-increment invariants with manufactured inputs only.

## Measured

All 9,843 original ensembles and 683,208 finite vectors; strict donor support, actual time/depth/component lineage, every quality/depth/transect/third panel and alternate weighting.

Full and partial view coverage, same-kernel native comparisons, profile bulk/residual-shape decomposition and deep-minus-shallow contrast.

## Results

Prior native/uniform controls reproduce: 670,138 cells, RMSE 0.573130 / 0.530664 m/s versus zero 0.920039. Native extraction differs by at most 8.65e-15 m/s. Nineteen nominal bracket fields link by full SHA to the prior 20-hour geometry audit.

On 660,682 native/sigma common cells, native / sigma / uniform RMSE is 0.573089 / 0.555552 / 0.530982 m/s. Equal-profile native-to-sigma error instead worsens 0.600343 to 0.607387. Percent-good 100 retains 621,939 cells and gives 0.568126 / 0.549927 / 0.525563.

Physical-first support rejects 385,453 finite cells and admits 297,755 in 9,824 profiles and all 32 transects. On that shared mask native / physical / sigma / uniform RMSE is 0.629919 / 0.613550 / 0.617263 / 0.565289; equal-profile values are 0.688768 / 0.687600 / 0.696213 / 0.611959.

Percent-good 100 on all-four support retains 281,684 cells: 0.624699 / 0.609103 / 0.612751 / 0.558943 m/s. At 30–60 m, 44,207 shared cells give 0.603345 / 0.546328 / 0.560448 / 0.500222 versus zero 0.901316.

Equal-profile bulk/shape MSE is 0.395124/0.079277 native, 0.404592/0.068202 physical-first, 0.414631/0.070082 sigma-first and 0.317386/0.057107 uniform. In 1,349 deep/shallow profiles, contrast RMSE is 0.951050 / 0.829386 / 0.845766 / 0.686210 m/s. Averaging reduces some shape error while increasing bulk error.

Zero profiles support a complete published mean, surface or bed kernel. Positive partial support is 9,826 / 9,824 / 9,161 profiles; median minimum coverage is 0.807919 / 0.440532 / 0.458391. Two profiles have no surface overlap and 665 have no bed overlap; 17 original profiles have no finite observed cells.

On native-common measured kernels, coarse/native RMSE is 0.482007/0.485547 for mean (8,433 profiles), 0.817959/0.822408 for surface (9,824), and 0.512224/0.521410 for bed (7,828). These partial diagnostics do not validate full views.

Sigma-common native-reference harms affect 9 transects by cell weighting and 14 by equal-profile weighting. All-four physical-first harms affect 7 and 14; sigma-first harms affect 7 and 18. Every named transect, deep harm, alternate control and prior native/uniform result is retained in RESULTS and the full panel/harm files.

Both official historical output archive probes returned 403; actual historical corrected scores remain absent. Four manufactured signed-target cases preserve view contrasts within 5.97e-8 m/s and close flow targets within 1.20e-7 m³/s.

Ten focused tests pass. Independent donor/kernel reconstruction passes 364,111 checks over 79 profiles/158 brackets. Independent scoring passes 68,801 checks over all 3,240 cell/view panels, masks and decompositions. A separate CSV-summary audit passes 39,324 checks over 9,824 profiles and 1,349 contrasts.

## Physics

Support mixing and depth-operator order explain part of the measured discrepancy, but do not uniquely establish its upstream physical cause. A depth-uniform barotropic increment changes bulk and cannot remove a vertical contrast error. The uniform control changes the observed-subset mean as well as residual shape.

## Prediction

Physical-first and sigma-first spatial averaging lower some shared-cell errors while harming individual transects and, for sigma-first, equal-profile error. Full published views and historical corrected currents remain unsupported by this evidence; no forecast improvement is established.

## Decision

Keep Gate production unchanged. Next obtain independent full-view observations with known acquisition support and geographic reference; separately test the metric-versus-EN flux/correction contract. If actual historical crossing-hour forcing becomes available, score the common increment on these frozen masks without fitting gains.

## Limitations

One already exposed historical survey campaign; correlated profiles/cells and unresolved five-acquisition endpoints/geographic realization.

Strict physical-first support removes many deep cells; comparisons across masks are not gains.

Zero full-view observations; partial-view normalization is bracket-wise and cannot be interpreted as full product accuracy.

Historical x/y compatibility bridge is explicit; no claim of unchanged historical-binary ingestion. Historical correction is unscored because actual crossing-hour forcing was not admitted.

Full-column uniform control changes observed-subset bulk and is not proposed for deployment.

## Reproduction

Run python tools/validation/gate_operator_ladder/reproduce.py for offline manifest checks, all paired blocks, three independent checkers, full metric regeneration and baseline production invariants.

Run python -m pytest --import-mode=importlib tools/validation/gate_operator_ladder -q. Standalone download requires the support bundle, witness gzip and all eight paired archives; each file is below 8 MB.

## Record history

- 2026-12-06 · Completed the predeclared operator ladder on all 32 historical transects. Retained the coordinate failure/bridge, unavailable historical forcing, every support/weighting harm and independent checks. No Gate production parameter or vector-convention change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-operator-ladder-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-operator-ladder-20261206.json)
