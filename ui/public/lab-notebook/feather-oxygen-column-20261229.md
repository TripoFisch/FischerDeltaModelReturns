# How well does the Sturgeon oxygen column forecast these sites?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-column-20261229.html) · Feather River water quality · 2026-12-29 · completed

Native oxygen chemistry agreed with the analytical checks but missed the observed oxygen persistence.

## Question

Can atmospheric exchange alone improve on holding the last dissolved oxygen observation?

## Method

Run the native dissolved oxygen column on fixed water trajectories with slow, intermediate and rapid exchange scenarios and a no-demand control. Verify the temperature formula and recurrence independently. Use the earlier July calendar for choice only, then apply unchanged in 2026.

## Measured

Require lower root mean square and mean absolute error than both latest reading and latest daily mean at each site on common hourly, daily and day 14 records. Check full-season and July transfer. Require no extra misses or false warnings, no loss on complete unflagged observations or clock perturbations, plus a successful causal check. Empty classes stay untested. No competitive result without a comparable issued product.

## Results

The largest absolute difference in 120 synthetic steps was under 2 × 10⁻¹⁴ mg/L. In 2024 the slow, intermediate and fast no-demand scenarios had daily RMSE of 0.194, 0.313 and 0.626 mg/L.

In 2026 the same errors were 0.189, 0.388 and 0.892 mg/L against 0.137 for the previous daily mean. Adding a fixed oxygen sink did not solve the problem.

## Physics

The equation is internally consistent. Actual vertical exchange, speed, depth and inflow are unknown. A single water column does not resolve these releases.

## Prediction

All tested exchange scenarios lost to daily persistence in 2026.

## Decision

Reject the unverified column settings for these sites.

## Limitations

Forecaster tests at CDEC WQ4 and WQ5 using 2024 and 2026 temperatures and dissolved oxygen. The earlier outlet study identified coincident raw records but did not inspect oxygen concentrations. Exclude all 2025 records. These are reconstructed observation cutoffs with archived weather issues. Source revision and latency, pool depth, proxy velocity, instrument exposure and calibration remain uncertain. Exposure screens cannot establish biological effect. No operational changes.

The earlier archive included these sites. Its oxygen coverage was known before numerical evaluation. Repeated forecast days share observations. No matching issued oxygen competitor was identified.

## Reproduction

Follow the isolated offline replay with the matching native extension, CDEC event and NAIP archives and run python -B verify_oxygen.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-column-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-oxygen-column-20261229.json)
