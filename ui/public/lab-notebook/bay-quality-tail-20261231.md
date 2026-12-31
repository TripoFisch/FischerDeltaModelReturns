# Does freezing the last source hour misrepresent the next twelve days of Bay water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-quality-tail-20261231.html) · Forecast verification · 2026-12-31 · completed

Restoring daily and tidal swings improved Bay temperature and salt averages. A single rule still hurt upstream temperature and lost to the local salinity reading at China Camp.

## Question

Can the earlier, time-varying part of each issued forecast carry tides and heat past the end of its source?

## Method

At every mature San Francisco Bay forecast station with hourly water temperature or salinity, read the Bay extension boundary from that actual issue. Report the range of its submitted continuation and days 3–14 error. Require 26 consecutive, finite hourly predictions at or before the source cutoff. Use only those 26 issued values for alternatives. No new observations enter them. Compare at the same measured times beyond both that cutoff and day two.

Use a 25-hour mean, repeat a 24-hour local heating cycle, and repeat a 24.8412-hour lunar cycle using linear interpolation. Also test a separate 24-hour and 12.4206-hour harmonic fit with the mean, clipped to the source range as a bounded combined hypothesis. For all alternatives blend continuously from the endpoint over the first six hours with a linear ramp. Compare against the original issue, and against the last available thermometer or salt reading from the baseline frozen with that issue where present. Treat these replays separately from released scores.

Compare common RMSE at every gauge and lead day. Require a lower pooled RMSE and lower day 14 RMSE, no station worsening by more than 5%, and no increase in missed temperature windows or extra windows at China Camp. Recheck the first and second halves of the issues. A failed check bars automatic use. Keep salinity and temperature decisions independent and do not alter layer means, boundaries or public forecasts.

## Measured

Station and pooled RMSE, original tail range, dates, matched last-reading error and water-window mistakes.

## Results

All 336 complete station issues qualified. On days 3–14 just 90 of 288 temperature tracks and 32 of 48 salt tracks were exactly constant to 0.000001. Later corrections can move the field after the underlying source stops changing.

Over 13,628 temperatures the bounded daily and tidal fit reduced RMSE from 1.062 to 1.003 °C. China Camp improved from 2.112 to 1.538 °C, with 98 to 71 missed thermal windows and 522 to 327 extra ones. But Collinsville worsened from 0.553 to 0.749 °C and pooled day 14 went from 1.117 to 1.125 °C.

On 2,268 salinity pairs at both stations the same fit reduced error from 2.085 to 1.879 PSU, day 14 from 2.285 to 2.115. It improved both halves and both stations. The mean, solar replay and lunar replay also helped the full salinity sample, but less.

At China Camp, 1,043 forecasts had a recorded last-reading comparison. Temperature improved from 2.025 to 1.460 °C against holding at 1.547. Salt improved from 2.889 to 2.614 PSU but holding achieved 2.039. Pier 15 had no matching last-reading score in this sample.

## Physics

The water-quality extension begins with the final source column. The daily and tidal fit restores variability while limiting values to the same source range, but it cannot correct an erroneous salt supply.

## Prediction

Temperature failed the station and final-day gates. Salinity met the station criteria but two meters cannot establish a regional gain, and the holding comparison still exposes substantial error.

## Decision

Retain the bounded continuation as a salinity candidate. Test whether the local column and station history support a more selective approach before using it.

## Limitations

Station series are archived projections. Success here alone would not validate maps, subsurface layers or conservation of heat and salt.

Lead days use publication time. A new issue can forecast the same observation as an earlier one.

## Reproduction

Run python tools/validation/bay_quality_tail_20261231/tail.py STORE OUTPUT.json with the December 31 snapshot. Then run the unit tests in test_tail.py.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Recorded all four alternatives on all mature Bay water-quality forecast tracks before choosing any new trial.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-quality-tail-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-quality-tail-20261231.json)
