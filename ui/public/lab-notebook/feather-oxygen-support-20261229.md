# Are the summer oxygen records suitable for daily tests?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-support-20261229.html) · Feather River water quality · 2026-12-29 · completed

Two stations provide enough summer coverage for a conditional oxygen forecast comparison.

## Question

How much matched support is available, and could isolated or flat readings dominate the score?

## Method

Check bounds and data flags before using the concentrations. Retain exact times and duplicate checks for temperature and oxygen together. Quantify long runs, isolated spikes and cross-station differences without deleting observations merely because they look suspicious.

## Measured

Use the paired timestamps only, count every missing issue or target and check complete unflagged results as well. No assignment of meter fault from disagreement alone.

## Results

WQ4 and WQ5 contributed 701 and 703 paired hourly readings in 2024, then 1,835 each in 2026. The 48-hour history requirement retained 14 and 33 of the 39 starts.

No hour met the isolated-spike test. The longest identical oxygen runs at WQ4 reached 32 and 45 hours. We kept all in-range observations.

## Physics

The paired records allow a measurement comparison. Blank flags do not rule out rounding, common station outages or drift.

## Prediction

Only eligible launches and supported targets can be scored. Overlap greatly reduces the independent evidence.

## Decision

Keep paired records and require explicit support for each claim.

## Limitations

Forecaster tests at CDEC WQ4 and WQ5 using 2024 and 2026 temperatures and dissolved oxygen. The earlier outlet study identified coincident raw records but did not inspect oxygen concentrations. Exclude all 2025 records. These are reconstructed observation cutoffs with archived weather issues. Source revision and latency, pool depth, proxy velocity, instrument exposure and calibration remain uncertain. Exposure screens cannot establish biological effect. No operational changes.

The earlier archive included these sites. Its oxygen coverage was known before numerical evaluation. Repeated forecast days share observations. No matching issued oxygen competitor was identified.

## Reproduction

Follow the isolated offline replay with the matching native extension, CDEC event and NAIP archives and run python -B verify_oxygen.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-oxygen-support-20261229.json)
