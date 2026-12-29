# How often would low-oxygen warnings be missed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-alerts-20261229.html) · Feather River water quality · 2026-12-29 · completed

The 6 mg/L fishing screen was never reached. A higher test screen exposed false alarms.

## Question

Are there verified threshold crossings or prolonged dips to forecast?

## Method

Track 6 mg/L from the regional fishing configuration, additional analytical screens at 8 and 9.5 mg/L, and below 90% of nominal freshwater saturation. Count missed daily and six-hour conditions, false calls, hours and duration by episode on complete data. Assess sensitivity to a single hour or a 0.3 mg/L margin.

## Measured

Require actual support on each side of the screen. Never report a season with no observed low days as evidence of warning skill. These are measurement screens only.

## Results

Both stations stayed above 8 mg/L in the observed hours. The regional 6 mg/L level therefore has no positive support.

At WQ5 in 2026 the selected method missed one of 259 six-hour events below 9.5 mg/L and raised 129 false alerts. Daily persistence missed 21 with no false alerts. Only 33 distinct observed event days underlie the 259 forecasts.

## Physics

The analytical screen illustrates duration sensitivity. It cannot establish a longer-term effect on fish.

## Prediction

Near-threshold errors create a large tradeoff between missed events and false calls. The same method missed 111 of 133 equivalent WQ4 cases in 2024.

## Decision

Withhold any warning recommendation or fishing-skill claim.

## Limitations

Forecaster tests at CDEC WQ4 and WQ5 using 2024 and 2026 temperatures and dissolved oxygen. The earlier outlet study identified coincident raw records but did not inspect oxygen concentrations. Exclude all 2025 records. These are reconstructed observation cutoffs with archived weather issues. Source revision and latency, pool depth, proxy velocity, instrument exposure and calibration remain uncertain. Exposure screens cannot establish biological effect. No operational changes.

The earlier archive included these sites. Its oxygen coverage was known before numerical evaluation. Repeated forecast days share observations. No matching issued oxygen competitor was identified.

## Reproduction

Follow the isolated offline replay with the matching native extension, CDEC event and NAIP archives and run python -B verify_oxygen.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-oxygen-alerts-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-oxygen-alerts-20261229.json)
