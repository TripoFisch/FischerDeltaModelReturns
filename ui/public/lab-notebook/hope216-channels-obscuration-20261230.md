# Did quality screening erase the visible channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-obscuration-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Low-flow channel samples were frequently too dark to classify. The visible remainder often had a strong vegetation signal.

## Question

Are narrow-channel misses concentrated on shadowed or rejected pixels, or do the valid observations disagree with the channel width?

## Method

Separate the mapped canal, a 20 m bank ring and the rest of the lower corridor. Keep separate no-data, saturated, dark, cloud shadow, vegetation, bare, water, unclassified, cloud, cirrus and snow classes. Report the fraction of each zone accepted under the frozen optical convention and the identification bounds were every omitted pixel wet or every omitted pixel dry.

Compare green versus near infrared and shortwave infrared on these same zones. Test bare and vegetation fractions, median reflectance and class disagreement. For sensitivity only restore SCL dark pixels and unclassified pixels subject to adjacent clear context and positive valid spectra. Never restore cloud shadow, clouds, bad data, cirrus or snow. Repeat with the earlier widths and nominal connected shoreline.

Read a vegetation-sensitive red band only on the selected earlier low cases, with identical grid and radiometry checks. Compute normalized difference of near infrared and red. Compare bank, channel and adjacent areas by median and proportion over 0.3 on the same clear support. Compare these observations with the occurrence of water on high stages. Do not infer a biological species or a blocked inlet.

## Measured

Require the remaining difference to persist after accounting for worst-case visibility and under both spectral tests before calling an optical omission insufficient to explain the discrepancy. Never treat a spectral alternative as direct depth or discharge. Use earlier images only for mechanism selection.

## Results

The earlier low-flow comparison omitted 806 of 1,148 mapped channel samples, including 559 dark and 239 unclassified. Among 342 clear samples, 290 had a vegetation index above 0.3 and the median was 0.602.

Even counting every unsupported channel sample as water left 292 more calls from the stage ribbon than the near infrared test and 291 more than the shortwave test.

Allowing neighboring dark or unclassified samples under the registered sensitivity raised width-ribbon disagreements from 647 to 1,024 with more observations. On broad flow dates 246 of 295 clear channel samples showed water.

## Physics

Vegetation or a shadowed bank can conceal a wetted cross section. The uncertainty is much greater during ordinary flow.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep unsupported samples separate from dry ground. Do not infer a blocked channel or a missing discharge from this optical classification.

## Limitations

A 20 m vegetation classification includes mixed pixels. A broad bank image can cover a narrow channel. Repeated surfaces are correlated and do not measure gauge failure.

Vegetation index is a surface response. It cannot measure foliage height, velocity, depth or a pump state. Sensitivity counts include extra samples.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:11:15.886794+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-obscuration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-obscuration-20261230.json)
