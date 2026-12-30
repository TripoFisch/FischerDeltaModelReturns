# Can weather or a monitored inlet change mimic a pump switch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-supply-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A past-only east-meter activity rule made a small gain overall that disappeared when missed observations were excluded.

## Question

Do actual changes in farm discharge survive a generous local-rain adjustment, and can a preceding activity transition help forecast the next measured discharge?

## Method

Use only the earlier Twitchell meter support and the archived eligible NOAA daily rain near the island. For an observed adjacent interval change treat the possible rain contribution as zero to the total measured over the district footprint, joined to the actual reading dates. Require complete coverage under shifts of minus one, zero and plus one calendar day. The primary sensitivity uses the same delivery fraction across both intervals. A deliberately generous alternative permits different fractions. Retain opposing changes in the two meters. Compare these timing results to the clock and measurement sensitivities of the precision study.

For an independent past-only comparison, estimate the next drainage by the last reading, persistence in the west plus a clipped trend in the east with no extrapolation on a stable east indicator, persistence in the west with the east reverting to its previous zero or nonzero state, and a one-half relaxation toward each component minimum over the previous four observations. Clip the east trend below at zero after an activity change and let it persist otherwise. Reversion holds the east rate from two readings ago only after such a change. Use elapsed time for rates and clip the extrapolated growth to one prior increment. Include a duration-weighted four-interval control and never use target rain or readings in a prediction. Use a seven-day nominal lead. Only evaluate the next interval with at least four consecutive past measurements, recording 5 to 9 day results separately. Require lower elapsed-time-weighted absolute error and absolute volume bias both overall and after missed-reading resets, across both warm and winter periods.

Perturb future readings to verify prediction isolation and report when a prior activity transition helps or hurts. Evaluate measured event changes and past-only prediction separately. Do not use these inferred farm activity responses at New Hope.

## Measured

Report interval counts, disagreement in sign, magnitude not directly attributable to contemporaneous rainfall, equal-support absolute error and volume bias. Any candidate needs separate event transfer.

## Results

Of 63 adjacent changes with complete shifted rain support, 40 exceeded the common-fraction adjustment. Thirty-five still exceeded separate direct-rain fractions. The independent volume perturbation reduced the latter count to 27.

On 62 targets the east trend reduced elapsed-time-weighted mean absolute error from 0.08485 to 0.08383 m³/s. Cumulative volume error fell in magnitude from 268,631 to 16,889 m³. Reversion, relaxation and the four-reading average all had higher absolute rate error.

On 51 targets after regular-interval restarts, the east trend missed by 0.08392 m³/s against 0.08077 for persistence. No candidate passed the regularity, season and bias checks. Altering future measurements left issued estimates unchanged in the isolation test.

## Physics

Individual component persistence sometimes makes the total look stable. Direct rain cannot represent delayed runoff, irrigation or ditch storage.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Retain persistence as the benchmark. Never substitute routine agricultural activity for a local flood response.

## Limitations

This experiment lacks outlet stages, electricity records, direct irrigation measurements and delayed rainfall pathways. The modern district area is a scale only. A meter reading with nonzero volume tells neither duty cycle nor operating state at the endpoint.

The actual time of reporting is unknown. The seven-day nominal estimates use recorded elapsed times only for scoring. The modern district area and offsite gauge are approximations.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:42:48.745610+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-supply-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-supply-20261230.json)
