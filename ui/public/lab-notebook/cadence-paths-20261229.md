# Can we borrow a layer contrast from earlier tides that approached slack the same way?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-paths-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Borrowing shear from similar earlier tides improved 29 of 31 velocity forecasts. This also called too many opposing currents.

## Question

Current position in the tide might matter as much as elapsed time. Could similar histories recover what is missing without a drag equation?

## Method

For each forecast time, search the preceding 28 days of training for similar fitted mean velocities and one-hour motion. Measure Euclidean distance on signed speeds at now and one hour earlier. Also try a three-hour path in one-hour steps. Average the measured minus fitted half-shear of the nearest 1% and 5% of eligible earlier samples. Add only that residual to the fitted layer difference. Exclude the first full duration of each training path. Test both lengths and both fractions without site-specific adjustments.

## Measured

Retain paired metrics by site and issue, day 14, opposition hits, false alarms, missed turns, 90-minute penalized timing both ways and held last readings where available. Check the mean to 1e-12 m/s, causal input and earlier controls. Require lower root mean square error across both archives, better detection without more false alarms, no worse penalized timing either way, no site regression above 5% and independent confirmation before promotion. Use issue month blocks within USGS. Treat the sparse NOAA dates as descriptive only.

## Results

With three hours of path and the closest 1% of earlier samples, USGS error fell from 0.136536 to 0.135052 m/s, about 1.1%. The 13-month block interval for the change was −0.002003 to −0.001003 m/s. NOAA fell from 0.145473 to 0.142777, about 1.9%. Day 14 improved from 0.144835 to 0.143720 and from 0.141341 to 0.139338 respectively.

That choice improved 25 of 27 USGS issues and all four NOAA issues. It beat holding the last profile in all 30 matched comparisons. It found 403 USGS opposite samples versus 269 but raised 828 false calls versus 633. Missed flood and ebb turns combined rose from 31 to 36.

Taking the closest 5% over three hours reduced USGS false calls to 766 and hits to 368. Both one-hour alternatives improved mean velocity too. At Carquinez the three-hour 1% rule found 17 versus 9 with 75 versus 92 false calls. Roe Island gained 16 hits and 22 false alarms.

## Physics

Similar approaches to a turn carry information about the difference between the layers. The added contrast sometimes changes the sign of a near-zero prediction incorrectly.

## Prediction

The benefit for velocity transfers to another coast. All four alternatives missed the joint velocity and reversal requirement.

## Decision

Keep this candidate in research. Test error estimates from the dispersion of earlier matches before considering an operational change.

## Limitations

Nearest samples can belong to the same tide. The four alternatives use the same dates and are not independent replications. The test uses earlier measured profiles at each station.

Add the same 27 eligible 2021–22 USGS site-months as the previous seven-frequency forecast study to the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All 31 target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-paths-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-paths-20261229.json)
