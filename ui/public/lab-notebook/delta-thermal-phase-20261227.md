# Can we remove the delay in the water temperature estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-phase-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

On 73 first-day site and issue pairs, starting at the last reading and adding the cycle change lowered error from 0.219 to 0.177 °C. The 25-hour mean missed by 0.270.

## Question

Does anchoring daily and tidal changes to the latest measurement help more than anchoring to yesterday’s mean?

## Method

Repeat the earlier seven-day fit with intercept, linear slope and M2 and 24-hour terms. Forecast the last measured temperature plus the change in the two oscillatory terms since that actual measurement. Do not forecast the fitted trend or apply a historical range limit. A water body cooling below yesterday’s range can still have a daily cycle.

## Measured

Compare with the exact runner 25-hour hold and last reading on all six temperature inputs. Select on a full first day across every daily issue from 19 November 12 UTC through the last complete 24-hour block before December 3 08. Also inspect 48, 72 and 120 hours cumulatively where available and the full first 332 hours.

## Results

On 73 first-day site and issue pairs, starting at the last reading and adding the cycle change lowered error from 0.219 to 0.177 °C. The 25-hour mean missed by 0.270.

Freeport lost 2% to the last reading. Over 332 hours the last reading won by 0.107 °C.

## Physics

Using the measured start removes the delay while preserving daily and lunar cycles.

## Prediction

The one-day result passed. It did not carry through the long forecast.

## Decision

Keep as a short-range research candidate only.

## Limitations

Only one historical event, with revised observations, overlapping starts and no matched competing forecast. Availability by issue time is unverified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep as a short-range research candidate only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-phase-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-phase-20261227.json)
