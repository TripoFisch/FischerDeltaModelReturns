# Which open Woodland events have a measurable flood margin?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-visibility-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Twenty usable Landsat views provide a second geographic test.

## Question

Can Landsat 8 and 9 provide time-matched inundation measurements to test transfer independently of the New Hope imagery?

## Method

Fetch small open Landsat 8 and 9 Collection 2 image windows for the 38 public catalog records in January through May of 2017, 2019 and 2023. Require the same 181 by 181 grid as the earlier Woodland study and use its central 66 by 100 pixels. Exclude fill, dilated cloud, cirrus, cloud, shadow and snow. Require 65 percent usable on this footprint. Repeat with a two-pixel cloud buffer.

Keep the delivered water flag separate from visible reflectance. For the secondary diagnostic acquire green, shortwave infrared and saturation flags only for scenes passing the first mask. Use physical reflectances between zero and one with positive sum, no saturation. Water means green greater than shortwave infrared. Report disagreement, retained area, sensor, acquisition UTC and measured stage support. No supervised threshold.

No performance claims in this check. Freeze candidates, footprints, source masks and metrics for geometry in a subsequent record before comparison. Do not use scenes without current gauge support to estimate a height.

## Measured

Report all accepted and missing dates, never fill clouds as dry ground. To proceed with a transferred mechanism require at least two stage-supported winters and eight usable images. Hydro-flattened channel and seasonality remain explicit controls.

## Results

Four of ten opportunities in 2017, four of nine in 2019 and twelve of nineteen in 2023 passed the clarity requirement. They yield 130,247 clear pixel observations.

On common support the spectral and delivered flags disagree at 3,965 of 129,433 pixels. A two-pixel exclusion beside cloud and image edges leaves 3,634 disagreements among 126,818 pixels.

## Physics

A second view of the flood margin is available. Agreement between measurements from the same instrument cannot guarantee correct water classification.

## Prediction

Clouds reduce the sample. These images describe visible surface water near measured stages.

## Decision

Use both masks and retain all 20 dates, including the low-water cases.

## Limitations

These are later sensors and years in a separate floodway. They support independent optical comparisons rather than a forecast claim. Nearby levees, bridges and water controls may not represent conditions at New Hope.

The central 66 by 100 image footprint includes land outside the open floodway. Clear ground can dominate pooled accuracy.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:45:15.967371+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-visibility-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-visibility-20261230.json)
