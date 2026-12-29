# Can a 72-hour tidal response travel to seven other USGS gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-transfer-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The forecast transferred to seven additional flow gauges, improving 36 of 37 eligible runs against the earlier three-day estimate.

## Question

The four studied stations may be unrepresentative. In a straight reach with little tidal energy a direct displacement may add noise.

## Method

Freeze the direct shift using the original fit or the paired level fallback, the literal shift with one sixteenth nonlinear correction when supported, its residual-only alternative, two clock bounds, three- and five-point smoothing, the pre-existing phase response and the raw discharge. Use registered axes as the primary. Use earlier measurements only. Recover the four earlier forecast hashes and test the seven additional locations without selecting winners by gauge.

## Measured

Keep the four development gauges separate. Test the other seven registered USGS locations using case timestamps, seven prior days of simulated water and the same 2026 analog archive. No changes in sign, no dropping distant stations from the main result, no fitting on the scored fortnight. Require at least 80% same readings in each window. Show whole, both weeks and last day, gains relative to raw water, 72-hour model and holding, counts of missed and false turns, behavior under outages, ±3% and ±15 minutes. Aim for lower mean and median error without any >5% single-site weekly or whole-window regression or increased event counts. Report physical and point diagnostics separately. Keep the 12 earlier transfer controls distinct.

## Results

Mean error fell from 173.49 unadjusted and 95.20 with the three-day response to 79.66 after direct phase displacement and the one-sixteenth nonlinear addition. Median paired change against the stronger estimate was −17.88%. It beat holding in 37 of 37. Five other possible starts had no observations.

At Dutch Slough the changes were 59.08, 30.66 and 22.58. At Jersey Point they were 767.95, 370.37 and 296.79. At Byron they were 57.93, 55.42 and 54.53. The twelve earlier four-site and eighteen additional three-day comparisons were kept separate. The latter improved from 91.61 to 77.69, winning 17 of 18.

The last day improved from 96.87 to 83.29 against the three-day comparison. Two separate weeks at Byron lost 5.87% and 5.66% relative to raw water. In the first week of the October 18 run it also lost 5.92% against the earlier correction.

## Physics

The response can move across stations without new site-specific coefficients. It still relies on local instrument history and the historical hydraulic run.

## Prediction

Strong regional improvement coexists with two adverse raw-water weeks. A large current at Jersey Point has considerable leverage on the mean.

## Decision

Keep the correction in research. Retain the station results to drive a separate Old River investigation.

## Limitations

A transfer site was excluded from the first four-site hydraulic readout study. Some of its records appeared in earlier station-only work. Results are means of paired site-start RMSE in m³/s. The recorded discharge sign is unchanged. A gain at a point does not move water in the model. No equivalent issued DSM2 hydrograph was used.

The transfer concerns hydraulic readout stability at other sites. Incoming observations from these stations were already used for station-only experiments. Original water, geometry and clocks were generated with historical inputs. There is no claim of a held-out issue date, external forecast comparison, or production activation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-transfer-20261229.json)
