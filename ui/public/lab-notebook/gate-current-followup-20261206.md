# Gate currents: 32 historical transects separate time, position and vertical-shape errors

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-current-followup-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

Twenty actual hourly SFBOFS fields support all 32 February transects. Native currents beat zero overall and in the aggregate deep panel, but a model-only depth-uniform control improves error further. Fixed phase and position probes do not explain that gain; independent profile reconstruction points to a vertical-shape mismatch. Every transect harm remains published; no production override or forecast-gain claim.

## Question

Does the earlier Gate deep-current error persist over the complete February campaign, and do fixed time, position or vertical-profile controls help explain it?

## Method

Freeze all 32 February transects, 20 historical hourly fields, source selection, common masks, depth bands, chronological thirds and controls before retrieving additional model currents.

Preserve all original clocks, five-acquisition averaging counts, source hashes and missing cells. Use fixed PST and nominal ensemble starts; do not invent averaging bounds or geographic realization.

At each actual time bracket use the containing native face and node-dependent physical sigma interfaces. Integrate each measured 0.5 m cell before temporal interpolation; require wet, finite, full-depth support at both times.

Compare raw native, same-mask zero and a model-only uniform vector preserving the local full modeled-column depth mean. Separately report fixed minus/plus 30 minute timing probes and four 25 m position probes.

Retain all quality, depth, individual-transect and chronological-third panels. Independently reconstruct within-profile bulk/shape error and deep-minus-shallow contrast. No lag, gain, amplitude or bias fitting.

## Measured

1,653,624 original bins, 9,843 ensembles, 683,208 finite measured vectors and all source/depth support failures.

Vector RMSE, component/speed biases, equal-profile and equal-transect errors, all harms, profile bulk/shape error and depth contrast.

## Results

All 20 fields are available. From 2017-02-27 17:53:12.53 to 2017-02-28 10:30:28.52 UTC, 670,138 cells in 9,826 profiles and all 32 transects have primary support. 970,416 exported bins lack finite observed vectors; 13,070 finite cells fail native full-depth coverage.

Campaign native / uniform / zero vector RMSE is 0.573130 / 0.530664 / 0.920039 m/s. Equal-profile RMSE is 0.600580 / 0.561765 / 0.807319; equal-transect is 0.575133 / 0.533809 / 0.915176. All three chronological thirds favor uniform over native and native over zero.

Percent-good 100 retains 627,222 cells: native / uniform / zero RMSE 0.568086 / 0.525223 / 0.906192 m/s. At 30–60 m, 232,263 cells give 0.560505 / 0.499591 / 0.832721; the old single-snapshot deep harm does not generalize to the full-campaign aggregate.

Both fixed phase probes worsen aggregate error: minus/nominal/plus 30 minute RMSE 0.620019 / 0.573226 / 0.597637 m/s on 669,793 common cells. Position probes give 0.574502–0.576385 versus nominal 0.574998 m/s on 663,106 common cells.

Equal-profile native bulk/shape MSE is 0.197241 / 0.163455 m²/s²; uniform is 0.188903 / 0.126677. Uniform preserves the full model column, so observed-subset bulk also changes. Separate shape reconstruction confirms a residual-profile mismatch.

In 5,283 profiles, native deep-minus-shallow contrast RMSE is 0.904292 m/s versus 0.801421 for zero contrast. Observed mean east contrast is −0.191510 m/s; model is +0.330213. Native depth SD is smaller, 0.197950 versus observed 0.310080 m/s, so this is not simply excessive shear amplitude.

All-depth native harms zero at transect 15 by cell-weighted RMSE and 12, 14, 15, 16, 17 by equal-profile RMSE. Deep native harms occur at 4, 14, 29, 30. Uniform harms native overall at 6, 7, 13, 14, 15, 16, 17 by cell weighting and 6, 7, 14 by equal-profile weighting; deep uniform harms at 15, 16 by cell weighting and 10, 13, 15, 16 by equal-profile weighting. All 3,453 method/panel rows are retained.

The exact 9,858-pair old snapshot reproduces. Five cells lack support at a new bracket; on 9,853 common cells old-snapshot / bracketed / uniform RMSE is 0.684360 / 0.684879 / 0.674979 m/s. Temporal brackets alone do not fix the old error.

Fifteen tests pass. Independent scalar/operator checks total 157,634 with maximum difference 3.70e−14; original ASCII/native checks total 3,651,649. A separate reviewer reconstructs all profile terms, contrasts and uniform witnesses in 113,276 checks, including 13,520 uniform components, maximum difference 4.44e−15.

## Physics

The full campaign supports a native vertical-profile mismatch under explicit nominal-time/geographic assumptions. Fixed timing and 25 m position probes do not remove the aggregate error; separate shape and contrast checks identify structure beyond profile bulk. No source-physics cause is uniquely established.

## Prediction

Native source currents improve over zero across the full campaign; the fixed uniform source control improves aggregate error further but harms several transects. These are retrospective conditional diagnostics, not forecast gain, a calibrated correction or validation of the published corrected-layer product.

## Decision

Keep production unchanged. Next freeze a same-data operator ladder separating native physical-depth support, production spatial coarsening/declared current views and the published barotropic increment; test that a common barotropic increment changes bulk but preserves vertical contrasts. Do not promote the uniform control.

## Limitations

One 16.62-hour survey campaign, with the earlier snapshot already exposed; no independent holdout or spring–neap generalization.

Exact five-acquisition averaging endpoints and USGS geographic realization remain unresolved. The modeled derivative times five seconds is only a sensitivity scale.

Uniform preserves full-column model mean, not the mean over the observed subset. Its total gain includes both bulk and shape changes.

Correlated depth cells and profiles are not independent samples; all harms and alternate weightings are retained.

Public reproduction checks compact arithmetic and receipts. Full original-source extraction requires separately retained USGS ZIP/native files.

## Reproduction

Run python tools/validation/gate_current_followup/reproduce.py for offline manifest, all paired-block hashes, independent scalar/witness checks and regeneration of every result field.

Run python -m pytest --import-mode=importlib tools/validation/gate_current_followup -q for 15 tests. Standalone downloads need reproduction-support.tar.gz plus all eight paired-cell archives; see README.

## Record history

- 2026-12-06 · Completed the frozen 32-transect, 20-hourly-field extension of the prior Gate audit. Preserved the old snapshot, new actual-bracket support failures, all controls/harms, independent full-source/profile checks and bounded compute receipts. No production current override or forecast-gain claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-current-followup-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-current-followup-20261206.json)
