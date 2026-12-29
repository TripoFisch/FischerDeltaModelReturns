# Can a physically smooth transition at slack keep the useful part of the two-estimate rule?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-slack-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using the historical shear scale to reduce the correction at slack recovered the missed flood and improved the ten-station averages. The five-site Delta group still lost one detection.

## Question

New-site velocity forecasts improved everywhere. The cost was an extra missed flood and slower flood timing at Dillon Point. Can a continuous velocity scale limit the influence of uncertain history near the turn?

## Method

Keep the same sealed profiles and common mean at the ten scored main instruments. Use changes confined to shear. Blend back to the seven-frequency solution near slack, weighting the agreed change by U²/(U²+S²) where S is the RMS vertical half-difference on the training interval. Separately test the opposite weighting as a control, and an uncertainty scale equal to the older column-mean residual RMS. Compare with a rule which limits the change to the earlier forecast shear magnitude rather than limiting it by mean speed. No site switch. Report archived results on every station.

## Measured

Use only up-looking, six-minute instruments with a recorded flood axis, at least six contiguous bins, good quality bin flags and monotonically decreasing depths. Remove the most surface-exposed bin. Require complete target clock bounds to one interval and 80% paired coverage in each fortnight. Retain every excluded station and reason, with no substitution. Report equal-issue velocity RMS error, day 14, 90-minute penalized flood and ebb timing, missed turns, opposing samples found and false calls at 2 cm/s. Check mean velocity to 1e−12 m/s. Require lower mean velocity and day 14 errors, no station loss above 5%, at least as many hits and no more false calls, no worse mean timing in either direction and no loss against a held profile on matched issues. Require gains on both coasts for general adoption. No setting may be chosen per site. Also test against the original joint estimate. These ten cases are now development data, so their results cannot independently promote a revision.

## Results

The smooth speed weight reduced mean velocity error from 0.138303 to 0.137241 m/s. It improved all ten starts and beat persistence at every one. Day 14 went from 0.127263 to 0.126544. It gave up some of the original agreement estimate’s gain.

The estimate found 238 versus 234 opposing samples with 471 versus 490 false calls. The earlier agreement method found 257 with 450 false calls. In the five-site Delta group the speed weight found 51 versus 52 and false calls fell by one.

Flood timing fell from 18.82 to 18.77 minutes and ebb from 14.672 to 14.667. At Dillon Point two floods were missed, returning to the tidal baseline count. The flood penalty remained higher at 32.66 versus 31.53 minutes.

Limiting by the mean flow fitting error improved flood timing to 18.66 minutes but worsened ebb slightly. Reversing the weight increased flood timing error to 19.08 minutes. Capping the adjustment by the original shear yielded 19.14 minutes.

## Physics

Preserving the tidal estimate very near slack affects the sign of small velocities. These tiny timing differences are below the observation cadence.

## Prediction

The aggregate thresholds were met on these reused cases. Several individual locations and the comparison to the original correction still have adverse changes.

## Decision

Return the speed rule to the earlier campaigns before any decision about general use.

## Limitations

The ten stations informed the motivation for this sensitivity. They cannot establish skill on unseen stations for the revision.

Freeze the immediately preceding study at 419b6536. These instruments were selected from the NOAA inventory by geography and deployment span before downloading readings. Start the 28 days of fitting on 2013-07-31 for SFB1320, 1322, 1325, 1326, 1327 and 1330, on 2013-06-01 for SFB1312, 1315 and 1318, on 2019-08-16 for NYH1905 and 1924 and on 2019-06-27 for NYH1932, all at 00 UTC. Score the following 14 days at actual observation timestamps. Leave SFB1317, 1328, 1329, 1331, 1332 and NYH1920 for future studies. No new USGS data. This hindcast cannot establish when each agency reading became available. Shared tide dates reduce independence. No rival profile forecast is available on this grid.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-slack-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/current-transfer-slack-20261229.json)
