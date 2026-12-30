# Do passive supply and pump lift transfer to the next picture?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-exchange-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Pressure dependence improved on repeating the preceding loss. No alternative beat both unchanged controls on both April dates.

## Question

Can a single pressure response, or inward exchange with a steady sink, improve both April pictures on the mapped terrain?

## Method

Use the earlier four broad overpasses, but fit each hindcast from the previous pair only. Preserve the two spatial training halves. Drive a storage solver with independent later BEN and daily rain and distinguish these hindcasts from forecasts. Test constant prior net, a fixed 300 cubic feet per second net engineering scale and repeating the prior gross removal after allowing for direct rain. Use the earlier 780 cubic feet per second scale as a cap on power-limited and quadratic pressure laws. Give a fixed gross sink equal to the smaller scale an inward bank, opening or raised-threshold response calibrated to the previous mean. The raised crest is the first level of each preceding pair. Flag unsatisfied supply targets explicitly. Do not adopt a per-date rate.

Use exact elapsed time, the mapped volume curve and rainfall over the fixed mapped area. During the next interval, add calendar-day precipitation in equal time fractions, removing it only once. Use midpoint BEN values between the interval extrema only for missing readings, repeating at each extreme. Keep the complete gauge and Daymet distinct. Additional local head offsets of 0.30 m in each direction challenge site transfer. For each parameter fit compare observed earlier changes with the simulated earlier change, including restrictions when the available forcing cannot achieve the requested value. Limit the sink to water present and report missing-time sensitivity and mass residuals.

Freeze all later storage predictions before scoring. Recompute published 300 cubic feet per second and previous-volume reference shoreline counts from the exact camera-area method. Report extra wet and missed wet separately, checking the other training half, alternative optical labels and measured clear support. Require lower mismatches on both April dates against both fixed and previous-interval controls with no deterioration in either error direction. Repeat nominal estimates at half the internal step and verify synthetic zero, empty and steady states. Keep all variants offline.

## Measured

Measure mass budgets, fit failures, stage shifts and shoreline errors on the two April intervals. Do not use the unsampled May airport days or earlier ambiguous partial images to score a law.

## Results

With airport rain the earlier net extrapolation missed 4,837 and 1,651 locations. A fixed reference missed 951 and 1,349. A pressure curve missed 1,235 and 1,374. The power rule missed 3,104 and 1,494.

The raised spill path missed 1,649 on the first April date. All three inward-flow rules with the smaller gross sink failed the earlier balance for both spatial halves ahead of 22 April. Retaining their boundary results exposes this failure.

The 320 trajectory cases closed within 0.000003 m³. An initial check expected three optical products on both targets. The archived second date had two. The scoring code now checks the actual support on each date and reproduces the original net and fixed controls.

## Physics

The external water level influences both pump lift and possible return flow. Fitting a scale on a straight storage path does not guarantee that the integrated model reproduces that path.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Keep all tested laws offline. Test whether fitting against the dynamic balance resolves the discrepancy.

## Limitations

Earlier scenes were explicitly opened as a development case and have informed these hypotheses. Later measured rain and river stage are retrospective inputs. The mapped surface, alternate image labels and folds do not establish comparable hydraulic exposure at an actual historical outlet.

Later rain and river levels are hindsight inputs. During gaps the assumed external levels are sensitivities only. The 780 ft³/s ceiling is an earlier engineering comparison.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:38:21.996386+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-exchange-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-exchange-20261230.json)
