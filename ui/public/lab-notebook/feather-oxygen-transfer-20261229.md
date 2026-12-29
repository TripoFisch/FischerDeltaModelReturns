# Does oxygen forecast performance hold up through day 14?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-transfer-20261229.html) · Feather River water quality · 2026-12-29 · completed

An apparent July gain disappeared on the following available season.

## Question

Can a July selection transfer across a season to the next available year with a reliable historical error range?

## Method

Use the previously acquired 2024 and 2026 summer calendars with 2024 alone for choice. Lock scripts, parameters and 2024 results before numerical scoring of 2026 oxygen. Match baselines and actual measurements by lead. Evaluate empirical 80% interval coverage on 2026 and its final day separately.

## Measured

Require lower root mean square and mean absolute error than both latest reading and latest daily mean at each site on common hourly, daily and day 14 records. Check full-season and July transfer. Require no extra misses or false warnings, no loss on complete unflagged observations or clock perturbations, plus a successful causal check. Empty classes stay untested. No competitive result without a comparable issued product.

## Results

The selected departure rule had daily error of 0.1621 mg/L against 0.1628 for the latest value in 2024. In 2026 the trial rose to 0.1914 against 0.1375, and missed daily persistence in July alone.

The final-day error was 0.229 mg/L against 0.194 for persistence. Its earlier nominal 80% range covered only 22 of 30 later WQ4 and 19 of 30 WQ5 final days.

## Physics

There is too little temperature and oxygen history to calibrate robust uncertainty for this pool.

## Prediction

The earlier residual bands were too narrow or misplaced even though both sensors retained high oxygen.

## Decision

Reject the forecast and its uncertainty range.

## Limitations

Forecaster tests at CDEC WQ4 and WQ5 using 2024 and 2026 temperatures and dissolved oxygen. The earlier outlet study identified coincident raw records but did not inspect oxygen concentrations. Exclude all 2025 records. These are reconstructed observation cutoffs with archived weather issues. Source revision and latency, pool depth, proxy velocity, instrument exposure and calibration remain uncertain. Exposure screens cannot establish biological effect. No operational changes.

The earlier archive included these sites. Its oxygen coverage was known before numerical evaluation. Repeated forecast days share observations. No matching issued oxygen competitor was identified.

## Reproduction

Follow the isolated offline replay with the matching native extension, CDEC event and NAIP archives and run python -B verify_oxygen.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-oxygen-transfer-20261229.json)
