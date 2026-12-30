# Can nearly equal river levels hide different floodplain histories?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-twoclocks-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Two matched-stage pairs with clearly opposed trends tell opposite stories.

## Question

On independently classified images, do receding waters cover more ground than rising waters at nearly the same river stage?

## Method

The 30 January and 3 March 2023 contrast is already known in QA, so use it as a worked example and keep the search across all pairs visible. Pair every state-supported date within 12 cm in station level, the established uncertainty scale. Compare exactly the same clear pixels in each pair on the common QA, reflectance, buffered reflectance and unanimous subsets. Include only the six previously defined 72-hour measures. Keep the full pair series and acknowledge reused dates.

For directional classification, call a difference informative only when one date lost at least 12 cm and the other rose by at least 12 cm in the prior 72 hours. Avoid treating rows from the same terrain or overlapping dates as independent samples. Check both time conventions. A second comparison orders every pair by prior decline whether or not the signs differ.

Use an additional larger window around the mapped channel only as a distance diagnostic. Separate the original mapped NHD waters from the connected 3.89 m plateau and surrounding elevated land. Do not infer when a ditch opened or how much water remained from a label.

## Measured

Report observed stages, signed changes, usable pixels and fraction wet on each mask, count directional matches and reversals, and label ambiguity. Require the worked example to survive both labels and two qualified opposite-direction pairs before claiming more than a single useful example.

## Results

Five of eleven near-level pairs show more water following decline under both optical rules. Only one of two pairs with a substantial rise and fall follows that direction.

On 30 January and 3 March 2023, current levels differed by about 3.6 mm. The previous 72 hours saw a 0.964 m fall versus a 0.920 m rise. The flag showed water on 1,663 versus 587 of the same 6,383 pixels.

On stricter common agreement support the counts were 1,006 versus 443. Of the difference of 563 pixels, 552 lay on the unresolved plateau outside mapped water. The 3 May 2019 and 30 May 2023 pair reversed the expected relationship.

## Physics

A matched station level does not determine inundation uniquely. The much larger difference in one pair is concentrated in the terrain gap.

## Prediction

The pairs were found after inspection of the historical support. They motivate a mechanism test and cannot independently validate it.

## Decision

Keep the pair as a stress case. Reject a universal direction rule.

## Limitations

The two dates are selected after the original comparison. A different classifier checks one source of uncertainty but uses the same satellite. A change in land cover or optical appearance is not ruled out.

The two images in each pair have different acquisition dates. Weather, vegetation, visibility and local management can change.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:07:26.652493+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-twoclocks-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-twoclocks-20261230.json)
