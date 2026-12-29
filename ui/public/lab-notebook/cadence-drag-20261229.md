# Can bed stress with a finite response time forecast a turn better than a tidal clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-drag-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Replacing tidal shear with delayed bed drag lost accuracy on both archives, even when it reduced the number of missed turns.

## Question

The layer contrast can still reflect the preceding tide at slack water. Can a delayed quadratic drag response predict this without looking at the future mean flow?

## Method

Keep the same seven-frequency predicted mean for every shear option. Regress earlier half-difference on a constant, current speed with sign, and exponentially delayed signed quadratic velocity. Compare 30 minutes, 120 minutes and the two together. Fit the coefficients on the earlier 28 days only. Give each term three response times to settle after a gap. For forecast initialization fill missing pre-issue means only with the fitted tide. Compare the seven-frequency layer forecast, the earlier nonlinear memory rule and holding the last complete profile at issue where available.

## Measured

Retain paired metrics by site and issue, day 14, opposition hits, false alarms, missed turns, 90-minute penalized timing both ways and held last readings where available. Check the mean to 1e-12 m/s, causal input and earlier controls. Require lower root mean square error across both archives, better detection without more false alarms, no worse penalized timing either way, no site regression above 5% and independent confirmation before promotion. Use issue month blocks within USGS. Treat the sparse NOAA dates as descriptive only.

## Results

With a half-hour decay, USGS mean velocity error rose from 0.136536 to 0.138084 m/s. Missed flood turns fell from 28 to 17 while correctly identified opposite readings fell from 269 to 123. The two-hour estimate found 156.

Combining the two time scales gave 0.137585 m/s on USGS and 0.147422 m/s on NOAA. Both were worse than the earlier tide at 0.136536 and 0.145473. The paired change on USGS was +0.001049 m/s, with a month resampling interval of +0.000753 to +0.001368.

The two-scale estimate still beat holding the last layer values in all 26 eligible USGS periods and all four NOAA periods. All six stress alternatives reproduced the common profile mean to the required tolerance.

## Physics

The two response times alone omit predictable shear unrelated to the instantaneous bulk tide.

## Prediction

That omission hurts velocity forecasts. Fewer missed turns can coexist with weaker detection of opposing currents.

## Decision

Reject the replacement. Test stress on top of the tidal estimate.

## Limitations

The response is fitted to earlier profiles. Its coefficients do not measure the local bed roughness.

Add the same 27 eligible 2021–22 USGS site-months as the previous seven-frequency forecast study to the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All 31 target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-drag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-drag-20261229.json)
