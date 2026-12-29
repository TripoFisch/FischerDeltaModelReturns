# Does forecast heating explain the oxygen signal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-heating-20261229.html) · Feather River water quality · 2026-12-29 · completed

More accurate future temperatures alone did not repair the selected oxygen method.

## Question

Does resolving a recurring temperature cycle and regional air forcing help oxygen forecasts?

## Method

Forecast temperature with persistence, a repeated cycle, filtered earlier GEFS air anomalies and a two-sensor thermal approach. Score temperature separately. Test saturation plus the observed local departure. Keep any measured future temperature substitution as a diagnostic only.

## Measured

Require lower root mean square and mean absolute error than both latest reading and latest daily mean at each site on common hourly, daily and day 14 records. Check full-season and July transfer. Require no extra misses or false warnings, no loss on complete unflagged observations or clock perturbations, plus a successful causal check. Empty classes stay untested. No competitive result without a comparable issued product.

## Results

Repeating yesterday's temperature cycle had nearly identical daily error to holding its mean in 2024. Regional air adjustments raised the 2026 temperature error to 0.892–1.001°C against 0.872°C for the mean.

On 18 complete 2026 paths, giving the selected oxygen method the actual later temperature raised its error from 0.176 to 0.222 mg/L. The intermediate native case improved only from 0.435 to 0.426.

## Physics

Temperature affects equilibrium capacity. It cannot determine the actual departure from that equilibrium in a managed pool.

## Prediction

The exact future-temperature calculation is a diagnostic. It offers no deployable gain.

## Decision

Reject a fixed concentration departure as the explanation for these variations.

## Limitations

Forecaster tests at CDEC WQ4 and WQ5 using 2024 and 2026 temperatures and dissolved oxygen. The earlier outlet study identified coincident raw records but did not inspect oxygen concentrations. Exclude all 2025 records. These are reconstructed observation cutoffs with archived weather issues. Source revision and latency, pool depth, proxy velocity, instrument exposure and calibration remain uncertain. Exposure screens cannot establish biological effect. No operational changes.

The earlier archive included these sites. Its oxygen coverage was known before numerical evaluation. Repeated forecast days share observations. No matching issued oxygen competitor was identified.

## Reproduction

Follow the isolated offline replay with the matching native extension, CDEC event and NAIP archives and run python -B verify_oxygen.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-heating-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-oxygen-heating-20261229.json)
