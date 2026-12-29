# Which errors are still outside the stated range?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-reliability-20261229.html) · Temperature ranges and exposure · 2026-12-29 · completed

A near-target average hides station coverage from 63.6% to 89.6% in the 2026 Sacramento comparison.

## Question

When and where does coverage break down?

## Method

Report station and month coverage, colder and warmer misses, full available launches and only matched support. Split into early launches and those with enough own-season history. Compare day 1, 7 and 14. For the primary annual calendar-conditioned method, bootstrap paired changes using 14-day launch blocks. Count distinct target dates and repeat with nominal 50% and 90% limits.

## Measured

Avoid calibration claims for sparse cells. Keep paired intervals and launch counts explicit. No uncertainty rule may be promoted from these retrospective comparisons.

## Results

The combined historical-path and short-lead method covers 63.6% at Keswick and 89.6% at Balls Ferry on matched dates. Its Sacramento coverage of nominal 50% bands is 61.8% in 2024 and 55.6% in 2026.

Sacramento water in 2024 was colder than the nominal 80% limit 64 times and warmer five times. In 2026 the Feather was warmer than the upper limit 37 times and colder than the lower limit five times.

## Physics

Directional misses can reflect persistent warm or cold bias as well as width. A symmetric band alone cannot separate them.

## Prediction

The nominal 80% result does not transfer uniformly across gauges, leads or probability levels.

## Decision

Retain the station and directional diagnostics before testing asymmetric ranges.

## Limitations

Use the earlier August–November temperature forecasts and issued GEFS inputs. No change to their mean. Develop the uncertainty methods on 2023 only. Compare 2024 and 2026 separately as known periods with the new methods frozen. Use no 2025, protected gauges, fresh downloads or operating changes. The thermal windows are observation screens without conclusions about fish presence, habitat quality or survival.

The later dates were already known from the previous model comparison. Most launches overlap. Each score retains its own common measurement support. No operational changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-reliability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-bands-reliability-20261229.json)
