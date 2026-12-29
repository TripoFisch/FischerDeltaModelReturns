# Can the two station clocks and support survive the autumn time change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-clock-20261229.html) · Cool-season water quality · 2026-12-29 · completed

The repeated clock hour and ordinary gaps removed a few launches from the autumn check.

## Question

Do the two instruments provide enough paired and unpaired readings across the repeated autumn clock hour?

## Method

Verify each date, unit, sensor, duplicate quarter-hour, flagged value, timing conflict and reported zero at each station. Use fixed UTC minus eight hours as before. Shift the alternative through California civil time with the repeated autumn hour excluded and the final hour withheld. Also test a fixed-clock last-hour embargo, complete unflagged days and a 20 UTC launch.

## Measured

Keep all observations visible and exclude unresolved conflicting timestamps from score support. Require equal time and quantity for each comparison. Neither clock is presumed the verified issue or observation convention.

## Results

From 44 scheduled daily starts per year, 40 in 2024 and 42 in 2026 had two consecutive days of paired records. Counting overlapping 14-day horizons, these starts gave 13,410 and 14,106 matched WQ4 hours.

The civil-time sensitivity excluded 16 ambiguous quarter-hour fields at the two sites per year. The comparison with the latest hour withheld retained 39 and 41 starts. Both standard-time archives had eight identical endpoint duplicates and no conflicts.

## Physics

Exact duplicates can safely be counted once. Both possible clock conventions still require confirmation from publication records.

## Prediction

The temperature gain across 12 hours persisted under the two timing checks, though a six-hour criterion failed.

## Decision

Retain the clock sensitivity, report all omitted launches and keep the public adapter unchanged.

## Limitations

At WQ4 and WQ5 on the Feather River request only CDEC temperature sensor 25 and oxygen sensor 61. Frozen transfer on October 23 to December 23, 2024 and 2026, using 44 daily starts per year from October 26 at 08 UTC. Require earlier 48 hourly pairs. Use 336 future hours. The measured clock is a cutoff, with unknown publication and revision times. Exclude 2025. Do not pool the earlier unsupported 2021/23 comparison or use a substitute site.

Only four disjoint starts per autumn and two with eligible day 14 bands. The 2024 and 2026 samples are short historical replays. No independently issued counterpart was identified at the measurement site.

## Reproduction

Follow reproduce.md with the pinned artifacts and native extension. Run python -B verify_final.py public to check the public files and all six CDEC windows plus two CSV response receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-autumn-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-autumn-clock-20261229.json)
