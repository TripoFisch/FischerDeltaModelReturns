# Can weather-conditioned forecast paths anticipate changing thermal uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-analog-20261229.html) · Temperature ranges and exposure · 2026-12-29 · completed

Comparable historical paths and early verified errors reach 80–82% coverage on matched day-14 dates, with important losses elsewhere.

## Question

Can historical forecast sequences with comparable initial water movement and warming or cooling signals represent a different year?

## Method

Treat each complete 2023 issue as an entire 14-day residual path. Use the 24 closest annual paths by normalized calendar date, initial water variation, forecast thermal drift and weather change. Preserve internal temporal dependence. Compare a full unweighted library, variable-based similarities, calendar alone and a short-lead-adjusted ensemble. Freeze the distance weights before inspecting later scores. Do not combine watersheds.

## Measured

Require 75–85% coverage on both rivers in both years for a nominal 80% day-14 interval. Width and mean interval score must not increase relative to the previous pulse interval at the same dates. Report startup separately, adverse station, month, tail and lead results, and full availability. A known calendar comparison is research evidence only.

## Results

Matched coverage for Sacramento is 80.5% and 82.1%, and for Feather 80.0% and 81.0%. The earlier Feather intervals narrow from 2.887 to 2.349°C in 2024 and from 3.215 to 2.857°C in 2026.

In 2026 the Feather interval score worsens from 3.215 to 3.706. Sacramento intervals widen in both years and cover only 61.2% and 57.6% of the startup predictions.

## Physics

Related weather and earlier river changes can help describe an error path. The most similar year may still impose an incorrect spread or direction.

## Prediction

The nominal matched coverage target is met. The width, severity of remaining misses and startup performance fail to support transfer.

## Decision

Retain the combination as a research lead only. Preserve cold and warm tails independently.

## Limitations

Use the earlier August–November temperature forecasts and issued GEFS inputs. No change to their mean. Develop the uncertainty methods on 2023 only. Compare 2024 and 2026 separately as known periods with the new methods frozen. Use no 2025, protected gauges, fresh downloads or operating changes. The thermal windows are observation screens without conclusions about fish presence, habitat quality or survival.

The later dates were already known from the previous model comparison. Most launches overlap. Each score retains its own common measurement support. No operational changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-analog-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-bands-analog-20261229.json)
