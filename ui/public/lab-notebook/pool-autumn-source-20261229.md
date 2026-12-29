# Did a different archive format capture the missing earlier oxygen history?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-source-20261229.html) · Cool-season water quality · 2026-12-29 · completed

The alternate format also returned no measurements in the August 2–29 subsets of 2021 and 2023.

## Question

Could the empty late-summer event records be specific to JSON?

## Method

Query CDEC CSV for the first exact August 2–29 subset of the original 2021 and 2023 two-station event requests. Compare duration, station and sensor list, requested boundaries, response status and row counts to the corresponding sealed JSON receipts. Leave the failed comparison intact.

## Measured

A different format requires exact station, time and unit confirmation. Zero rows cannot be scored. Do not use a sample result to claim availability across either full year.

## Results

For each subset, CDEC supplied an 88-byte CSV header containing the expected nine fields but no observations. Earlier four-byte JSON replies contained empty arrays.

The paired query checks matched station IDs, duration and sensors. Only the first one of the three earlier windows per year was checked through CSV.

## Physics

The empty record is consistent across two formats for these dates. The reason for this gap remains unknown.

## Prediction

Neither format allowed a measured forecast score for those windows.

## Decision

Retain the unsupported dates and treat the two new autumn periods as a separate comparison.

## Limitations

At WQ4 and WQ5 on the Feather River request only CDEC temperature sensor 25 and oxygen sensor 61. Frozen transfer on October 23 to December 23, 2024 and 2026, using 44 daily starts per year from October 26 at 08 UTC. Require earlier 48 hourly pairs. Use 336 future hours. The measured clock is a cutoff, with unknown publication and revision times. Exclude 2025. Do not pool the earlier unsupported 2021/23 comparison or use a substitute site.

Only four disjoint starts per autumn and two with eligible day 14 bands. The 2024 and 2026 samples are short historical replays. No independently issued counterpart was identified at the measurement site.

## Reproduction

Follow reproduce.md with the pinned artifacts and native extension. Run python -B verify_final.py public to check the public files and all six CDEC windows plus two CSV response receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-autumn-source-20261229.json)
