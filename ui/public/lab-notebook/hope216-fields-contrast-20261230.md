# Do neighboring cropped fields actually keep different water after the river falls?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-contrast-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The striking field boundary did not generalize consistently to other field divisions.

## Question

Do independently mapped field limits separate persistently different optical conditions more often than nearby parallel lines?

## Method

Examine all neighboring ten-metre classified samples crossing a 2020 agricultural boundary along a horizontal or vertical direction. Require both endpoints to be inside the established reach but outside the main canal corridor. Exclude the originally studied field pair in a separate check. Use equal orientation, spacing and common support. Compare with same-field pairs on lines displaced up to 50 m on either side. Avoid annual category switching by fixing geometry to the earliest available layout.

Compare fraction of pairs differing in visible water under the two indicators, the stronger cloud margin and before and after 2020. Separate ordinary, moderate and broad discharge. Add four-face and diagonal alternatives without selecting the stronger result. Require at least 50 clear pairs per date and include zero-difference dates when supported. Compare equal-day rates, pooled pairs and gains after removing the strongest date.

## Measured

Require a positive mean across both time groups and both sensors away from the selected fields before attributing general importance. Do not treat repeated nearby pixels as independent trials. Include fractional errors by role when evidence fails.

## Results

Away from the chosen fields the face-sharing layout supplied 62 possible pairs. The earlier group contributed 616 supported pairs over ten dates and no excess near-infrared contrast.

Across 670 later pairs on eleven dates the mean excess was about 2.86 percentage points. Removing the largest day left 0.32 points. The shortwave comparison fell from about 5.65 points to zero.

## Physics

Agricultural borders can affect water visibility on particular dates. These comparisons do not support the same effect at every mapped boundary.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Do not place barriers on every agricultural polygon. Compare storage within candidate units and retain tests away from the original pair.

## Limitations

Boundary adjacency is a spatial association. It can reflect crop contrast, ditches, canopy or management as well as actual ponding and cannot supply volume, timing or flow coefficients.

The number of geometrically matched controls is small and diagonal comparisons share some cells with face neighbors.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:44:56.690663+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-contrast-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-contrast-20261230.json)
