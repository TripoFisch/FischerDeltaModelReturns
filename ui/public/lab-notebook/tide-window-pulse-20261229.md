# What caused a 5,937 µS/cm step when replaying a Port Chicago tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-window-pulse-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The largest replay step traced to two consecutive Port Chicago measurements. The neighboring values did not fit the isolated spike and immediate recovery rule.

## Question

A 2018 historical echo at Port Chicago introduced a very large change in one quarter hour. Was the historical input an isolated pulse with immediate recovery, and does reducing the influence of such points change the score?

## Method

Inspect only historical samples contributing to the 360-hour repeated waveform on the 13 registered clocks and their earlier pseudo-launches. Mark a reading when both adjacent quarters are valid, their difference is within the larger of 5 µS/cm and 3% of their mean and the middle reading differs from their midpoint by more than six such tolerances and six times the median absolute change in the previous week at launch. Also report cases where a large wave correction is not explained by this test. Archive timestamp, normalized jump and nearby support at each ten largest events, with no raw station series.

Keep the original measured targets and controls unchanged. For the earlier trace only, compare linear interpolation at suspected points, shrinking the excess to the threshold, and zero weight for that station's entire echo if any influential pulse is marked. Also try the interpolation followed by the triangular three-hour correction. Keep the time-corrected forecast and prior agreement fraction fixed. Recheck both historical schedules and the usual matched QUAL support on the original schedule. A flagged reading may reflect a real pulse. This is a robustness test and cannot certify gauge failure.

## Measured

Keep days 1–5 and total scores on dense support with at least 80% observations per period. Aggregate station RMS in µS/cm, report the historical time of the largest correction and retain adverse cases.

Require lower peak step and no regional or Port Chicago mean increase on both schedules before considering a new screen. Do not alter original measurements, raw archives, scoring masks or operational forecasts.

## Results

The pair occurred on August 28, 2018 at 17:30 and 17:45 UTC. Four neighbors were present. The screen flagged 79 readings across 37 of 450 original station starts and 50 across 26 of 433 shifted starts. The cause of this particular step remains unresolved.

Replacing, clipping or suppressing flagged inputs left the worst change in the extra correction at 5,937.31 µS/cm. Smoothing the correction cut it to 407.68. Flag-based repair changed older mean RMS from 286.10 to 286.09 and left recent error at 397.25. The initial check failed because truncating the forecast before centering changed the final 48 quarters. We centered over the original horizon, repeated the entire check and recovered every control.

## Physics

An isolated hardware fault and genuine movement of a salinity front require different evidence. These measurements alone cannot distinguish them. The underlying model remains unchanged.

## Prediction

Removing isolated spikes does not resolve the observed step.

## Decision

Do not mark this as a hardware failure or alter the archived data. A local profile or independent nearby observation is needed.

## Limitations

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

## Reproduction

Follow reproduce.md to check the public results against the evidence tables. Individual historical traces require the archived inputs. The offline replay reproduced all 48 listed evidence files byte for byte.

## Record history

- 2026-12-29 · Registered the comparison, cutoff, scope, methods and decision rule before evaluating the alternatives.
- 2026-12-29 · Do not mark this as a hardware failure or alter the archived data. A local profile or independent nearby observation is needed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-window-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-window-pulse-20261229.json)
