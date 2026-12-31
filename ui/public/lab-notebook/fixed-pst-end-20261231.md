# Does the Delta carrier end at the correct Pacific midnight?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fixed-pst-end-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Delta and ocean forecast files stopped at 08:00 Pacific Standard Time instead of midnight. Fixing the UTC sign and keeping the final interpolation sample covers all 14 days in this calendar test.

## Question

When should the Delta and sea records end so that every advertised forecast time has supporting water data?

## Method

Use a fixed UTC offset of minus eight hours throughout the year, matching the DSM2 file clock. Compare the published date arithmetic with independent civil calendar dates at all 96 quarter-hour origins on both daylight-saving transition dates, New Year’s Eve and a leap day.

Run the actual DSS file utility against synthetic flows. Write numbered samples across each fixed midnight. Use independently formatted calendar labels to read the expected values back. Then check the utility’s readings immediately before, at and immediately after midnight.

Test the 06:20 and 18:20 UTC schedules and seven other start times. At each, distinguish the latest quarter-hour model time from creation delays of zero, 30, 90 and 180 minutes. Keep every time through model day 14. Require the last hourly field needed for interpolation, even if the final public target falls between hours.

## Measured

UTC end time, last supported hourly and quarter-hour samples, number of covered forecast endpoints and DSS clock alignment. A right-open record includes the first timestamp and excludes the end timestamp.

The published model horizon ends 14 days from its own input clock. Only forecasts issued before both the target and its matched observation qualify for prospective scoring. A late publication cannot claim a longer lead time by counting earlier computed hours.

## Results

The original equation ended on 16:00 UTC in all 384 cases. Its own test repeated the sign mistake. At the four dates, 12 simulated starts lacked an hourly sample bracketing the last forecast time. A sign change alone would shift those 12 failures to 07:15, 07:30 and 07:45 UTC starts.

Choosing the last required hourly sample first and the following fixed Pacific midnight second covered all 384 starts. Eight actual DSS midnight crossings read back the expected points with the preceding date and the label 2400. The checks included 24 three-sample windows spanning midnight.

At both ordinary scheduled launches the corrected archive ends eight hours earlier while retaining all 14 public days. Some other start times need more records. For example, a 07:15 UTC final target requires the 08:00 field, which an archive ending at 08:00 would exclude. The next fixed Pacific midnight supplies the full day in that case.

All 144 simulated publication-delay windows retained a bracket for the advertised endpoint. Moving the target to 14 days after creation instead of respecting the model clock would demand unavailable data in 12 cases. The scoring, forecast, Delta, ocean and coverage checks passed together in 195 tests, including delayed release and observation eligibility.

## Physics

The discrete network and hourly meshes have a common final sample for the tested horizons. The fixed-standard-time convention matches the DSM2 clock.

## Prediction

No gauge skill is claimed. Existing receipt and actual elapsed lead-time rules remain in force.

## Decision

Retain the corrected UTC sign and final-hour coverage rule together for new forecasts. Preserve previous issues exactly as published.

## Limitations

This calendar check uses a real file utility with known synthetic values. It cannot establish that a source supplied valid forcing throughout the interval, or prove any improvement against measured water.

An actual issue can have missing or stale input. File extent alone cannot fix those cases. A longer internal model record does not extend the advertised forecast, and a delayed release still has less than 14 full days of prospective lead.

## Reproduction

Run clock.py with the installed DSM2 dsstool executable and a private writable scratch directory. The clock.json report lists every scheduled example, the eight stored midnight dates and the tool fingerprint.

The first local DSS invocation lacked the packaged Intel runtime directory. The successful run used the library shipped beside the tool. Test collection initially required the existing forecast_origin.py helper from the repository.

## Record history

- 2026-12-31 · Registered at 2026-12-31T08:14:56+00:00.
- 2026-12-31 · Completed all calendar and DSS checks. The offset alone still missed the last interpolation bracket for three possible quarter-hour starts per day.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fixed-pst-end-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fixed-pst-end-20261231.json)
