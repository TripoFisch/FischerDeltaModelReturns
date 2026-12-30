# Do alternative optical labels support the same area comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-labels-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The geometric improvement over nine samples changed sign under another water indicator on 6 April.

## Question

Does changing just the independent observed water indicator change the verdict about a more faithful projected footprint?

## Method

Use the preserved two April Landsat scenes, with the archived cloud layer water flag on both and the already-opened green-minus-shortwave classification on 6 April only. Use the earlier clear and two-pixel margin masks, pair and triple agreement, earlier dry controls and exact calibration and projections. Do not retrieve new images, interpolate or replace labels. The known cloud class and the other channels refer to the same images and cannot count as independent acquisition dates.

Reproduce earlier mapped scores. Keep the same projected fractions for every label. On common support compare the original nine-point, symmetric, single-owner and projected-area decisions. Retain exact binary and fractional gains. On disagreeing samples bound candidate versus reference gains by allowing either binary label and putting each disputed pixel in its adversarial state. Keep agreement-only results separate.

Require both April dates at both hydraulic rates to improve under each observed label without additional dry-ground errors or missed water. A robust sign must remain positive even under disagreement bounds. Separate coverage from a transfer claim. No additional May sensor was supplied.

## Measured

Report missing evidence, absolute gains and losses, the number of disagreements and possible sign reversals. Never declare a label wrong solely because the model missed it.

## Results

On common clear support with fixed loss, the standard flag saved eight mistakes and the second flag lost two. Under all assignments of disputed labels this difference ranges from six added errors to twelve saved.

Using the prior-loss proxy on the same day, the two flags gave twelve and eight fewer errors. Either label on contested pairs still leaves at least eight fewer. On 22 April the fixed-loss pair ranges from five mistakes added to seven saved.

Of twelve support, rate and date combinations, five guarantee fewer binary mistakes under every disputed assignment and ten guarantee lower squared error. Both indicators share a camera. There is no alternate May flag in this study.

## Physics

The uncertainty due to label disagreement can exceed a small geometric gain. The alternate flag does not independently measure water depth.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep the conservative geometric check for research. Reject a general accuracy claim and retain each observed label separately.

## Limitations

The instruments share scene conditions. Even common labels can be wrong, and an uncertain pixel can cover a real mixed land-water edge.

Repeated masks and classification rules overlap heavily. The bounds assume every pixel on which all labels agree is correct.

## Reproduction

Use the New Hope survey, terrain and historical event inputs documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_rebank_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:19:48.531945+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:30:32.234689+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-rebank-labels-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-rebank-labels-20261230.json)
