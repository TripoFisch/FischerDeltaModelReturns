# Can earlier one- to three-day forecasts narrow the day-14 interval sooner?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-rapid-20261229.html) · Temperature ranges and exposure · 2026-12-29 · completed

Using recently verified three-day errors gives better calibration on the Sacramento than on the Feather.

## Question

Are the errors already verified on short leads informative about longer lead uncertainty?

## Method

Pool recent three-day errors by date without counting overlapping launches twice. Scale each site's historical longer-horizon radius with the recent short-error size relative to 2023, limited in both directions. Compare direct three-day updating with a seven-day taper toward the unmodified interval and an alternative conditioning on recent measured thermal variability. Preserve the full day of reporting guard.

## Measured

Require 75–85% coverage on both rivers in both years for a nominal 80% day-14 interval. Width and mean interval score must not increase relative to the previous pulse interval at the same dates. Report startup separately, adverse station, month, tail and lead results, and full availability. A known calendar comparison is research evidence only.

## Results

Matched day-14 coverage becomes 81.3% and 75.6% on the Sacramento. The same method yields 88.1% and 88.2% on the Feather.

During startup the Feather ranges miss too often, covering just 65.7% and 58.8%. Gradually fading the three-day adjustment still leaves matched Feather coverage above 93%.

## Physics

Short-term supply changes can matter before a full fortnight verifies. Their scale does not uniquely determine later uncertainty.

## Prediction

The short-lead signal alone cannot replace a longer calibration archive.

## Decision

Keep the timing distinction for further research and reject the standalone correction.

## Limitations

Use the earlier August–November temperature forecasts and issued GEFS inputs. No change to their mean. Develop the uncertainty methods on 2023 only. Compare 2024 and 2026 separately as known periods with the new methods frozen. Use no 2025, protected gauges, fresh downloads or operating changes. The thermal windows are observation screens without conclusions about fish presence, habitat quality or survival.

The later dates were already known from the previous model comparison. Most launches overlap. Each score retains its own common measurement support. No operational changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-rapid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-bands-rapid-20261229.json)
