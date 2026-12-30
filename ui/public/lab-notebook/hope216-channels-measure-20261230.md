# Can a wider water map win just by covering more ground?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-measure-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing the water indicator changes thousands of sample labels even on apparently clear views.

## Question

Will a candidate still look better when both false wet and missed wet errors are normalized by their actual opportunities?

## Method

Use the native 10 m Sentinel-2 B03 and B08 contrast as primary water indicator. Compare B03 against the matching 20 m B11 value, and the delivered 20 m SCL water category as distinct optical checks. Keep only SCL vegetation, bare ground and water codes, valid measured reflectance from zero to one, positive denominators and at least 65 percent local support across the full 10 m footprint. Report the delivered coarse class as a 20 m label, even when repeated. Also require agreement between all three tests away from a one-cell cloud margin for a conservative sensitivity.

On common support, report the count of clear pixels, wet observations, false wet, missed wet, precision, false wet divided by observed dry, misses divided by actual water, intersection over union and balanced accuracy. Undefined denominators stay missing. Compare supported observations by date and score pooled totals without averaging ratios over sparse observations. Repeat at the footprint of a 30 m sensor using a strict visible majority and complete nine-cell support, preserving geographic alignment.

Separate scores on the named bypass component from a corridor extending 100 m either side of the canal, its downstream portion and the first 100 m downstream. Also keep the original full image as a diagnostic. Include all selected dates meeting optical support without selecting by disagreement. No one bad gauge or cloudy date may be silently deleted.

## Measured

Require budget closure for all four confusion counts at fine and coarse scales and synthetic tests of zero, full and mixed pixels, common support and translational alignment. Report disagreement between optical labels before claiming a direction. Keep new labels completely out of model fitting.

## Results

Across 332,105 earlier reach observations, green above near infrared marked 145,411 as wet, green above shortwave infrared marked 156,082 and the scene classifier marked 155,020. The alternatives differed from the primary label 10,965 and 12,165 times.

The lower corridor had 7,883 paired samples. The three counts were 2,975, 3,199 and 2,745. The alternate indicators disagreed with the primary on 230 and 332 samples.

All 512 possible clear subsets of a three by three group passed the count and aggregation tests. Empty denominators remained undefined.

## Physics

A mixed pixel over a narrow channel can contain water, emergent vegetation and sediment. Different wavelengths and spatial footprints respond to different parts of that surface.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Report errors on both infrared tests with a common visibility mask. Retain the delivered class and coarser footprint as sensitivity checks.

## Limitations

Missing water under vegetation is possible. A conservative agreement label selectively removes mixed pixels and cannot establish absence of water. A coarse reconstruction combines 10 m samples and is not a new Landsat image.

The three indicators are correlated. A repeated twenty-metre cell does not supply four independent measurements.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:08:34.460701+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-measure-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-measure-20261230.json)
