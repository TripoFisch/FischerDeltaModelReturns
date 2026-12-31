# Does counting both daily Delta forecasts change the verdict?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-halfday-20261231.html) · Forecast verification · 2026-12-31 · completed

Two daily forecast windows more than doubled the usable Delta comparisons. The two models stayed close on flow, split the marsh salt gauges and differed more on conductivity.

## Question

What happens to the DSM2 comparison when both daily forecasts count, as they do in the watershed observation report?

## Method

Use the numerical archive with the original 31 December 2026 00 UTC cutoff. Reproduce all 28,209 matched forecasts before accepting any comparison. Keep the contest variant, source identity, publication proof, units, timestamps, observation matching and measurement cutoffs unchanged. Restrict the direct comparison to measured Delta flow, conductivity and salinity. Both variants must carry the same Delta reference and publication time. Never use a different gauge, model or observation to fill a gap.

Group starts separately for each station, quantity and comparison. Keep the first matched forecast in each half of a UTC publication date and require at least one observed target on every lead day from one to fourteen. Select before checking completeness. Group the paired last reading separately. Recalculate the daily median of gauge root mean square errors, gauge wins and magnitudes on the common support. Retain a five-distinct-date minimum for signed error bands even when a date has two starts. Check every start for publication before observation and target, and check support counts independently for every station day.

The choice of sampling must not depend on which model wins. If the second set adds genuinely issued forecasts and passes the same provenance and completeness checks, use the twice-daily method for the continuing comparison. Keep the earlier daily evaluation and its original numbers archived. Describe changed signs and gauge results. Never treat multiple forecasts of the same observation as independent measurements.

## Measured

Forecast pairs, unique station times, issue dates and forecasts issued on the same date.

Median station error and number of gauges won, paired on identical measurements. Each quantity retains its physical unit.

## Results

The first audit stopped at an older JSON layout. The earlier station table had four values, with DSM2 error stored in the separate CSV. Three names had been expanded for display. Matching the station codes and providers recovered all 28,209 original comparisons, the published four-value results and the fifth value for all 420 station days.

Selecting the first matching forecast in each half of the UTC date gave 67,679 pairs from 24 public starts on 14 dates. All 27 locations had support for all 24 starts on every day for their tested quantities. Three locations measured two quantities. The samples overlap in time.

Day 14 median flow error was 57.007 m³/s for Sturgeon and 57.019 for DSM2. All five stations were marginally closer with Sturgeon. Salinity was 2.991 versus 3.004 PSU and each model won one gauge. Conductivity was 135.184 versus 133.626 µS/cm, with DSM2 closer at 16 of 23 gauges. Day 1 conductivity changed from a small median advantage for Sturgeon in the daily study to 49.876 versus 46.192 µS/cm in favor of DSM2.

The production candidate filtered the ledger by reach and forecast maturity. Its 17.77-second replay returned exactly the same bytes as the independent full contest audit after both were labeled with publication dates and times.

## Physics

No hydraulics changed in this comparison. The two variants start from the same Delta reference run. They can use different extra inputs. The test describes the overlapping Delta service and cannot establish a winner for the whole watershed.

## Prediction

We have more comparisons and a clearer conductivity deficit. The tiny flow differences are not evidence of a meaningful advantage given uncertainty in gauge measurements.

## Decision

Use the first eligible forecast per UTC half day for ongoing paired Delta scoring. Preserve the earlier daily sample for historical comparison. Keep volume, salt and conductivity results separate.

## Limitations

Repeated measurement times and overlapping forecasts reduce effective sample size. This is a comparison of the two archived Delta variants, with Sturgeon using the DSM2 reference to start. It does not isolate all boundary differences or report current-version skill.

## Reproduction

Use README.md with the original retained numerical snapshot and both independent commands. Review coverage by station and lead day in audit.csv.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Use the first eligible forecast per UTC half day for ongoing paired Delta scoring. Preserve the earlier daily sample for historical comparison. Keep volume, salt and conductivity results separate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-halfday-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-halfday-20261231.json)
