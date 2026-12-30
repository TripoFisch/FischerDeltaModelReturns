# Do the selected rules transfer to later pictures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-verification-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The new seasons test low flows only. The nominal improvement of two pixels vanishes after dropping one image.

## Question

When trained only through 2019, can an observed-water-level shoreline maintain its edge against competing placements in the still unopened 2020–2022 images?

## Method

Use the original later-year protocol and the already catalogued 34 opportunities. Only catalogue identifiers, acquisition metadata, counts and catalogue file sizes have been examined for these years. Fix primary shelf-wide half-unit minimum-cut contact with no high-stage switch. Compare the identical zero-penalty contact solution as a simpler independent challenger. Keep the earlier connected stage, static water map, 300 m and mapped-class descriptive switches as named controls. Include the two-compartment graded rank with the ordinary upper continuation, and the unconnected half-unit prediction as secondary checks. No width addition.

Require complete event-mode stage and discharge interpolation on the registered fixed clock. Compare the alternate seasonal Pacific clock using its own support. Test the entire fitted method on each clock separately. Keep stage gains and losses under a 0.12 m upward and downward shift to the evaluation stage as separate stress cases. No cloud imputation. Average by clear pixel counts as in development, and report dates won, lost and tied, specific withdrawal of the single strongest gain, low, moderate and high support independently. Exclude 31 May if the next-midnight query would exceed the approved window.

Only earlier winters contribute to optical fits. Derive any field-based geometry from pre-2020 survey entries. Independent confirmation of moderate-flow transfer requires at least two usable moderate cases and eight eligible scenes across multiple years. Require both measures better than static, unmodified connected and 300 m descriptive-switch maps, gains remaining after dropping each best date and no extra high-flow errors. A lack of broad floods remains a gap even when the nominal count criterion passes. Do not replace the physical calculation on this basis.

## Measured

The direct method is preferred over the graph regularizer where the gain does not survive either optical comparison, clock and best-date removal. Keep zero-penalty evaluation separate from the primary test. If only ordinary conditions are present, report ordinary conditions alone.

## Results

Of 34 previously unscored Landsat dates, 25 were eligible. All estimated flows were below 2 cubic metres per second. No moderate or high-flow transfer test was possible.

Across 164,670 valid primary samples, the terrain control missed all 8,995 observed waters. The half-unit method missed 8,981 and added 12 false wet pixels for 8,993 errors. It won eight dates, lost ten and tied seven. Without its best date it lost one pixel overall.

The zero-penalty challenger missed 8,974 and added 13 false wet pixels. Alternate-label total errors were 12,125 for terrain, 12,103 for half-unit and 12,097 for zero-penalty.

At a downward level shift of 0.12 m, the simpler method lost its advantage after best-date removal. Both methods failed the independent transition criteria.

## Physics

Near-universal dry predictions are uninformative about channel location when the water is narrow or away from the measured canal.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Reject an independent transition claim. Inspect false dry rates and source geography before accepting apparently small pixel errors.

## Limitations

Prior 2023 exploratory labels and the same static terrain motivated the design. The later images are a new test in an open historical development period, not a sealed production holdout or a forecast issued before its observations.

The historical later-year comparison was independent of training by date. It still uses the same station, optical instruments and map geometry.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:41:36.226348+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-verification-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-verification-20261230.json)
