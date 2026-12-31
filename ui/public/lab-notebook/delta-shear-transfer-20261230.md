# Does the Turner shear response travel to the Sacramento forks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-shear-transfer-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Vertical momentum reduced flow error at four of five supported gauges. It lost at Sutter and did not pass the Turner checks.

## Question

Does the same pressure correction help a separate set of seven flow and level stations, and where does it stand against the matched DSM2 replay and a held observation?

## Method

Freeze the primary logged shear response and unchanged baseline from turner-shear-20261230 on the same seven previously open hydraulic caches. Use the three dates with existing bay_miner_seasons_20261227 station and DSM2 archives only, September 3, October 3 and November 2. Do not consult withheld salt or other gauges. Verify every original simulation and NPZ hash. Never open an external database for this comparison.

Use the existing midpoint convention for Sutter, Steamboat, Freeport, Georgiana, Delta Cross Channel and both Sacramento gauges. Require same channel identity, issue and target before reporting a descriptive same-window DSM2 replay comparison. Check the old Sturgeon control versus the current archived one, preserve any differences, inspect provenance and distinguish replays from actual issued forecasts. No causal competitor win if unequal inputs. Compare a held reading only when available at or before start. Show receipt-clock limitations.

Report all sample counts and missing cells, weekly and pooled RMSE, absolute flow errors, bias, direction, equilibrium sum at Sutter plus Steamboat plus Sacramento above the Delta Cross Channel and station-level losses over 1%. Use the common intersection of each method at each station and date. Score water levels with each date mean removed. If less than 75% quarter-hour coverage or either week absent mark thin and do not count a station success. Include sensor and latency limits. Preserve all failures.

Require both flow and stage benefits across supported sites without over 1% penalty at any station, and retain original Turner direction gate before any release. Do not alter solver defaults or operation.

## Measured

Paired quarter-hour RMSE, MAE and bias, direction, counts, flow-split sum, initial observation receipt, control mismatches and exact date ranges.

## Results

Over 3,942 quarters at Sutter, flow RMSE rose from 37.029 to 37.088 m³/s. The earlier DSM2 replay scored 33.223, earlier Sturgeon 33.358 and a retrospective last reading 31.159. The trial missed by 3.865 m³/s more than DSM2.

At Steamboat the trial cut error from 22.444 to 21.915 m³/s on 2,672 pairs, 7.163 below DSM2. At Sacramento above Delta Cross Channel it cut 35.100 to 34.150 over 4,008 pairs, 22.870 below DSM2. Georgiana and Sacramento below Georgiana gained 0.88% and 1.93%. The simultaneous three-branch total improved by 3.26% on 2,639 pairs.

Freeport, Delta Cross Channel and November at Steamboat lacked coverage. No matched stage records or provably timely holds were available. Separate Sturgeon controls differ by up to 183 m³/s across the sites. The DSM2 comparison does not isolate this change.

## Physics

Changing acceleration throughout the network can improve total flow through a fork while worsening the direction in one branch.

## Prediction

These historical replays contain hindsight. They cannot establish operational skill or a new competitive forecast result.

## Decision

Keep the existing solver. Investigate the distinct tidal response of the two sloughs and require independent stage support.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

All historical windows have been used elsewhere for development. The forcing and complete-window mean sections contain hindsight. These comparisons are replay diagnostics.

## Reproduction

Use the repeat commands in tools/validation/delta_shear_transfer_20261230/README.md. Only the original development dates are needed.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated the three starts, checked clock and channel orientation, and kept unsupported comparisons visible.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-shear-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-shear-transfer-20261230.json)
