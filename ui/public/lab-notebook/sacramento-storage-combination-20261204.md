# Observed mainstem storage helps the release pulse but not the storm deficit

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-storage-combination-20261204.html) · River budgets and transport · 2026-12-04 · completed

Combining the measured Sutter boundary with previously frozen mainstem storage estimates nearly closes the April release-pulse upper balance. The storm balance worsens, and full November still lacks roughly 54 m3/s.

## Question

Can independently specified mainstem storage explain the remaining boundary-adjusted deficit on exactly the same observation intervals?

## Method

Require exact equality of interval masks and prior flux volumes before combining the Butte Slough result with earlier p10, median and p90 width cases.

Retain all frozen width cases and distinguish mainstem tangent storage from unknown Sutter, floodplain and tributary storage.

Evaluate Tisdale design geometry and Karnak nominal pump capacity only as physical scale constraints, never as observed flow.

This is explicitly a post-result diagnostic and retrospective notebook write-up, not a preregistered independent test.

## Measured

Residual after mainstem storage on exact ledger intervals; stage coverage; fixed-width sensitivity; idealized structure capacity scales.

## Results

Upper residual with Butte Slough versus with median-width mainstem storage: April initialization -22.67 to -12.38; release pulse +21.96 to +0.87; storm -36.55 to -44.40; full November -60.79 to -53.93 m3/s.

Full November remains -54.48 to -52.71 m3/s across the p10-to-p90 width cases. The storm becomes worse in every width case.

On the exact full-November ledger intervals, Butte Slough stage changes by -0.844 m and lower Sutter SB2 by -0.744 m. Incomplete SB1/SB3 support prevents whole-mask changes there.

No exact prior storage result exists for the November transfer window; its combined storage result remains missing rather than interpolated or inferred.

An ideal fully open 33-ft Tisdale notch would require at least 41.34 ft total energy elevation to carry 69.54 m3/s instantaneously. This ignores losses and tailwater, excludes other-weir overflow, and supplies no actual November flow.

Published Karnak PP1 plus PP3 nominal capacities total approximately 53.80 m3/s. Capacity is not actual pumping, and irrigation returns cannot be added without their paired withdrawals.

Three focused diagnostic tests passed; the combined attribution, diagnostic and salinity-scoring group passed 19 tests.

## Physics

Observed stage changes and historical section widths provide a limited mainstem storage diagnostic. Keeping identical interval masks prevents gapped flow volumes from being compared against unrelated whole-window endpoint stages.

## Prediction

This is a post-result attribution diagnostic, not a new forecast or independent validation. No width, effective storage area or operating rate was fitted to erase the deficit.

## Decision

Keep mainstem storage in the accounting, retain its storm regression, and acquire independent lateral rainfall and managed-storage evidence. Do not close the remaining budget with inferred gate or pumping time series.

## Limitations

Historical widths at three sections are not modern reach-wide geometry. Width quantiles are not proven spatial bounds; Sutter and floodplain storage are excluded.

Point-stage declines cannot be converted to storage volume without independent connected-area and elevation information.

Tisdale design versions differ, current commissioning and operation histories were unavailable, and stage alone omits velocity head. No structure-derived inflow is used in the ledger.

A historical model estimated Cross Canal from Steelhead Creek and partly reconstructed other boundaries from Verona. Those estimates are not independent measured forcing for a Verona contest.

## Reproduction

python tools/validation/river_budget_attribution/diagnostics.py RESULTS_JSON OBSERVATIONS tools/validation/river_storage/results/20261204-storage.json NEW_DIAGNOSTIC_JSON

python -m pytest python/tests/test_river_attribution_diagnostics.py -q

Prior frozen storage result SHA256 5a52a7d3453e980d9b20633b38b9fc2edac95312b1f2f2286c2410e84e9bff05; reviewed diagnostic artifact SHA256 6214478eaf63e324075d104ef057c321d7cea307d5ddf18a6fb7b5a0c60adf9d.

## Record history

- 2026-12-04 · Retrospective write-up of a post-result diagnostic. Prior widths stayed fixed; no parameters were selected from the combined residual.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-storage-combination-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-storage-combination-20261204.json)
