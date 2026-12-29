# Can drag supply the missing part of tidal shear while preserving the fitted tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-remainder-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Keeping the tide and adding only the missing drag response improved velocity forecasts on both coasts. It still produced extra false alarms on the USGS records.

## Question

Both types of lagged drag lost accuracy when they replaced the tidal shear. Is there still useful motion at other frequencies?

## Method

Start with the seven-frequency layer fit. Calculate the half-hour, two-hour, distance and split-direction stress signals on the fitted mean during training and prediction. Remove their fitted constant and seven tidal frequencies using only earlier data. Fit the remaining shear on the remaining stress, retaining all the original frequencies. Compare time pair, distance alone, split direction alone and all together. Check orthogonality and leave the unobserved future means out of the features.

## Measured

Retain paired metrics by site and issue, day 14, opposition hits, false alarms, missed turns, 90-minute penalized timing both ways and held last readings where available. Check the mean to 1e-12 m/s, causal input and earlier controls. Require lower root mean square error across both archives, better detection without more false alarms, no worse penalized timing either way, no site regression above 5% and independent confirmation before promotion. Use issue month blocks within USGS. Treat the sparse NOAA dates as descriptive only.

## Results

The two elapsed-time terms reduced USGS error from 0.136536 to 0.135708 m/s, improving 24 of 27 station periods. Day 14 went from 0.144835 to 0.144290. Opposing samples found rose from 269 to 308 but false calls rose from 633 to 658. Penalized flood and ebb times each improved slightly.

The same rule improved all four NOAA periods from a mean of 0.145473 to 0.144395 m/s. It found 297 opposite samples versus 263 with three fewer false calls. On the Hudson alone false calls rose from 68 to 102.

The combined time and direction fit reached 0.135635 and 0.144143 m/s and increased false calls on both archives. The fitted tidal components of the residual design were below 8e-15. The layer means matched to within 2e-16 m/s.

## Physics

There is repeatable structure outside the seven strongest fitted periodic terms. The association with a drag response is not proof of friction as its cause.

## Prediction

The time response beat persistence at all 30 comparable issues, yet the extra false calls fail the acceptance test.

## Decision

Keep the time response as a research comparison. Test whether independent support for shear can separate the extra true reversals from false ones.

## Limitations

The initial combined matrix failed its rank assertion. The undivided distance term was exactly the sum of the two directional terms. Removing that redundant column preserves the planned span.

Add the same 27 eligible 2021–22 USGS site-months as the previous seven-frequency forecast study to the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All 31 target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-remainder-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-remainder-20261229.json)
