# Does a recent crest predict how much of the shelf stays wet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-antecedent-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Allowing a slow rise and fast fall gave a small aggregate improvement that did not survive the two sides of the crossing and the full set of controls.

## Question

Can antecedent river levels and finite fill time improve the fraction estimate beyond the contemporaneous stage measured on newly aligned historical dates?

## Method

Use one new CDEC window per eligible optical date ending at local midnight between the third prior day and the observation date. Keep the original date readings in the established archive. Only January through May 1998, 2006, 2011, 2015, 2016, 2017, 2018 and 2019 are supported, with no before-January spillover. Only event sensor 1 is needed. Do not request additional dates if unable to cover a complete period. The separate later test seasons stay unopened.

Read blank-flag stage values preceding the image. Require both bracketing station values at image time and no greater than 30 minutes between successive measurements over the three days. Use each actual elapsed time. Reproduce the earlier one- and two-day linear reservoir proxies, immediate filling with slower drainage, slow filling with immediate drainage, and the observed upper level of the three-day window. Add travel-time delays of 6 and 12 hours at observed levels and include the absolute change as a direction check. No outgoing or incoming flow is asserted.

Use the previous support masks and other-winter monotone fraction calculations with each driver substituted separately. Compare with instantaneous stage on exactly paired support. Evaluate the alternate clock over the same data windows. Estimate error in fraction wet on either side and in total with primary and spectral flags, the moderate-flow dates, and dates with substantial filling or drainage.

## Measured

Require at least four moderate-flow cases, a lower mean absolute fraction error for both observation rules, a gain surviving omission of the largest favourable date, and no loss on either side or the alternate time interpretation. If no candidate qualifies retain instantaneous height.

## Results

On 36 matched primary dates, current stage missed the wet fraction by 4.40 percentage points, compared with 4.28 for slower filling and 7.57 for recent peak stage.

The corresponding alternate comparison on 30 dates was approximately 5.10, 4.85 and 7.35 points.

No lag or response curve passed the combined clock, side, moderate and pooled requirements.

## Physics

Rain, local inflow or drainage operations can produce hysteresis without the same response time on opposite sides.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Keep contemporaneous stage for the placement test. Seek actual storage histories and gate records before assuming a rate.

## Limitations

Computed driver histories are responses to a gauge. They cannot identify whether isolated fields were pumped, flooded by design or slowly draining. Future forecasts could not use the interpreted image-time stage in this comparison.

Seventy-two hours of station history do not identify a storage law. Missing windows remain excluded.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:36:09.087514+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-antecedent-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-antecedent-20261230.json)
