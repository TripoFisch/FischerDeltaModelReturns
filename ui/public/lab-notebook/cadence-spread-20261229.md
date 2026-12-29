# Can the spread of earlier layer readings protect against false countercurrents?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-spread-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

When two approaches agreed on the shear, velocity estimates improved at 30 of 31 starts. The forecasts detected more opposing currents and raised fewer false alarms overall.

## Question

The three-hour paths forecast velocity well, yet they generated more false alarms. How much is due to borrowing from a few unusual readings or from uncertain historical contrasts?

## Method

Keep the previous three-hour 1% search with 28 days of training. Compare the original mean correction with its median. Try a correction using the nearest representative of each 12.42-hour tidal cycle with equal weight to each represented cycle. Separately shrink the corrected shear toward zero by one quarter and one half of the interquartile range of matched residuals, symmetrically in both directions. Retain one comparison using only agreement between the median and the two-time residual stress, taking the smaller magnitude or zero when signs conflict. Reuse exactly the original turn and opposition rules and verify the earlier forecasts. No revised detection threshold.

## Measured

Retain paired metrics by site and issue, day 14, opposition hits, false alarms, missed turns, 90-minute penalized timing both ways and held last readings where available. Check the mean to 1e-12 m/s, causal input and earlier controls. Require lower root mean square error across both archives, better detection without more false alarms, no worse penalized timing either way, no site regression above 5% and independent confirmation before promotion. Use issue month blocks within USGS. Treat the sparse NOAA dates as descriptive only.

## Results

The comparison keeps the smaller shear where the path median and the delayed drag correction agree on direction. USGS mean error fell from 0.136536 to 0.135652 m/s. The interval for the paired change was −0.001228 to −0.000541 m/s. NOAA fell from 0.145473 to 0.143864. Both archives improved on day 14. The sole regression was Bay Point in January 2022, from 0.178318 to 0.179366 m/s.

USGS detections rose from 269 to 287 of 1,199 and false calls fell from 633 to 571. NOAA detections rose from 263 to 284 of 623 and false calls fell from 357 to 277. The Hudson site alone had 15 more false alarms. Bay Point lost four true detections. Holding the last observation lost all 30 eligible comparisons.

USGS penalized flood timing improved from 23.81 to 23.61 minutes. Ebb increased from 17.206 to 17.222 minutes, less than one second and well below the reading interval. NOAA flood and ebb improved from 20.76 and 14.61 to 19.86 and 13.05 minutes.

Using the median alone or one vote per cycle still produced over 830 USGS false calls. The half-spread reduction gave just 487 but lost detections on NOAA. None passed every condition.

## Physics

Two different calculations on the same history can temper an overconfident shear magnitude. They share the fitted mean, so their errors are correlated.

## Prediction

The joint rule improves the detection tradeoff in aggregate. Most USGS opposed samples are still missed. The predeclared no-worse timing test fails by a very small margin and independent verification remains outstanding.

## Decision

Retain this specific rule for independent testing. No operational change.

## Limitations

Near-zero velocities make the choice of sign sensitive to measurement noise. A one-second difference is not evidence of a real change in timing. No competitor current profiles were available for these pairs.

Add the same 27 eligible 2021–22 USGS site-months as the previous seven-frequency forecast study to the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All 31 target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-spread-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-spread-20261229.json)
