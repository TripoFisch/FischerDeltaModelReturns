# What caused a 5,937 µS/cm step when replaying a Port Chicago tide?

2026-12-29 · a175fc13f535c891673f08b5001414119d88f102

A 2018 historical echo at Port Chicago introduced a very large change in one quarter hour. Was the historical input an isolated pulse with immediate recovery, and does reducing the influence of such points change the score?

Inspect only historical samples contributing to the 360-hour repeated waveform on the 13 registered clocks and their earlier pseudo-launches. Mark a reading when both adjacent quarters are valid, their difference is within the larger of 5 µS/cm and 3% of their mean and the middle reading differs from their midpoint by more than six such tolerances and six times the median absolute change in the previous week at launch. Also report cases where a large wave correction is not explained by this test. Archive timestamp, normalized jump and nearby support at each ten largest events, with no raw station series.

Keep the original measured targets and controls unchanged. For the earlier trace only, compare linear interpolation at suspected points, shrinking the excess to the threshold, and zero weight for that station's entire echo if any influential pulse is marked. Also try the interpolation followed by the triangular three-hour correction. Keep the time-corrected forecast and prior agreement fraction fixed. Recheck both historical schedules and the usual matched QUAL support on the original schedule. A flagged reading may reflect a real pulse. This is a robustness test and cannot certify gauge failure.

Keep days 1–5 and total scores on dense support with at least 80% observations per period. Aggregate station RMS in µS/cm, report the historical time of the largest correction and retain adverse cases.

Require lower peak step and no regional or Port Chicago mean increase on both schedules before considering a new screen. Do not alter original measurements, raw archives, scoring masks or operational forecasts.

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

This is a follow-up after seeing the initial experiment. Use the exact [open station inputs](../bay_tide_memory_20261229/inputs.json) and the [first results](results.txt) from this study.
