# Will the two estimates of shear agree at stations outside the first study?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-sites-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The fixed two-layer correction lowered 14-day velocity error at all ten new stations. Flood timing worsened at Dillon Point, and most episodes of opposing flow remain undetected.

## Question

The earlier comparison improved most station periods. Does the fixed rule improve layer velocity and opposing flow at new Bay and East Coast locations?

## Method

Use the published spread.py unchanged. Forecast the mean with seven frequencies. Where residual drag and the median of the nearest 1% of three-hour paths agree on the sign of shear, retain the smaller magnitude. Otherwise use zero shear. Compare to the two-layer harmonic fit and holding the last complete issue profile. Preserve the alternative path, stress, median, cycle and two amplitude reductions as sensitivity tests. Freeze predictions with hashes before reading the target velocities. Separate the new locations on overlapping tides from the early Bay group on different dates and the Atlantic group.

## Measured

Use only up-looking, six-minute instruments with a recorded flood axis, at least six contiguous bins, good quality bin flags and monotonically decreasing depths. Remove the most surface-exposed bin. Require complete target clock bounds to one interval and 80% paired coverage in each fortnight. Retain every excluded station and reason, with no substitution. Report equal-issue velocity RMS error, day 14, 90-minute penalized flood and ebb timing, missed turns, opposing samples found and false calls at 2 cm/s. Check mean velocity to 1e−12 m/s. Require lower mean velocity and day 14 errors, no station loss above 5%, at least as many hits and no more false calls, no worse mean timing in either direction and no loss against a held profile on matched issues. Require gains on both coasts for general adoption. No setting may be chosen per site.

## Results

We sealed forecasts before downloading targets. Ten stations provided 33,602 paired timestamps. Point San Pablo failed the end-date rule. Grizzly Bay had too few depth bins and was analyzed separately. No replacement sites were added.

Mean root mean square error fell from 0.138303 to 0.137065 m/s, about 0.9%. Day 14 fell from 0.127263 to 0.126482. Holding the last reading gave 0.853901 m/s over the full period and lost at every site. The two estimates agreed on the column mean to within 2.3e−16 m/s.

The correction identified 257 of 802 opposing readings versus 234, with 450 false calls versus 490. One detection by each forecast reversed the layers. At Simmons Point the corrected estimate found eight instead of one but also raised 23 false calls instead of six.

Average timing including missed turns went from 18.82 to 19.11 minutes for flood and 14.67 to 14.69 for ebb. Dillon Point missed three floods instead of two and its flood score rose from 31.53 to 37.31 minutes. At the Raritan entrance the score improved from 26.28 to 24.48.

## Physics

The vertical correction adds information in multiple estuaries. Its effect on timing depends on where in the tidal cycle the correction acts.

## Prediction

The velocity improvement transferred to earlier Bay dates, five Delta-area stations and three Atlantic stations. The timing requirement failed.

## Decision

Keep the estimate for further comparison. Test a smooth reduction in the correction around slack.

## Limitations

The ten test stations share four launch dates. Five were exposed to much the same tide as the earlier Bay study. Instrument clocks, sampled depth and horizontal structure can all affect apparent shear.

Freeze the immediately preceding study at 419b6536. These instruments were selected from the NOAA inventory by geography and deployment span before downloading readings. Start the 28 days of fitting on 2013-07-31 for SFB1320, 1322, 1325, 1326, 1327 and 1330, on 2013-06-01 for SFB1312, 1315 and 1318, on 2019-08-16 for NYH1905 and 1924 and on 2019-06-27 for NYH1932, all at 00 UTC. Score the following 14 days at actual observation timestamps. Leave SFB1317, 1328, 1329, 1331, 1332 and NYH1920 for future studies. No new USGS data. This hindcast cannot establish when each agency reading became available. Shared tide dates reduce independence. No rival profile forecast is available on this grid.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-sites-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/current-transfer-sites-20261229.json)
