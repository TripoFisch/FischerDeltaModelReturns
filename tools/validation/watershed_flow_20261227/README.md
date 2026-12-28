# Feather River and Delta tests, 27 December 2026 UTC

**Local decision.** Keep the forecast input and reservoir accounting repairs. Keep the existing Gridley transition and the existing physical marsh and fork models. None of these trials demonstrates an improvement to an issued forecast. No historical scores were replaced.

The nine plans in this directory were registered before their respective tests. Follow-up questions used findings from earlier tests. The controls are at 511623e1969e0cfd3aa880995c5d1310c82f4379 with the earlier local watershed changes. All times below are UTC unless noted. Errors are root mean square differences against measurements on identical samples. Lower is better. Bias is model minus observation. Counts include overlapping forecasts and repeated observations.

## Feather River

**As issued.** The existing ten complete starts through December 27 at 06 UTC give the following errors in m³/s. The comparison holds the last observation available at issue. There is no paired competitor forecast for these sites in the archive.

| Site and lead | Sturgeon | Hold |
|---|---:|---:|
| Gridley, day 1 | 4.75 | 0.53 |
| Gridley, day 2 | 7.88 | 0.59 |
| Gridley, day 14 | 7.88 | 0.92 |
| Boyd’s Landing, day 14 | 12.42 | 12.32 |
| Sacramento at Bend Bridge, day 14 | 55.62 | 58.38 |

Gridley lost every one of the ten starts on each lead day. At day 14 the 10th to 90th percentiles of signed error were −8.40 to −7.28 m³/s. The old gauge check was one cell upstream of the station. Keep the earlier local check at element 12. The December 25 geometry example places GRIC1 within 15 m of the station and shows the Thermalito release held below the pool limit. That example cannot identify the forcing for the ten earlier starts. Original hourly issue files and observed trajectories are missing locally.

**Input invariants.** The old point store could return the latest value at each target time regardless of issue. In the mixed-cycle fixture this inserted 12 from an older forecast at a gap and 91 from a future issue at the tail. Use one valid issue at or before the cutoff, including for reservoir and Delta readers. Preserve untagged legacy series when there are no tags. Require adjacent hourly forecasts for interpolation. Carry the last known river value across gaps. Stop reservoir integration at an inflow gap. Only measured times through the issue enter the river join. Live storage can overwrite values for a target, so this rule cannot recover missing earlier files. Historical replay still requires the issue archive.

**Storage.** For each future interval, use the supplied end-of-step inflow as the interval rate. The storage change is the smaller of net volume above the starting release and available positive space. Negative net volume creates space. The increase in reported river flow is the leftover volume divided by the step. The gauge and operator rate differ by 5 m³/s in the fixture. With 90,000 m³ of space the operator fills it in 1,125 seconds. The first hourly downstream value becomes 80 m³/s. The old downstream series implied 162,000 m³ more than capacity by the end. The repaired series exactly fills it. A full starting pool used to drive the joined series to zero twice. The release now stays at or above 25 m³/s. Initial encroachment persists until a drawdown. The test does not model operator decisions or verify actual storm performance.

**Transition.** Use a constant 1 m/s water speed in the routing kernel with the actual Feather chainages, one day of history, a quarter-hour grid and 14 forecast days. Hold all inputs at 40 m³/s except for the GRIC1 test. An imposed flat 32 m³/s gives 4.44 m³/s error at Gridley on day 1 and 7.81 on day 2 if flow remains steady. After the transition about 97.6% of the imposed difference appears at the checking cell. Keeping the offset removes this error when the river stays steady, but costs the same amount if the lower forecast verifies. A supplied declining series starting at 40 is preserved by both rules. These synthetic cases demonstrate sensitivity only. Keep the day-long transition. Future cycle assumptions record the measured anchor, first supplied value and its lead, and the raw and joined values at the blend horizon or earlier end of the run. This is a compact diagnostic. Retain native issue archives for full replays.

## First Mallard

The benchmark covers 78,448 original salt pairs in 31 records. First Mallard has 2,546 conductivity pairs at station 381142122015801 on channel 489. There are 2,537 paired salinity readings at FFFC1 and 2,546 at RYEC1 on channel 490. Co-located measurements are related. All 2,546 conductivity readings match the exact target clock. The historical half-hour matching allowance applies to 55 FFFC1 and 73 RYEC1 pairs. Six-hour changes require exactly six hours between both target and reading times. The hourly archive starts at lead one. Every extracted estimate matches the retained column before any experiment.

| Group | Conductivity pairs | Sturgeon | Storage trial | Tidal benchmark | Hold | DSM2 |
|---|---:|---:|---:|---:|---:|---:|
| First ten starts | 753 | 1,304 | 1,265 | 794 | 700 | 5,864 |
| Later ten | 635 | 1,361 | 1,294 | 765 | 1,028 | 5,958 |
| Intervening five | 570 | 1,121 | 1,089 | 550 | 677 | 5,666 |
| Evening five | 570 | 1,254 | 1,217 | 624 | 1,209 | 5,781 |
| Recent four, partial | 18 | 1,131 | 1,133 | 1,503 | 933 | 6,776 |

All errors in the table use µS/cm. The last row includes just five distinct observations. These are previously seen retrospective comparisons up to 119 hours, with no new independent forecast window. Each start and lead band is in the JSON evidence. Never pool these numbers with the Feather scores.

**Local exchange.** A hydraulic extract puts mean volume divided by mean absolute flow near 2.75 hours in the first period. Use one reference volume of side water initialized from the retained 25-hour observed mean. Each hour half of an incoming one-third volume packet passes through a well mixed store. The other half bypasses it. Return the exact exchanged amount to the outgoing packet. The maximum relative residual was below 2 × 10⁻¹⁶. This conserves a conductivity proxy in the small test. The full reach volumes and incoming salt are prescribed. There is no downstream feedback and no independent new result at Second Mallard.

In the first group the measured six-hour change was 855 µS/cm RMS. Sturgeon produced 472 and storage reduced it to 274. Over hours 48–119 the mean error improved only from −1,347 to −1,334 µS/cm. The late December 20–22 discharge standard deviation was 12.09 m³/s observed and 7.46 modeled. Measured and modeled signed flows are negatively correlated. Verify instrument orientation and timing before treating either sign as landward. The archive had 1,520 paired hydraulic samples and 16 missing quarter hours across the four subperiods.

**Tidal benchmark.** Fit a mean plus two harmonics over 49 hours of observations received by each issue. This uses no target readings as inputs. All 34 starts met the history guard. The local fit beat the retained error in all four substantial groups and beat holding steady in three. It lost in the first group and deteriorated on the short recent check. No salt enters the network from this fitted signal. Recover the boundary flows and spatial salt profiles for a phase-resolved transport restart before testing a change to the solver.

## Sutter Slough

The CDEC stage, discharge and velocity archive is in fixed Pacific standard time, eight hours behind UTC. Sensor 20 in cubic feet per second reproduces the scored discharge after conversion. Sensor 21 velocity was positive at all 576 and 993 overlapping samples. The second window extends 63 quarter hours beyond the independent sensor file. Sutter's fitted 12.42-hour flow amplitude was 50.76 versus 9.59 m³/s measured, then 57.08 versus 11.90. The original two-ended channel average is the comparison throughout.

| December window | Pairs | Sturgeon | DSM2 | Prior-tide fit | False upstream samples before → after |
|---|---:|---:|---:|---:|---:|
| 5–10 | 576 | 45.23 | 45.09 | 8.17 | 99 → 0 |
| 15–25 | 1,056 | 50.84 | 50.74 | 8.70 | 257 → 0 |

The fitted flow uses 94 observations in each preceding 25-hour window, available by 15 minutes before the first target. It imposes no sign limit. On the smaller 24-hour lag subsets a day-old reading scored 4.87 and 7.06 m³/s against the fit’s 8.77 and 9.02. Lag comparisons use earlier timestamps without a reporting delay and are diagnostic.

**Why neither split worked.** Test the implied flow adjustment along two closed paths. Apply the same change at both ends of each channel. Each node balances exactly. Taking the difference from Steamboat raised its error from 25.88 to 60.62 and 26.52 to 58.64 m³/s. Routing it back along the Sacramento instead raised SDC from 35.65 to 71.46 and 49.39 to 83.65. GES also regressed. The sum of simultaneous SUT, SSS and SDC errors averaged −32.79 and −25.83 m³/s on 560 and 955 shared times. This is a cross-gauge diagnostic. Travel times, lateral sources and storage prevent interpreting that sum as a measured mass leak. Check upstream inflow, tidal head and intervening storage together. These perturbations conserve water but do not solve momentum or water level.

## Reproduce locally

From the model repository with its Python environment, native extension and pytest available, run

```sh
D=tools/validation/watershed_flow_20261227
python -B "$D/verify.py"
python -B -I tools/validation/scorecard_20261225/thirtyfirst/audit.py
python -B -m pytest -q python/tests/test_feather_forcing.py python/tests/test_releases.py python/tests/test_cnrfc.py python/tests/test_forecast.py python/tests/test_gridley_check.py
```

The verifier uses the saved CSV inputs, the thirtieth and thirtyfirst benchmark archives, and the earlier watershed and field outlook evidence. It rebuilds 468 reference rows and six lag rows in a temporary directory. An optional argument points to the December 25 regional geometry snapshot for an extra station check. Run `feather.py`, `mallard.py`, `phase.py`, `sutter.py` and `sutter.py --main` in this directory to print each result. Compare with the JSON tables. For optional re-extraction only, use `extract.py ARCHIVE_ROOT` in a scratch checkout with the local source files listed in `sources.json`. Check the hashes first. No network access or protected forward data is required.

The Feather patch includes the focused regression fixtures. Run the pool fixture against the named base revision for the previous outputs and against the changed code for the current ones. The local focused run passed 115 tests. The separate offline publication suite had 24 passes and five identical Windows failures with and without the changes. Three tests expect relative symbolic links while the Windows test helper uses absolute directory junctions. Two require POSIX resource accounting or file locks. The Feather publication path itself passed, including a deliberately extreme observation one minute after issue. Recheck the platform-specific publication suite on Linux before deployment.
