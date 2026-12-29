# Can probabilities improve thermal timing and duration estimates without changing the water forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-exposure-20261229.html) · Temperature ranges and exposure · 2026-12-29 · completed

Keeping temperature errors in their original daily order improves weekly event probabilities relative to shuffling the same forecasts.

## Question

Can complete historical trajectories avoid errors caused by treating the next seven days independently?

## Method

Use the original inclusive 9–24°C and 11.9–21.9°C windows. Compare mean thresholding, date-matched trajectories, a deterministic shuffled-time control and seasonal analogues on each complete forecast week. Score the probability of any excursion by Brier error, expected day count by absolute and RMS error, and missed and false calls at probability 0.5. Preserve empty observed classes and the two rivers separately. Report onset and duration where measurable.

## Measured

Reduce Brier and weekly duration error on both river calendars in both later years without increasing misses or false calls. Require measured events, paired support and explicit empty cases. No fish-location inference.

## Results

The coherent analogue paths improve the weekly excursion probability score in all eight river, week and year comparisons for the 11.9–21.9°C indicator relative to independent daily permutations.

The early-error adjustment reduces second-week Sacramento misses from 54 to 14 in 2024 but adds five false calls. In 2026 misses remain 27 and false calls rise from 13 to 45. No broader-window events occur on the paired later records.

## Physics

Serial errors can persist through a week. Preserving each trajectory captures duration information lost by independent daily shuffling.

## Prediction

The probability improvement relative to shuffling does not give reliable superiority to the original point-based trigger.

## Decision

Preserve within-week dependence in research. Reject a warning change.

## Limitations

Use the earlier August–November temperature forecasts and issued GEFS inputs. No change to their mean. Develop the uncertainty methods on 2023 only. Compare 2024 and 2026 separately as known periods with the new methods frozen. Use no 2025, protected gauges, fresh downloads or operating changes. The thermal windows are observation screens without conclusions about fish presence, habitat quality or survival.

The later dates were already known from the previous model comparison. Most launches overlap. Each score retains its own common measurement support. No operational changes.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-bands-exposure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-bands-exposure-20261229.json)
