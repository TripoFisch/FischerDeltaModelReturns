# Sturgeon field validation, 25 December 2026

Puget Sound passed every planned comparison for one- to three-hour water levels at Seattle, Tacoma and Bremerton. Sandy still peaked 30 minutes late at South Amboy. Across the full scorecard that gives 18 green, 6 amber and 2 red. This review reran the nine open rows and retained the other 17 grades.

## Where we stand

| Scorecard row | Evidence from this round | Decision |
| --- | --- | --- |
| Green · Puget | Three-hour centred error fell from 8.78 to 6.03 cm with a one-hour reporting delay. | Publish short-range point forecasts at three stations. |
| Amber · Hurricane Sandy | The South Amboy height was within 1 cm, but timing missed and the Keansburg peak was 46 cm low. | Retain the corrected references and outage checks. Hold the storm model. |
| Red · Bay–Delta | A common height reference nearly halved Port Chicago flood error. Stronger mixing helped autumn salt and hurt flood salt. | Keep the datum correction in the comparison. Hold the salt changes. |
| Red · Rotterdam and Lake 658 | The shallower sensor improved while the deeper one deteriorated. Two fish recovery mechanisms gave similar errors. | Reject the boundary move and defer the physiology choice. |
| Amber · Skagit and Zeeland | The longer run left under 8% of the pulse inside. Splitting storage redistributed tide error between stations. | Keep the existing barrier rule. Neither experiment supports a hydraulic change. |
| Amber · Two Kills | Adding the local velocity trend cut wrong directions at Newark but increased them in October at Kill Van Kull. | Keep the channel discharges unchanged. |
| Amber · Newark tracer | The fine grid gave a front speed of 0.141 km per day against 1.60 in the field. | The new junction calculation conserves mass but misses the transport. |
| Amber · Mississippi | Both outlets improved in two periods with field sections matched to local stage. | Retain the closed gate default. An opening event is still needed. |
| Amber · Bosporus | Southwest wind now reduces southward flow. The bottom layer still lacks northward transport. | Retain the wind correction in the benchmark. Reject the candidate sections. |

All times are UTC. Error means root mean square error (RMSE) unless marked otherwise. Centred RMSE removes mean bias. The [previous review](https://github.com/TripoFisch/FischerDeltaModelReturns/tree/38d0fb0907e52d49c0727701fb991f3e7c57c79d/tools/validation/scorecard_20261225/second) documents the Columbia, Bonnet Carré and Eastern Scheldt changes retained in production. Only the Puget point product and its input refresh changed in this release. The new experiments and benchmarking repairs remain on the validation branch.

## Puget Sound gauge forecasts

The earlier approach carried the last Port Townsend residual inland. It passed 67 of 72 comparisons. We fixed the [next method and evaluation windows](https://github.com/TripoFisch/FischerDeltaModelReturns/blob/1cbbd22ebb64383a723b255b04c9e4791599e5b1/tools/validation/scorecard_20261225/third/protocol.md) before obtaining the eight confirmation windows. Each covers the 5th through 18th of February, May, August or November in 2024 or 2026. Each station has 336 hourly targets per window.

At each issue time, the model uses the preceding 72 hours available at each gauge to estimate the mean error plus daily and 12.4206-hour oscillations. It adds the average of the latest hour’s remaining anomalies at the local gauge and Port Townsend to the local tide and fitted correction. The live product uses a 30-minute cutoff. A gap over 12 minutes at that cutoff, inadequate history or missing tide predictions can suppress a forecast. Missing Port Townsend data suppress all three.

| Simulated delay | Lead | Tide table centred cm | Corrected centred cm | Tide table absolute cm | Corrected absolute cm |
| --- | --- | --- | --- | --- | --- |
| 30 min | 1 h | 8.77 | 3.76 | 14.50 | 3.77 |
| 30 min | 2 h | 8.78 | 4.73 | 14.50 | 4.78 |
| 30 min | 3 h | 8.78 | 5.70 | 14.50 | 5.73 |
| 60 min | 1 h | 8.78 | 4.23 | 14.50 | 4.25 |
| 60 min | 2 h | 8.78 | 5.23 | 14.50 | 5.29 |
| 60 min | 3 h | 8.78 | 6.03 | 14.50 | 6.09 |

Each cell is the median over 24 station and window pairs. Both errors had to beat the local NOAA tide prediction on the same hours with at least 90% coverage in every case. The research implementation and the release arithmetic using quarter-hour tide predictions each passed 144 of 144. Minimum coverage was 335 of 336. Another 72 of 72 passed with a 90-minute delay, including 6.29 cm centred at three hours. Each window supplies several correlated tests. The count measures consistency across the planned cases.

The [NOAA archive](https://api.tidesandcurrents.noaa.gov/api/prod/) supplies quality-checked readings. The historic store lacks reliable first-receipt times. These are delayed replays. Actual forecast performance requires future verification of issued cycles and station availability. Port Townsend and Bremerton use local mean sea level in the archive. A common offset applied to both observations and predictions cancels in their errors. The live Bremerton display uses the regional estimate of 1.36 m above NAVD88 for local mean sea level. No skill claim extends to absolute geodetic accuracy, currents, the Skagit split, other stations or longer leads.

An additional check ran the complete forecast builder at 24 minutes past each hour using the three production station definitions, datum offsets, rounded output and 30-minute cutoff. This time avoids the quarter-hour tide grid and still lands on measured six-minute targets. All 72 comparisons passed. Minimum coverage was 334 of 336. Three-hour median centred RMSE fell from 8.78 to 5.69 cm. This sensitivity reuses the eight windows and does not increase the independent sample.

The production ledger retains a sample of cycles, normally four per day. The separate issued-forecast check uses only the default model’s recorded predictions with publication receipts. It reports missing, expired, pending, due and paired counts separately by model version. It measures actual lead from publication and uses the tide estimate archived with each prediction. No skill is assigned to pending forecasts.

The 18:37 public issue on December 25 supplied nine future values after all 19 input fetches succeeded. The circulation clock remained at 17:45. The ledger retained the first publication for that clock, which preceded the input refresh and had no gauge product. The new revision therefore appears in the public snapshot only. Never attribute the earlier publication time to this revision.

## Hurricane Sandy in Raritan Bay

The previous peak metadata in C102 put the South Amboy crest at the model’s own time. The [USGS annual peak for 01406710](https://api.waterdata.usgs.gov/ogcapi/v0/collections/peaks/items?monitoring_location_id=USGS-01406710&f=json) gives 13.40 ft at 00:42 on 30 October 2012. The six-minute record reached 13.41 ft (4.087 m) at that time. [USGS Open-File Report 2013–1043](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) supplies the vertical reference and Keansburg peak. The revised benchmark restricts generic gauge height to the documented station and event, scores only matched times and refuses to infer a crest across an outage.

| Trial | Matched times | Control → wind RMSE cm | Peak error cm | Peak delay min | Rising / falling delay min |
| --- | --- | --- | --- | --- | --- |
| South Amboy, original boundary | 210 | 25.15 → 22.53 | +0.6 | +30 | +34 / +33 |
| South Amboy, high-water constraint | 210 | 25.26 → 21.82 | −5.5 | +30 | +29 / +33 |
| Keansburg, December 2022 | 1,441 | 7.18 → 5.65 | +7.6 | 0 | +16 / −1 |
| Keansburg, January 2024 | 1,921 | 6.91 → 5.56 | +2.4 | +12 | +5 / +6 |

The limits were 10 cm in peak height, 15 minutes at the peak and 30 minutes on each crossing 20 cm below the crest, plus lower paired RMSE and continuous crest coverage. Robbins Reef wind raised the South Amboy maximum from 3.727 to 4.093 m at 01:12. Both later storms met the criteria with the same wind treatment. Sandy failed.

Sandy Hook stopped at 23:36 on October 29. The [NOAA high-water mark](https://tidesandcurrents.noaa.gov/publications/NOAA_Technical_Report_NOS_COOPS_067a.pdf#page=206) constrained the reconstructed boundary peak from 3.515 to 3.449 m. It cannot supply the missing peak time. Adding upstream flows and changing the shoreline wind projection also left the lag. At Keansburg the continuous series is missing around the peak. The independently reported 4.206 m at 00:54 allows a peak-only comparison with 3.743 m at 00:48. The alternative wind projection still missed by 44 cm. No interior observation was used to shift the boundary in time.

## Bay–Delta salinity and water levels

[San Francisco](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9414290/datums.json?units=metric) and [Port Chicago](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9415144/datums.json?units=metric) have different mean sea levels relative to NAVD88, 0.969 and 1.116 m. Adding the measured 0.147 m difference to the inland record expresses both elevations relative to the inlet. This corrects the comparison without tuning the model clock or removing a fitted bias.

| Revised sections | Mean bias cm | Absolute RMSE cm | Centred RMSE cm | With additional storage, absolute cm |
| --- | --- | --- | --- | --- |
| February flood | +17.87 → +3.17 | 20.61 → 10.74 | 10.27 | 14.51 |
| Autumn | +16.68 → +1.98 | 19.36 → 10.03 | 9.83 | 12.72 |

Port Chicago still leads by roughly 24 and 18 minutes. Additional intertidal storage worsened the level errors. At Benicia, the new rectangular control retained the actual initial volume instead of the earlier 84% assumption. The same transport substeps and donor rule apply throughout.

| Benicia conductivity RMSE, µS/cm | Flood lower | Flood upper | Autumn lower | Autumn upper |
| --- | --- | --- | --- | --- |
| Full initial volume | 12,838 | 7,375 | 10,701 | 11,214 |
| Additional shear mixing | 14,523 | 8,492 | 5,099 | 6,370 |
| No uniform longitudinal dispersion | 11,079 | 7,580 | 12,965 | 9,406 |

One mixing coefficient cannot be selected from these results. The next discriminating observation is the salinity profile through the trench and across both instrument depths during a flush and recovery.

## Rotterdam chloride and Lake 658

The Lekhaven test halves each end distance to the correct face-to-cell spacing. We then moved the upstream stage boundary from Krimpen to the measured Boerengat station, leaving a 30.67 km corridor. Both cases use the same river readout and dock exchange. Each event has at least 1,143 paired observations per sensor.

| Chloride RMSE, mg/L | 2.5 m at Krimpen boundary | 2.5 m at Boerengat boundary | 7 m at Krimpen boundary | 7 m at Boerengat boundary |
| --- | --- | --- | --- | --- |
| October 2022 | 972 | 877 | 1,186 | 3,641 |
| Storm Pia | 40 | 38 | 55 | 49 |
| Autumn | 815 | 649 | 1,229 | 3,277 |

The nearer boundary helps during Pia but distorts the vertical profile in the other periods. Fresh and saline starting profiles in the archived runs also expose initial-state sensitivity. A measured upstream flux and an initial depth profile would distinguish a flow error from a misplaced salt wedge.

For Lake 658, fish concentrations are evaluated at exactly 535 mm. Each 2005–07 prediction uses uptake fitted only to earlier addition years. We then fix the uptake scale with 2002–07 observations for the 2008–15 recovery comparison. All four variants use the same measured prey series.

| Whitefish mercury RMSE, ng/g | 2005–07 forward tests | 2008–15 recovery |
| --- | --- | --- |
| Original | 18.35 | 24.35 |
| Spawning loss | 16.63 | 13.06 |
| Faster clearance | 16.68 | 13.19 |
| Both changes | 15.38 | 15.93 |

The joint model chosen before recovery lost to either single change in recovery. Omitting one recovery year at a time left only 0.061–0.268 ng/g between the single changes. Independent measurements of loss during spawning or clearance would be more informative than choosing the lower of those two scores.

## Skagit freshwater and Eastern Scheldt storage

A fresh 75-day forcing record beginning October 4, 2026 allowed the Skagit pulse to travel through multiple tidal cycles beyond the initial fortnight. The northern share uses only tracer that has made a first exit.

| Elapsed days | Pulse still inside | Northern share of exits |
| --- | --- | --- |
| 14 | 80.0% | 27.0% |
| 30 | 44.6% | 14.8% |
| 60 | 14.0% | 12.2% |
| 75 | 7.8% | 11.8% |

Increasing local Manning roughness from 0.025 to 0.031 left 7.95% inside and sent 12.15% of exits north at day 75. Both mass balances closed within 10⁻¹⁰. The first fortnight gave a poor estimate of the later split. Depth-averaged first exits cannot resolve a surface-layer routing target.

For Zeeland we sampled [EMODnet mean bathymetry](https://emodnet.ec.europa.eu/en/bathymetry) across the Eastern Scheldt, replacing borrowed sections while compensating storage for plan area. The 0 and 1.5 m assumptions test sensitivity to a vertical reference difference. Neither is a surveyed transformation from lowest astronomical tide.

| Storm Pia water level RMSE, cm | Stavenisse | Marollegat |
| --- | --- | --- |
| Existing stage trigger | 30.97 | 86.08 |
| Grid sections, 0 m offset | 29.65 | 89.37 |
| Grid sections, 1.5 m offset | 30.84 | 86.07 |
| Distributed storage alone | 37.81 | 74.63 |

On ordinary tides, redistributing the same storage increased Stavenisse error from 59.07 to 65.65 cm and reduced Marollegat error from 118.34 to 108.46 cm. With both changes a channel dried at step 1,814 in the zero-offset run and the 1.5 m run failed to converge at step 1,667. Both failures are recorded. All completed Pia runs had one closure and zero flow through the closed gate.

## New York current meters

We retained separate ebb and flood factors and added the change in section velocity over the previous half hour. Coefficients came from November 23 to December 7 and stayed fixed for both test windows. The conversion estimates a current-meter bin. It leaves hydraulic discharge unchanged.

| Meter and period | RMSE before → after, cm/s | Wrong directions before → after | Pairs |
| --- | --- | --- | --- |
| Newark Bay South, October | 7.99 → 7.70 | 978 → 783 | 4,032 |
| Newark Bay South, December | 9.80 → 9.46 | 839 → 719 | 4,020 |
| Kill Van Kull, October | 15.03 → 15.28 | 413 → 441 | 4,032 |
| Kill Van Kull, December | 15.58 → 15.53 | 454 → 445 | 4,022 |

At Newark in December, even excluding observed speeds below 5 cm/s, wrong directions fell from 301 to 223. The October deterioration at Kill Van Kull rules out adopting this conversion throughout the network.

## Newark Bay tracer

The July 2002 SF₆ replay now tests simultaneous conservative diffusion at seven junctions. Each end cell exchanges with a common concentration determined by its volume and conductance. The test separates gas loss from hydrodynamic flushing and compares fronts at a common tidal state over the same field domain.

| Trial | Flushing per day | Arthur Kill front, km per day |
| --- | --- | --- |
| Prior 200 m grid | 0.0464 | 0.274 |
| Junction diffusion, 200 m | 0.0482 | 0.129 |
| Junction diffusion, 100 m | 0.0478 | 0.141 |
| Field estimate | 0.13 ± 0.02 | 1.60 ± 0.47 |

Tracer mass closed within 2 × 10⁻⁹ mol on both grids. Both fronts were too slow. The next comparison should isolate residual exchange at Shooters Island using concurrent currents through the branches.

## Mississippi and Atchafalaya

We matched acoustic Doppler transects to approved mean gauge height from the same visit at Wax Lake (130 visits) and Morgan City (180 visits). We reduced each section to a common 1 m stage, kept the eight-day warm-up and left Bonnet Carré closed. Dates below have exclusive end times in December 2026.

| Flow RMSE, m³/s | Base | Pre-2022 visits | All visits |
| --- | --- | --- | --- |
| Wax Lake, Dec 3–10 | 860 | 573 | 560 |
| Morgan City, Dec 3–10 | 579 | 395 | 384 |
| Wax Lake, Dec 11–25 | 1,518 | 1,056 | 1,035 |
| Morgan City, Dec 11–25 | 701 | 465 | 459 |

These gains include the effect of using measured sections. The prior pooled sections already gave 1,046 and 466 m³/s on the later window. On 2022–25 visits, stage correction increased depth error from 1.31 to 1.33 m at Wax Lake and reduced it from 1.30 to 1.21 m at Morgan City. The longitudinal extent of each section and flow during an opening remain unverified.

## Bosporus exchange

C150 now applies wind from the southwest as equal positive east and north components, uses separate end profiles, connects the neighbouring port faces and averages the final 12 hours. In the simplified channel the calm southward surface flow of 31,897 m³/s fell to 30,278 in a 14 m/s southwest wind and rose to 33,452 with the opposite wind. The lower flow was still southward in calm conditions.

| Calm flow at 0.30 m imposed head, m³/s | Upper southward | Lower northward |
| --- | --- | --- |
| Previous fine regional sections | 19,136 | −986 |
| EMODnet, coarse routed sections | 1,159 | −23 |
| EMODnet, fine routed sections | 9,413 | −3 |
| Regional comparison | 19,000 | 9,500 |

The coarse route introduced a section just 4 m deep at its deepest point. Refining the route moved that limiting depth to about 20 m. The fine calm run still flagged 70 unstable cell steps, despite relative water and salt errors below 10⁻¹⁰. These sensitivities rule out using the grid as a replacement. The regional comparison is a scale estimate. Validation needs simultaneous end pressures and two-layer current profiles.

## Reproduce the review

The [26 result files](evidence/) preserve unrounded comparisons, stresses and failed configurations. Two complete runs using separate output directories reproduced all 26 files byte for byte on the same machine. The [production check](production.json) records the deployed release, gauge cycle and playback checks. All nine maps advanced in Chrome and Edge with finite network velocities and changing particle canvases. No connection warning appeared. Eight regions showed a geometry warning in at least one browser. Only Bay–Delta showed none in either browser. Playback alone cannot establish shoreline accuracy.

- Extract Sturgeon-replay-inputs.zip, Sturgeon-second-inputs.zip and Sturgeon-third-inputs.zip into one parent directory. The [input manifest](inputs.json) records the archive digests and 218 additional files. The NOAA and [USGS](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous) requests are in fetch.py, confirm.py, live_check.py and pulse.py. The two EMODnet coverage requests are in seabed_data.py.
- Use the project Python environment, the native fdmr_py extension, survey dependencies, tifffile and scikit-image. Set FDMR_EVIDENCE_ROOT to the absolute checks-data folder and FDMR_RESULTS to a new absolute output directory. Keep the project Git history. Run python tools/validation/scorecard_20261225/third/run_third.py from the repository root. Optional groups are puget, newyork, port, salt, maas, fish, skagit, zeeland, mississippi and bosporus. FDMR_JOBS controls concurrency.
- Run python tools/validation/scorecard_20261225/third/verify.py. Unset FDMR_RESULTS to check the committed evidence. The checks cover matched clocks, gaps, signs, budgets, controls and promotion thresholds. This is a rerun of the nine previously open rows. No new skill estimate is inferred for the other 17.
- In the third directory, run python clock_check.py my-clock.json and compare with clock.json for the extra publication-minute sensitivity. Both local runs produced identical files. With access to a current ledger and observation store, run python issued.py LEDGER_PATH OBS_PATH FROM_UTC THROUGH_UTC. Both paths are read-only SQLite files. Supply UTC timestamps ending in Z. The retrospective input bundles do not contain future observations.
