# Can two local oxygen measurements identify a shared moving signal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-transport-20261229.html) · Feather River water quality · 2026-12-29 · completed

Coupling both sensors helped one location while degrading the other.

## Question

Do pool coupling or a shared, phase-resolved anomaly work better than independent local column updates?

## Method

Compare held oxygen, repeated local cycle, constant saturation residual, two-point mixing and slow residual exchange. Test a higher-risk, two-station daily cycle model with exchange and a short forecast of the earlier shared tendency. Mark hypothetical hydraulic connections. No future measured forcing.

## Measured

Require lower root mean square and mean absolute error than both latest reading and latest daily mean at each site on common hourly, daily and day 14 records. Check full-season and July transfer. Require no extra misses or false warnings, no loss on complete unflagged observations or clock perturbations, plus a successful causal check. Empty classes stay untested. No competitive result without a comparable issued product.

## Results

In 2026 the common departure method lowered WQ4 daily error from 0.176 to 0.139 mg/L against its prior mean. WQ5 worsened from 0.080 to 0.134.

The shared tendency had pooled errors of 0.350 and 0.168 mg/L, worse than both persistence controls in both seasons.

## Physics

A shared daily signal does not imply equal mixing or the same dissolved oxygen state at the bend and the control structure.

## Prediction

Averaging these stations can conceal a large loss at the better observed upstream site.

## Decision

Reject the common trend and symmetric exchange rules.

## Limitations

Forecaster tests at CDEC WQ4 and WQ5 using 2024 and 2026 temperatures and dissolved oxygen. The earlier outlet study identified coincident raw records but did not inspect oxygen concentrations. Exclude all 2025 records. These are reconstructed observation cutoffs with archived weather issues. Source revision and latency, pool depth, proxy velocity, instrument exposure and calibration remain uncertain. Exposure screens cannot establish biological effect. No operational changes.

The earlier archive included these sites. Its oxygen coverage was known before numerical evaluation. Repeated forecast days share observations. No matching issued oxygen competitor was identified.

## Reproduction

Follow the isolated offline replay with the matching native extension, CDEC event and NAIP archives and run python -B verify_oxygen.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-transport-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-oxygen-transport-20261229.json)
