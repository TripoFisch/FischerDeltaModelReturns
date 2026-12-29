# How wide are the prediction errors in the cool season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-ranges-20261229.html) · Cool-season water quality · 2026-12-29 · completed

The new day 14 ranges missed too many later measurements for the stated 80% coverage.

## Question

Do earlier matched errors predict the uncertainty at day 14?

## Method

Use the frozen central 80% intervals from earlier same-lead observations only after eight errors are known, compared with the earlier season's fixed envelope at matched leads. Compare eligibility, coverage, width, loss and the number of independent starts.

## Measured

Do not recommend a range with under 20 disjoint starts, coverage below 75%, a larger loss or wider intervals than matched persistence. Retain the sample limitations.

## Results

Each autumn had 21 overlapping launches eligible for intervals after eight previous errors. Only two starts per autumn provided disjoint forecasts with intervals.

The two-path temperature ranges covered 38% and 52% of day 14 means. The corresponding oxygen ranges covered 52% and 29%. The earlier fixed temperature scale gave 24% and 90% on the same observations.

## Physics

A small number of realized errors from one operating regime cannot represent the full variation of later days.

## Prediction

Neither prior local errors nor the older fixed width met the coverage and support conditions.

## Decision

Do not publish these bands as calibrated uncertainty estimates.

## Limitations

At WQ4 and WQ5 on the Feather River request only CDEC temperature sensor 25 and oxygen sensor 61. Frozen transfer on October 23 to December 23, 2024 and 2026, using 44 daily starts per year from October 26 at 08 UTC. Require earlier 48 hourly pairs. Use 336 future hours. The measured clock is a cutoff, with unknown publication and revision times. Exclude 2025. Do not pool the earlier unsupported 2021/23 comparison or use a substitute site.

Only four disjoint starts per autumn and two with eligible day 14 bands. The 2024 and 2026 samples are short historical replays. No independently issued counterpart was identified at the measurement site.

## Reproduction

Follow reproduce.md with the pinned artifacts and native extension. Run python -B verify_final.py public to check the public files and all six CDEC windows plus two CSV response receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-ranges-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-autumn-ranges-20261229.json)
