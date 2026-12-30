# Does radar detect open water when the clouds clear?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-backscatter-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A second instrument detects much of the water and also exposes a large false-wet error on a drier day.

## Question

Can an all-weather instrument identify Woodland water on separate winters before it is used on the cloudiest flood peaks?

## Method

Keep descending relative orbit 42, the only selected track with at least two distinct qualifying training dates available for every held-out winter. The ascending path lacks support. Use coincident optical scenes within 24 hours, no more than 10 cm observed stage change apart. Preserve the exact labels and screening from the optical register. Use a conservative subset with both optical labels agreeing and the cloud buffer, then repeat against all clear delivered QA flags.

Retrieve only public VV and VH gamma-naught backscatter windows over the same 66 by 100 footprint. Confirm 10 m grid and unit support. Use nearest native 10 m centres, aggregate by the median of valid values in each 30 m footprint. Require at least five of nine valid samples and no fill or nonpositive value. Compare radar responses on the original power scale, transformed to decibels only when linear power is supported.

Use other winters only. On each eligible training date take the midpoint between median open-water and dry return. Apply the median of those midpoints. Require at least two dates with 30 observed pixels per class and consistently darker water. Test VV first, VH separately, and their joint average in decibels. Do not use stage as a label. Compare with a static NHD water mask.

## Measured

Report false wet, misses and balanced accuracy by overpass. Before using any radar-derived mask outside the checked dates require the primary method to reach 70 percent balanced accuracy on every unanimous subset and beat the static water mask on at least three dates, including the highest paired stage. Report all clear QA outcomes, label discord and footprint support. No threshold search on a held-out date.

## Results

The five radar scenes covered all 59,400 ten-metre samples with two polarizations. The registered half-cell shift was five metres east and five metres south.

Training on other winters, the primary VV return reached balanced accuracy 0.790 to 0.920 against the buffered, agreeing optical labels. Against the delivered water flag alone the range was 0.764 to 0.918.

The primary test beat the static map on three of five comparisons, including the highest stage. The log transform on VV improved four of five. Raw VH did not qualify. On 13 May 2017 the primary rule found 1,822 false wet pixels against 204 for the map, with 1,834 and 228 total mistakes respectively.

## Physics

Radar supplies independent backscatter physics. The conversion to a water mask still depends on the training labels and some dry surfaces can be dark.

## Prediction

A five-day comparison selected on timing and stage cannot provide an all-weather error bar.

## Decision

Keep radar as a cross-check only. Do not replace clouded or missing observations with this classification.

## Limitations

This independent sensor shares the same ground. Vegetation, double bounce, scan geometry and surface roughness can change the sign. Even a passing radar check establishes a proxy for inundation rather than measured volume or true flood depth.

Only descending orbit 42 is tested. The response can change with vegetation, wind, surface roughness and incidence angle.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:51:48.886636+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-backscatter-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-backscatter-20261230.json)
