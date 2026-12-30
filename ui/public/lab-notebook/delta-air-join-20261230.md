# Does smoothing the first weather forecast help the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-join-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The initial air correction compared a reading at issue with a forecast one to three hours later. Comparing both at the same time reduced day-one error at every supported station on every date, from 3.231 to 2.938 °C overall. The same adjustment to wind failed at Rush Ranch.

## Question

Does gradually joining the last observation to central forecast air or wind improve the weather measured on day one?

## Method

Keep all seven issue clocks fixed. Remove the existing correction separately for air and for wind. Compare a shorter transition and a transition anchored to the forecast valid at issue.

Keep the original 24-hour taper. Interpolate the forecast between model hours 6 and 9 to obtain its value at issue, using hour 6 directly on November 19. Only forecasts issued earlier supply those values. Check them against the original single-point archives.

## Measured

Use the same station observations, time matching, air error and wind speed error by lead.

Use native three-hour forecast times strictly after issue. Score the median of valid observations within 30 minutes, with a 15-minute sensitivity. Require at least half the possible times per station and period. Give each station equal weight within its date and each date equal weight overall.

## Results

Removing the air correction altogether reduced first-day error from 3.231 to 2.449 °C. The result improved 12 of 24 station and date comparisons and worsened the other 12 by more than 5%. At Rush Ranch the mean error rose from 2.158 to 2.486 °C. Shortening the correction to six hours scored 2.628 °C overall on day one but also missed the station safeguard.

Using the forecast valid at issue improved all 24 supported first-day station and date comparisons across 189 matches. The seven daily forecast starts all improved. The 15-minute check agreed. Error dropped from 3.388 to 2.870 °C over the first six hours and from 3.124 to 2.909 °C over the rest of the first day.

Over the full 2,575 matched air temperatures, the gain was smaller, from 4.220 to 4.203 °C. Every central forecast was identical from hour 24 onward. On the 2,494 matches where a recent observation could be held the new error was 4.175 °C, compared with 4.192 °C for the previous correction and 6.757 °C for holding.

Removing the wind correction raised day-one error from 1.919 to 1.932 m/s. The shorter transition gave 1.915 m/s and the time-aligned alternative 1.890 m/s. The latter increased Rush Ranch day-one error from 1.288 to 1.364 m/s, a 5.9% loss above the allowed 5%. Full-period wind error was 2.456 m/s under the original correction and 2.453 m/s with aligned timing across 2,571 matches.

The archived weather at model hours 6 and 9 agreed in every case with the independent earlier extraction of the same forecasts. The correctly timed starting air was 0.63 to 0.77 °C warmer than the first target in six cases and 0.30 °C cooler in November's later issue.

## Physics

Matching clocks removes a false offset caused by the change in air temperature between issue and the first target. The measured wind response differed, so this experiment supports a timing change for the air input only.

## Prediction

The time-aligned air result survived removing any one start, improving the first day by at least 0.276 °C in those checks. Full-period error improved by about 0.4%. Wind did not satisfy the station-level limit.

## Decision

Advance the time-aligned air correction to a separate water test. Retain the existing wind treatment. Do not change operational settings from this weather comparison.

## Limitations

Conditions reconstructed from later archives cannot demonstrate issue-time operational availability.

The earlier comparison suggested this question. All forecasts use the same seven development dates. Rush Ranch qualified on only three starts. We checked native forecast times. A water calculation must also account for the gap between issue and the first native target.

No held weather reading in this replay had verified retrieval by issue. Archived runs establish weather timing but do not establish prospective water or operational skill.

## Reproduction

The common guide and the separate join protocol describe the independent air and wind calculations. The timing report recomputes decisions using the saved station receipts. A repeat run reproduced all four timing evidence files exactly.

## Record history

- 2026-12-30 · Registered a follow-up prompted by the earlier day-one comparison, before running the separate join alternatives.
- 2026-12-30 · Completed separate air and wind checks. Matching air at issue passed the historical station tests. No wind alternative passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-join-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-join-20261230.json)
