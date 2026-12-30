# Can the channel-location result survive swapping the two satellite cameras?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-crosscheck-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Both cameras favored a persistent wet strip west of the gauge. Its exact position varied by up to 120 m, and a further westward shift sometimes did just as well.

## Question

Does the narrow wet strip west of the gauge still appear when Landsat 7 supplies the training geography and Landsat 5 supplies the test?

## Method

Learn a path within 300 m of the gauge from the other instrument and other years. Compare only matched row-side pixels for each displaced alternative and the gauge path. Preserve changes with the original all-variant mask.

## Measured

Measure test and training support per pass, crossing position, displacement differences and whether the preferred side depends on training year or band.

## Results

With Landsat 7 as the test camera, the candidate was 49 m west on two lower-flow dates. The common-pixel wet fraction was 38.3 percentage points higher than at the gauge. The two spectral alternatives favored it by 22.5 and 26.7 points.

With Landsat 5 as the test camera, candidate offsets were 109 and 169 m west. The strip exceeded the gauge by 62.2 percentage points on average and won all three comparisons.

In the reversed test a further 90 m west was 5.0 points better on average and a further 300 m west was almost tied. The narrower support comparison does not resolve which wet band carried flow.

## Physics

Agreement on a side is useful for locating an area to inspect. It does not show that the path is a channel rather than wet farmland.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Use the western side as a survey lead. Do not move the gauge, channel centerline or hydraulic connection.

## Limitations

Only five low-flow passes had daily observations and every one occurred on a falling day. Each comparison uses its own common row-side pixel mask.

The narrower paired mask was chosen after the original all-method near-station test lacked support.

## Reproduction

Use the offline steps in tools/validation/delta_flood_thresholds_20261230/README.md. The replay requires the previously checked Woodland imagery, terrain, mapping and daily discharge caches. Seven numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after the first one-way trial placed a wet strip 49 m west of the gauge. Its local all-variant lower-flow comparison lacked common pixels.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All seven result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-crosscheck-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-crosscheck-20261230.json)
