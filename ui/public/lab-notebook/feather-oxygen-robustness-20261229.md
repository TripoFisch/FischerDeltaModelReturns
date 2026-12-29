# Would clock or sensor differences reverse the result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-robustness-20261229.html) · Feather River water quality · 2026-12-29 · completed

Causal checks passed. The gain did not survive meter uncertainty or a one-hour delay.

## Question

Can a candidate use only what was available by its own cutoff and withstand modest input uncertainty?

## Method

Remove all post-launch observations in the main forecast check. Move the cutoff back one hour. Test summer labels shifted by one hour, initial oxygen or temperature perturbations, barometric sensitivity and paired missing or flagged data. Keep all results and the original selection.

## Measured

Require lower root mean square and mean absolute error than both latest reading and latest daily mean at each site on common hourly, daily and day 14 records. Check full-season and July transfer. Require no extra misses or false warnings, no loss on complete unflagged observations or clock perturbations, plus a successful causal check. Empty classes stay untested. No competitive result without a comparable issued product.

## Results

Inputs were unchanged when every observation after each of the 78 candidate launches was removed. None of eight timing, temperature, oxygen or pressure tests cleared the full gate in either season.

Withholding the latest hour raised the selected 2026 error from 0.191 to 0.230 mg/L. Shifting initial oxygen by ±0.3 mg/L gave 0.329–0.381 mg/L.

## Physics

The sensitivity is much greater to starting concentration than to the tested air-pressure adjustment. No actual meter error of that size is asserted.

## Prediction

The forecast fails even before introducing possible reporting delays.

## Decision

Do not substitute this estimate for the observed state.

## Limitations

Forecaster tests at CDEC WQ4 and WQ5 using 2024 and 2026 temperatures and dissolved oxygen. The earlier outlet study identified coincident raw records but did not inspect oxygen concentrations. Exclude all 2025 records. These are reconstructed observation cutoffs with archived weather issues. Source revision and latency, pool depth, proxy velocity, instrument exposure and calibration remain uncertain. Exposure screens cannot establish biological effect. No operational changes.

The earlier archive included these sites. Its oxygen coverage was known before numerical evaluation. Repeated forecast days share observations. No matching issued oxygen competitor was identified.

## Reproduction

Follow the isolated offline replay with the matching native extension, CDEC event and NAIP archives and run python -B verify_oxygen.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-robustness-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-oxygen-robustness-20261229.json)
