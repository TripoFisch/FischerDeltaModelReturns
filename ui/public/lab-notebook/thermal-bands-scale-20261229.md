# Do observed thermal swings explain changes in forecast uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-scale-20261229.html) · Temperature ranges and exposure · 2026-12-29 · completed

Water movement and projected weather variation alone leave the uncertainty ranges too wide.

## Question

Can a stable dimensionless error relation transfer between quiet and variable operating periods?

## Method

Estimate the scale of the initial water state from the previous two weeks of daily change, omitting the most recent day. Compare a recent first-difference measure, an older weather-trajectory spread measure and a combination with forecast drift. Normalize historical residuals by their own issue-only scale and restore them with the current issue scale. Cap relative scaling effects and retain an unscaled control.

## Measured

Require 75–85% coverage on both rivers in both years for a nominal 80% day-14 interval. Width and mean interval score must not increase relative to the previous pulse interval at the same dates. Report startup separately, adverse station, month, tail and lead results, and full availability. A known calendar comparison is research evidence only.

## Results

Scaling historical errors by recent daily water changes yields day-14 coverage of 87.0% and 86.5% on the Sacramento and 92.4% and 89.6% on the Feather.

Weather-only scaling yields 91.5% and 92.9% on the Sacramento and 96.7% and 94.6% on the Feather. Combining air, water and projected drift still misses the target.

## Physics

The weather trajectory has variation without directly measuring forecast uncertainty or a release change.

## Prediction

The fitted scales do not bring nominal 80% ranges inside the coverage tolerance across the two rivers.

## Decision

Reject the three standalone scale estimates.

## Limitations

Use the earlier August–November temperature forecasts and issued GEFS inputs. No change to their mean. Develop the uncertainty methods on 2023 only. Compare 2024 and 2026 separately as known periods with the new methods frozen. Use no 2025, protected gauges, fresh downloads or operating changes. The thermal windows are observation screens without conclusions about fish presence, habitat quality or survival.

The later dates were already known from the previous model comparison. Most launches overlap. Each score retains its own common measurement support. No operational changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-scale-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-bands-scale-20261229.json)
