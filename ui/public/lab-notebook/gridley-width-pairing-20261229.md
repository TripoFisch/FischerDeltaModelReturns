# Do earlier years offer any same-release shoreline controls?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-pairing-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

Matching similar releases across years gave inconsistent shoreline signals.

## Question

Where direct 2026 comparison fails because of a cloud, what do equally supplied dates in 2024 show?

## Method

Compare each of the three disputed dates with the eight earlier 2024 controls using upstream THA and branch sums separately at the frozen three-hour lag. Preserve the 5% matches and a 10% sensitivity. Include the two other lags, alternative clocks and the 2026 within-year comparison as controls. Retain every unsupported case. Separate the spread in high-release July images at similar flows across years to estimate interannual drift.

## Measured

These are post-comparison and cross-year checks. Never reclassify the unmatched 2026 controls as supported. Flag differing signs, conflicting methods, optical saturation and unstable shoreline as limits. No attribution.

## Results

The 5% match found two of three disputed dates in 2024 controls. Compared with their earlier counterparts, June 17 and June 22 area differences were +9,809 and −4,400 m².

The median two-date difference was +2,704 m² using the original mask but −2,889 m² for fractional near-infrared area. Stable July high-release comparisons also differed between methods.

## Physics

A similar upstream release does not guarantee the same local storage, image response or bank state two years later.

## Prediction

These retrospective matches cannot substitute for the failed same-year comparison.

## Decision

Preserve the mismatch and do not assign the difference to an instrument or flow model.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-pairing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-pairing-20261229.json)
