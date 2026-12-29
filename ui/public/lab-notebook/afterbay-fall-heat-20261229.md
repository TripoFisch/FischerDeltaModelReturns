# Does the method improve thermal exposure and persistence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-heat-20261229.html) · Feather reservoir seasonal transfer · 2026-12-29 · completed

The two-pool adjustment reduced misses in two later seasons but increased some false calls.

## Question

Do improvements in temperature also lower the chance of missing warm or cold weeks?

## Method

On days one to fourteen and each of the two fully future weeks compare outside-temperature counts at the established 9–24 and 11.9–21.9°C limits, with misses, false calls, episode duration and independent date totals. Repeat after ±0.3°C measurement shifts. Keep weekly duration and first excursion separate from daily temperature and report missing support.

## Measured

Require lower overall and day-14 temperature error at FTA and the three lower Feather stations in every year against the pulse forecast. No damage over 0.05°C at a station, aggregate regression, additional daily misses or new false alarms in the established indicator windows. Use timing, trajectory and block stress checks. Report sparse support. This historical replay cannot by itself justify production.

## Results

For daily means outside 11.9–21.9°C, misses changed from 79 to 79, 51 to 47 and 91 to 89. False calls changed from 163 to 165, 60 to 62 and 69 to 68.

In 2026 the second-week outside-day count error fell from 0.300 to 0.293 days on average in absolute value. The rate of incorrect weekly occurrence calls rose from 3.47% to 3.79%.

## Physics

A small shift in daily temperature can move an entire week across an exposure threshold. Duration and the presence of any event are different questions.

## Prediction

The daily and weekly comparisons do not justify changing thermal warnings.

## Decision

Keep the recorded thermal outcomes and reject an alert change.

## Limitations

Research-only extension from 39 spring and midsummer launches to the distinct August 1 through November 19 daily starts in 2023, 2024 and 2026. None of the earlier two-pool target dates overlap the new targets. Autumn water temperatures have been studied with other forecasters. Only the new branch measurements are fresh inputs. Use pre-existing weather and station archives, new bounded CDEC release data, no USGS or 2025 data. No forecast, public model or warning change.

These dates were studied on other thermal methods. Air forcing was issued historically. Exact availability at launch of all original field observations and subsequent revisions is unresolved. No operational or biological conclusion.

## Reproduction

Use python -B verify_final.py public and the exact archived inputs and data layout in reproduce.md for numerical reproduction.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-heat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-fall-heat-20261229.json)
