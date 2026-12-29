# Is a temporary water-level difference visible in the river itself?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-anomaly-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

The satellite record could not confirm or dismiss a temporary level difference at Gridley.

## Question

Does observed river area during the 2026 disagreement resemble control scenes with similar upstream releases or similar reported stage?

## Method

Keep measured stage within 15 minutes and a three-hour lagged outlet total with standard and civil JSON clock alternatives. Compare each disputed scene to controls with releases within 5% and a 10% sensitivity. Score absolute stage errors under the raw stage and a separate earlier 0.285665 m offset scenario only where both are in 2024 support. Compare stable and disputed days as separate tests without editing data.

## Measured

Support at least five usable 2024 control days over 0.5 m of reported stage, two usable disputed 2026 days, four usable 2026 control days and at least two matched control days with the same release regime before interpreting a shift. Require a reproducible control response across spectral and classification masks, unchanged direction under a one-pixel shift, and an anomaly exceeding held-control error. If a gate fails retain an unresolved result. No water-level correction, fish inference or instrument diagnosis from imagery alone.

## Results

At the June 12, 17 and 22 overpasses the reported stage was 22.92, 23.01 and 23.11 m. The fitted optical levels averaged 0.099 m below those readings.

After applying the earlier 0.286 m offset scenario the average difference changed to +0.187 m. No usable same-year reference date matched within 5% or even 10% of the upstream release.

## Physics

The receiving channel may respond to other inflows or backwater. A stage rating and its derived discharge do not independently confirm an anomaly.

## Prediction

The primary control fit failed its rank requirement and lacked comparable releases. The apparent residual cannot choose a correction.

## Decision

Leave the measurements unaltered and seek an independent level reference.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-anomaly-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-anomaly-20261229.json)
