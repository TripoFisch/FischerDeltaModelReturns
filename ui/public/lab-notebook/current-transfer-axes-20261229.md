# Can realistic uncertainty in sensor direction and depth change which forecast is closer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-axes-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Every eligible station retained the velocity benefit when we rotated the heading both ways or removed the outer measurement bins. Turn timing was more sensitive.

## Question

An apparent agreement may come from the chosen instrument axis or the lowest and highest bins.

## Method

Repeat the fixed forecast comparisons at headings rotated plus or minus ten degrees. Test a reduced vertical span, dropping the deepest and two shallowest bins when at least four remain. Preserve all time masks, clocks, earlier cutoffs and scoring rules. Score the same stations under each perturbation with a matching primary subset.

## Measured

Use only up-looking, six-minute instruments with a recorded flood axis, at least six contiguous bins, good quality bin flags and monotonically decreasing depths. Remove the most surface-exposed bin. Require complete target clock bounds to one interval and 80% paired coverage in each fortnight. Retain every excluded station and reason, with no substitution. Report equal-issue velocity RMS error, day 14, 90-minute penalized flood and ebb timing, missed turns, opposing samples found and false calls at 2 cm/s. Check mean velocity to 1e−12 m/s. Require lower mean velocity and day 14 errors, no station loss above 5%, at least as many hits and no more false calls, no worse mean timing in either direction and no loss against a held profile on matched issues. Require gains on both coasts for general adoption. No setting may be chosen per site. Keep agreement as a candidate only if aggregate velocity benefit survives all three perturbations. A rotation is a stress test, without an assumed calibration distribution.

## Results

At +10° mean error fell from 0.13515 to 0.13389 m/s. At −10° it fell from 0.13795 to 0.13675. Inside the reduced column the change was 0.13983 to 0.13904. All three comparisons used the same ten stations and beat holding the last profile.

At +10° the corrected estimate found 236 versus 218 opposing samples with 430 versus 466 false calls. At −10° the corresponding counts were 261 versus 245 with 473 versus 514 false calls. The inner column gave 151 versus 136 with 370 versus 387 false calls.

Flood timing improved slightly at +10° from 18.84 to 18.77 minutes but worsened at −10° from 19.18 to 19.44. The primary difference does not have a stable sign under rotation.

## Physics

The projected velocity can change sign near slack as the chosen channel axis rotates. The depth range changes how much of the shear an instrument sees.

## Prediction

Velocity skill persisted but a reliable timing advantage did not.

## Decision

Keep the original instrument headings. Require an independent check of channel orientation and local turns.

## Limitations

These are deliberately bracketed sensitivities. Ten degrees is not an estimate of a provider’s actual heading error.

Freeze the immediately preceding study at 419b6536. These instruments were selected from the NOAA inventory by geography and deployment span before downloading readings. Start the 28 days of fitting on 2013-07-31 for SFB1320, 1322, 1325, 1326, 1327 and 1330, on 2013-06-01 for SFB1312, 1315 and 1318, on 2019-08-16 for NYH1905 and 1924 and on 2019-06-27 for NYH1932, all at 00 UTC. Score the following 14 days at actual observation timestamps. Leave SFB1317, 1328, 1329, 1331, 1332 and NYH1920 for future studies. No new USGS data. This hindcast cannot establish when each agency reading became available. Shared tide dates reduce independence. No rival profile forecast is available on this grid.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-axes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/current-transfer-axes-20261229.json)
