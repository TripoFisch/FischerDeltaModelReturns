# Does a downstream control level explain the weak discharge relationship?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-backwater-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Nearly equal observed levels can carry quite different flows. Allowing a downstream control improved averages but failed robustness checks.

## Question

Can a finite downstream water level or a measured monotone stage-discharge relation provide the missing head for the low channel?

## Method

Retain the earlier matched reference and the same observations. First assume a single unknown tailwater level below all training stages. Multiply the plug and five-thirds section conveyances by the square root of positive head above it. Absorb fixed length into the fitted multiplier. Use the least-squares log residual after fitting a geometric mean scale. Search from one training stage span below the lowest bed or lower, to just below minimum training level. Fit the tailwater entirely on earlier measurements. Require positive discharge, unique inversion and residual checks.

The second alternative uses weighted monotone estimates of stage against log flow and the same earlier integrated shape. This relaxes the single downstream head assumption. Also test a monotone direct estimate of log area and log width for context only. Report all support clamping and leave every discharge-only comparison on identical later visits. Compare conditional estimates supplied with each measured stage separately.

For earlier surveys, quantify the change in discharge at nearly equal observed levels, and the range of stage at similar discharge. Use three centimetres or a ten percent log-ratio window respectively. Avoid calling an unexplained offset a gate operation.

## Measured

Keep the earlier three performance checks against the reference, both near-gauge and all known offsets. Require gains to survive removal of the most favorable day. Record quality limitations, stage inversion residual and the strength of the observed head variation.

## Results

Fourteen earlier near-gauge pairs within 3 cm of the same level differed by up to a factor of 2.25 in flow. In 22 pairs within 10 percent in flow, levels differed by up to 0.485 m.

The controlled Manning alternative reduced near-gauge width error from 3.705 to 3.454 m and area error from 21.862 to 19.292 square metres. Log speed root mean square error fell from 0.551 to 0.392. The gain did not survive all single-visit checks.

Two monotone alternatives reduced width error to 3.537 and 3.214 m. Seven later near-gauge visits lay outside the earlier flow support.

## Physics

Water level downstream can alter energy slope without changing the channel shape. Similar observations can also reflect a moved section or different measurement quality.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Do not assign a gate state or extrapolate a fitted plateau. Retain downstream levels and survey position as observations needed to distinguish these explanations.

## Limitations

The estimated level is a diagnostic of head variability and cannot identify an operated gate without contemporaneous measured stage downstream. Estimates can be sensitive to the last surveyed low flow.

Flow and stage pairs are not independent hydraulic experiments. Shared visits and sparse support limit the interpretation of pair counts.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:05:59.428362+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-backwater-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-backwater-20261230.json)
