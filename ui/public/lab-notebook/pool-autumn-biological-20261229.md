# How many warm and low-oxygen episodes can the autumn methods detect?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-biological-20261229.html) · Cool-season water quality · 2026-12-29 · completed

The higher oxygen screen produced too many false alerts and too few clear days for a dependable separation.

## Question

Can the two-path thermometer and oxygen pulse detect six-hour exposure scenarios at the cooler end of the water year?

## Method

Use the previous temperature, oxygen and joint screens without changes. Include false calls, misses, duration, near-threshold stability, distinct dates and disjoint support. Compare the controls at the same screens and preserve disputed signals.

## Measured

No inference without both classes, no extra missed or false alerts and no worse duration errors in both years under both timing assumptions. Screens are diagnostic only.

## Results

No 16°C or 6 mg/L event persisted for six hours in a complete day. The 9.5 mg/L screen qualified on all 535 forecast-days in 2024 and on 561 of 582 in 2026.

In 2026 the pulse had zero missed days and 21 false calls while holding missed 11 and had 18 false calls. The 429 stable days under a ±0.3 perturbation all qualified, leaving no stable comparison class.

## Physics

A short cool-season sample cannot identify the risk of biological stress. These thresholds are test scenarios.

## Prediction

Fewer misses at the cost of more false alerts fails the stated rule. Repeated forecasts of the same dates are not independent events.

## Decision

Keep these screens as diagnostics only.

## Limitations

At WQ4 and WQ5 on the Feather River request only CDEC temperature sensor 25 and oxygen sensor 61. Frozen transfer on October 23 to December 23, 2024 and 2026, using 44 daily starts per year from October 26 at 08 UTC. Require earlier 48 hourly pairs. Use 336 future hours. The measured clock is a cutoff, with unknown publication and revision times. Exclude 2025. Do not pool the earlier unsupported 2021/23 comparison or use a substitute site.

Only four disjoint starts per autumn and two with eligible day 14 bands. The 2024 and 2026 samples are short historical replays. No independently issued counterpart was identified at the measurement site.

## Reproduction

Follow reproduce.md with the pinned artifacts and native extension. Run python -B verify_final.py public to check the public files and all six CDEC windows plus two CSV response receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-biological-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-autumn-biological-20261229.json)
