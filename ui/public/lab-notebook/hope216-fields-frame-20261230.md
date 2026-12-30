# Where exactly does the Woodland water stop?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-frame-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The largest patch of missed water ends along a real, straight line. A smaller patch has an even longer visible edge.

## Question

Is the 370 m edge of missed water a real optical boundary across the entire image, or an artifact of our reach, no-data or nearest-neighbor masks?

## Method

Preserve the exact sensor grids, reach, 26 previously opened January through May overpasses in 2017 to 2023, graph and gauge clock of the Woodland narrow-channel study. No protected periods or issued forecasts. Confirm the earlier false and missed water budgets. Use only the 13 February 2023 target from that study to define a fixed line. Record UTM zone 10 N and geographic endpoints. Measure clear dry neighbors on the opposite side before any crop or terrain selection.

Find all horizontal and vertical runs between a missed-water cell and its observed dry neighbor, without treating image and cloud edges as real banks. Confirm the selected longest run against four- and eight-neighbor components. Retain ties if they exist. In fixed symmetric 10, 30 and 100 m strips inside the two endpoints, measure primary, alternate infrared and scene water, paired clear and strong supports on every original date. Do not reselect the line.

## Measured

Confirm counts exactly and compare wet-minus-dry side contrasts by date. Keep the target day separate. Test synthetic reversed polarity, holes, translation and transpose and report when the visible contrast vanishes.

## Results

On 13 February 2023 the same 2,130 cells formed the largest group under shared-edge or corner connectivity. Its selected edge runs 370 m east from UTM zone 10N easting 616,690 m, northing 4,280,940 m. Clear water is on the north side.

Of the 37 nearest pairs, all 37 show a near-infrared break and 36 show it in shortwave infrared. All 20 high-confidence pairs agree. Within 30 m the near-infrared test marked all 111 northern cells and 20 southern cells wet.

The first whole-image longest-line check failed because a separate patch has a 500 m edge. We kept the earlier largest-patch definition and retained the separate longer line in the results. On 9, 14 and 24 April the immediate area was dry under the selected test.

## Physics

An optical discontinuity crosses a flat mapped surface. A location where two observations disagree with a flat surface is worth checking against independently surveyed geometry.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Use the fixed endpoints for the land and drainage inquiries. No hydraulic barrier follows from these images.

## Limitations

These scenes and this February boundary are already known. The line is a diagnostic location for independent field checks. It is not an independently validated dry bank.

Only four image rows extend south of this line. The 100 m comparison loses support at the lower image margin.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:32:19.342422+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-frame-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-frame-20261230.json)
