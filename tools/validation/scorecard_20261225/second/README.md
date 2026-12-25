# Sturgeon field checks · 25 December 2026

The [live scorecard](https://tripofisch.com/sturgeon/#section-bakeoff-release) now has **17 green, 7 amber and 2 red**. Columbia moved up. The two gate repairs stayed in the model. All nine remaining rows have new experiments. The strongest candidates are the local wind correction for Sandy and short-lead Puget water levels. Both still need prospective tests.

## Where we stand

| Grade and test | What changed | What still matters |
| --- | --- | --- |
| Green · Columbia | Median centred error across four stations fell from 15.33 to 8.62 cm. SSCOFS gave 12.97 cm. | Confirmed on a held-out fortnight and an independent drifter release. Forecast lead times differ. |
| Red · Bay–Delta | Port Chicago flood error fell from 18.47 to 10.27 cm after filling inlet gaps and revising two reaches. | The mean level stayed 17.87 cm high. Benicia salt corrections disagreed between depths. |
| Red · Lekhaven and Lake 658 | The revised channel cut upper chloride error during Storm Pia from 772 to 38 mg/L. Fish were compared at exactly 535 mm. | The dry period remains too fresh. Two fish mechanisms remain indistinguishable. |
| Amber · Puget tides | A three-hour correction reduced December median centred error from 13.51 to 6.56 cm against tide tables. | By 12 hours this correction lost to the tables. It estimates gauge levels only. |
| Amber · Skagit and Zeeland | Measured head cut Stavenisse error in the warning test from 50.27 to 33.86 cm. | The existing stage trigger still did better. Most of the Skagit tracer was still inside at day 14. |
| Amber · Two Kills | A site-specific conversion reduced December meter error from 26.0 to 15.6 and 17.5 to 9.8 cm/s. | It left 454 and 839 wrong-direction samples unchanged. |
| Amber · Sandy | Wind at Robbins Reef reduced peak error at South Amboy from 36.0 to 0.6 cm. | The peak stayed 30 minutes late. Another wind station gave a different answer. |
| Amber · Newark tracer | Corrected distance, timestamps and grid resolution. | Flushing remained near 0.046/day against 0.13/day. The front was too slow on every grid. |
| Amber · Mississippi | Keeping Bonnet Carré closed reduced Belle Chasse error from 4,586 to 670 m³/s. | Outlet shape still drives a large error. An open-spillway event remains untested. |
| Amber · Bosporus | Regional sections brought upper flow within 1% on the finer grid. | Lower flow still went the wrong way. Matching net flow did not restore deep exchange. |

Errors are root mean square errors (RMSE) unless specified. Centred errors remove the mean difference. All times are UTC. The [first review](https://github.com/TripoFisch/FischerDeltaModelReturns/tree/a0730d017348add609e85cbd543d89edb8cc9acf/tools/validation/scorecard_20261225) gives sources and controls. Causal lead tests here use archived observation timestamps. They cannot account for reporting delay or subsequent revisions.

## 1. Columbia and the release

The [released model](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/a0730d017348add609e85cbd543d89edb8cc9acf) uses Manning roughness 0.020 in Columbia, keeps Bonnet Carré closed unless a schedule specifies an opening, and passes exterior water levels to applicable barrier controls. The other changes below run in validation only.

The rerun reproduced the four-station comparison on 11–25 December 2026, ending at midnight on the 25th. Selection used 24 November–8 December. All four Columbia stations improved across 1,344 common samples each. Three-hour deployment-grouped error in the 2013 drifter replay fell from 1,666 to 1,293 m. Both configurations beat initial-velocity extrapolation on eight of ten tracks at three hours. Extrapolation still won over shorter horizons. The hydraulic replay used observed boundaries and the matched SSCOFS archive has unknown issue leads.

The [deployment checks](production.json) record the 17:35 Columbia and Mississippi cycles and the 17:39 Rhine–Meuse cycle. All three reported OK with zero failed fetches in 144 attempts. Chrome and Edge each loaded and advanced all nine viewers. The other six regions were on their previous scheduled forecast builds during the check. Eight viewers flagged some geometry outside mapped water in at least one browser. Only Bay–Delta was clear in both. Playback tests cannot establish shoreline accuracy.

## 2. Benicia and Port Chicago

The tide record at San Francisco has a 5 h 54 min gap starting 7 February 2024 at 22:00. A straight line across a gap that long loses part of the tide. The revised test keeps measured levels, reconstructs the [NOAA astronomical tide](https://api.tidesandcurrents.noaa.gov/api/prod/) and interpolates only the residual at gaps. The inland scoring series excludes gaps over 30 minutes. I sampled eleven transects normal to the approximate channel path in the regional seabed tiles. Elevations use the regional 0.969 m NAVD88-to-MSL offset. The 2.4 km width cap and the cell locations are modelling assumptions.

| Port Chicago stage-area model | Pairs | Centred cm | Absolute RMSE cm | Bias cm |
| --- | --- | --- | --- | --- |
| February flood, old geometry and linear fill | 1,344 | 18.47 | 31.66 | +25.71 |
| Same geometry and tide-aware fill | 1,344 | 15.70 | 29.25 | +24.68 |
| Revised Carquinez and Benicia reaches, tide-aware fill | 1,344 | 10.27 | 20.61 | +17.87 |
| Autumn control | 1,316 | 14.88 | 25.12 | +20.25 |
| Autumn, revised reaches | 1,316 | 9.83 | 19.36 | +16.68 |

The two revised reaches replace the local cross-sections, including the former idealised overbank width. The rest of the stage-area model retains its storage curves and original roughness. The rectangular control worsened when its sections changed. The historical 7.2 cm agency score is not a simultaneous comparison. The next check should separate channel conveyance, intertidal storage and the mean-level datum.

The Benicia monitoring cell was 14 m deep. Its transect reaches 27.6 m in the mapped navigation channel. The exact bed at the instrument is uncertain. The table uses width-weighted vertical reconstruction and the same fractional heights for each geometry. The mapped runs also retain separate absolute-height tests for the 19 and 71 ft mounts. The legacy boundary selects salinity using the previous interval's flow sign. The revised boundary lets the solver select incoming ocean water or outgoing local water at each substep.

| Benicia geometry and boundary | Flood lower last 5 days | Flood lower | Flood upper | Autumn lower | Autumn upper |
| --- | --- | --- | --- | --- | --- |
| Original compound, legacy | 23,128 | 15,978 | 5,833 | 7,130 | 8,976 |
| Original compound, substep | 21,839 | 14,561 | 8,061 | 6,172 | 7,694 |
| Rectangular, substep | 5,134 | 7,609 | 5,764 | 8,574 | 9,712 |
| Mapped, legacy | 24,475 | 20,571 | 11,511 | 14,167 | 13,337 |
| Mapped, substep | 8,012 | 14,443 | 13,390 | 14,446 | 14,232 |

Conductivity errors are µS/cm. The February 1–15 flood window has 1,344 pairs at each depth. November 23–December 7 has 1,341 lower and 1,339 upper pairs. The initial geometry-only runs retain the older gap policy for comparison. Use the bay files for gap-aware results. No tested configuration resolved both seasons and both depths. Matching actual instrument elevation, layer velocity and salt flux at the bridge remains the priority.

## 3. Rotterdam chloride and Lake 658

The [Rijkswaterstaat](https://waterinfo.rws.nl/) station descriptions place Hoek van Holland and Lekhaven at river kilometres 1030.1 and 1005.2. Their separation is 24.9 km. The test had sampled at 22.125 km. The revised experiment aligns the stations and uses the five intervening regional channel profiles through Krimpen. It corrects a second error in the diagnostic output where the two dock columns were indexed into another station. Spijkenisse is on another branch and is excluded from the revised corridor. No Lekhaven observations initialise the model.

| Lekhaven chloride RMSE, mg/L | Previous 2.5 m | Revised 2.5 m | Previous 7 m | Revised 7 m |
| --- | --- | --- | --- | --- |
| October 2022 | 1,020 | 932 | 1,307 | 1,141 |
| Storm Pia, December 2023 | 772 | 38 | 1,053 | 62 |
| November–December 2026 | 843 | 846 | 1,248 | 1,203 |

The table uses the river profile with the same dock exchange at both depths. Each event has at least 1,143 matched samples per depth after warm-up. Moving the sensor alone brought Pia's upper error to 364 mg/L. The geometry also changed the implied upstream flow from 2,876 to 1,751 m³/s during Pia. The river-only variant gave 28 and 29 mg/L during Pia. The separate dock readout at 7 m still missed by 929 mg/L. There are frequent shear flags, incomplete branch flows and a dry-period fresh bias. A measured discharge split would help resolve whether the new channel response is realistic.

For Lake 658 the old model averaged ages within a 26 mm kernel around 535 mm. The new test interpolates concentration between cohorts bracketing the target length. Uptake scaling uses 2002–07 alone. The 2008–15 recovery error in ng/g was 24.35 with the original physiology, 13.06 with spawning export alone, 13.19 with faster clearance alone and 15.93 with both. The single mechanisms imply 44.7% and 45.8% decline against 38% observed. They differ by only 0.13 ng/g in error. Independent recapture or spawning-burden evidence is needed.

## 4. Puget water levels

I separated the astronomical tide from the non-tidal water-level change at Port Townsend. The hydraulic version runs twice with identical river flows, once with observed inlet levels and once with astronomical inlet predictions. The difference is added to each station's own tide prediction. A simpler alternative adds the inlet residual directly. Both avoid changing channel drag to match a tide phase error. Each fortnight uses 1,344 paired quarter hours at each of Seattle, Tacoma and Bremerton. Olympia had no comparable record.

| Median centred error, cm | Hydraulic | Local NOAA table | With inlet residual | With propagated response |
| --- | --- | --- | --- | --- |
| Oct 10–24 | 21.35 | 8.72 | 4.70 | 4.82 |
| Nov 24–Dec 8 | 24.42 | 19.05 | 6.01 | 6.79 |
| Dec 11–25 | 20.89 | 13.51 | 5.99 | 5.59 |

The columns above use observations through the time being estimated. For a forecast check, I held the last Port Townsend residual at or before simulated issue time, excluding samples over 12 minutes old. The hydraulic field and tracer transport are unchanged.

| Median centred error, cm | Table | 1 h | 3 h | 6 h | 12 h | 24 h |
| --- | --- | --- | --- | --- | --- | --- |
| October | 8.7 | 4.1 | 5.0 | 7.1 | 8.8 | 8.3 |
| November | 19.0 | 5.1 | 7.4 | 12.2 | 14.9 | 13.8 |
| December | 13.5 | 5.2 | 6.6 | 11.3 | 16.1 | 15.3 |

The one- to six-hour results justify a prospective gauge-only test. Do not extend the correction unchanged to later leads. December's centred error exceeded the table at both 12 and 24 hours.

## 5. Skagit routing and Zeeland reopening

In October the northern share of tracer that escaped was 34.9% in the original Skagit model, 36.0% with the four-reach change and 31.1% with higher roughness throughout Puget. Between 86% and 89% of the tracer was still inside at day 14. The north share measures only first exits and cannot be equated with a surface-layer split. Relative mass residuals were below 10⁻¹⁰.

The [Storm Pia report, section 6.2](https://waterberichtgeving.rws.nl/data/579-25-sr101_stormvloedrapport_pia_met_bijlagen.pdf#page=27) describes a narrow opportunity to reopen when outside water fell below the interior. I tested the last simultaneous pair of observed Roompot levels strictly before each decision, at most ten minutes old. Roompot inside is now an input, so only Stavenisse and Marollegat are independent checks.

| Pia replay | Last shut step UTC, Dec 22 | Stavenisse cm | Marollegat cm |
| --- | --- | --- | --- |
| Released exterior stage trigger | 00:45 | 30.97 | 86.08 |
| Stage trigger, measured reopening | 01:10 | 30.96 | 86.16 |
| Early warning, modelled reopening | 12:20 | 50.27 | 93.50 |
| Early warning, measured reopening | 01:10 | 33.86 | 88.84 |

The early warning uses the real issue and forecast times with an assumed three-hour lead. The new test recovered the first reopening opportunity and kept closed-gate flow at zero. The existing stage trigger still has smaller errors. The four remote boundary fallbacks remain identified in the results. The Eastern Scheldt still borrows Western Scheldt profiles. The measured reopening experiment is offline.

## 6. New York current meters

The model estimates a section mean. A current meter measures a single bin. I fitted separate ebb and flood multipliers at the located section using the November 23–December 7 window, with zero current at slack. The coefficients were fixed for the two comparisons below. Both meter estimates preserve flow sign and leave the simulated discharge unchanged.

| Station and window | Section cm/s | Meter estimate cm/s | Wrong sign / pairs |
| --- | --- | --- | --- |
| Kill Van Kull · October | 24.7 | 15.0 | 413 / 4,032 |
| Kill Van Kull · December | 26.0 | 15.6 | 454 / 4,022 |
| Newark Bay South · October | 16.0 | 8.0 | 978 / 4,032 |
| Newark Bay South · December | 17.5 | 9.8 | 839 / 4,020 |

The historical alternative at a different section gave 16.4 cm/s at Kill Van Kull in December. The new result is a smaller improvement against that comparator. The fitted ebb factor at Newark is only 0.125, versus 0.973 for flood. That asymmetry and the sign counts warrant a local velocity survey before adoption.

## 7. Hurricane Sandy

The control used a frozen reconstruction of the Sandy Hook boundary after gauge failure. I evaluated the same linear wind setup with three independent wind stations, without fitting the wind coefficient to South Amboy. All columns now exclude the same missing times. There are 210 valid storm pairs. The stage series is observed at South Amboy. The wind is an input to a diagnostic calculation outside the momentum solver.

| Wind input | Peak m | Peak error cm | Lag min | Series RMSE cm |
| --- | --- | --- | --- | --- |
| None | 3.727 | −36.0 | 30 | 25.15 |
| Kings Point | 3.742 | −34.5 | 30 | 24.27 |
| Robbins Reef | 4.093 | +0.6 | 30 | 22.53 |
| Bergen Point | 3.810 | −27.7 | 24 | 23.03 |

South Amboy reached 4.087 m in the paired series. Robbins Reef improved the height but the rising and falling shoulders were still about 34 and 33 minutes late. In January 2024 that wind station reduced Keansburg error from 6.91 to 5.56 cm over 1,921 pairs. January South Amboy, Sandy's Keansburg crest and January Bergen Point wind were unavailable. The two events do not validate the same interior gauge. The roughness sensitivity remains separate.

## 8. Newark Bay tracer

The July 2002 replay now samples on elapsed whole hours, locates concentration at grid-cell centres and counts the same lower 8 km of Hackensack and 6 km of Passaic to the nearest cell at every resolution. A guard prevents the hydraulic and transport clocks from silently diverging. All runs start from the corrected northern release. The Bronx boundary retains the documented fallback.

| Step s / grid m | Flushing per day | Signed front km/day |
| --- | --- | --- |
| 300 / 400 | 0.0475 | 0.294 |
| 300 / 200 | 0.0464 | 0.274 |
| 300 / 100 | 0.0463 | 0.279 |
| 150 / 200 | 0.0464 | 0.256 |
| 300 / 200, wider Kills | 0.0515 | 0.267 |
| Field comparison | 0.13 ± 0.02 | 1.60 ± 0.47 |

The conservative tracer budget closed within 1.1 × 10⁻⁹ mol. The signed front and the flushing rate remain well below their targets. Measured layer-specific exchange at Shooters Island would discriminate missing tidal pumping from a geometry problem.

## 9. Mississippi outlets

The ordinary closed-gate run reproduced the Belle Chasse improvement. The field-section test uses an eight-day warm-up and holds Bonnet Carré closed. The two outlet profiles come from independent historical ADCP visits at a nominal 1 m stage. The test changes only how far their influence extends along each branch.

| Outlet profile assumption | Wax Lake m³/s | Morgan City m³/s |
| --- | --- | --- |
| Existing sections, eight-day warm-up | 1,518 | 701 |
| Quadratic taper | 1,229 | 531 |
| Linear taper | 1,046 | 466 |
| Square-root taper | 882 | 456 |
| Uniform extrapolation | 582 | 594 |

The uniform case extrapolates a single gauge survey across whole reaches. It reduces one error while increasing the other. Additional cross-sections and a flood replay with measured gate operations are needed. The live model keeps the closed default and explicit opening schedule.

## 10. Bosporus

I replaced ten rectangular cells with the regional channel sections, linked momentum neighbours at the sea boundaries and used local headings. The fine grid samples at 12.70 km and the coarser one at 14.08 km. Sampling location contributes to their difference. The profiles are independent constraints from the [field study](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2010JC006861). The pressure head, wind and profiles are not simultaneous measurements.

| Refined grid, calm | Upper southward m³/s | Lower northward m³/s |
| --- | --- | --- |
| 0.30 m head, original drag | 19,136 | −986 |
| 0.30 m head, drag 0.00022 | 20,810 | 1,079 |
| Constrained net, original drag | 11,089 | 1,666 |
| Constrained net, drag 0.00022 | 13,750 | 4,189 |
| Regional comparison | 19,000 | 9,500 |

I solved for the calm head that gives approximately 9,500 m³/s net southward, then held it for the wind tests. That net is a calibration constraint. It cannot be counted as a prediction. The resulting head near 0.19 m restored northward flow but still missed the exchange magnitude. All 27 reported cases conserved water and salt within 10⁻¹⁰ relative error. All retained positive southward mean surface flow under the 14 m/s southwest wind. Simultaneous end pressures and vertical velocity profiles are needed before revising the drag.

## Reproduce the review

The [51 result files](evidence/) include negative findings, historical controls and unrounded scores. The source branch contains validation code and evidence. Only the three changes described in section 1 were promoted. The original scorecard study and release tags remain separate.

- Extract Sturgeon-replay-inputs.zip and Sturgeon-second-inputs.zip into the same parent folder. Set FDMR_EVIDENCE_ROOT to the absolute checks-data directory and FDMR_RESULTS to a fresh results directory. The supplemental [input inventory](inputs.json) lists SHA-256 digests. The extra survey is the deployed sf-bay-delta.seabed.pmtiles surface. The additional records come from [NOAA CO-OPS](https://api.tidesandcurrents.noaa.gov/api/prod/) and [USGS Water Data](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous). The new_window script records the queries.
- Use the project Python environment and native fdmr_py extension with the survey dependencies in tools/seabed.py. Keep Git history through a7d7dea for the ungated control. Run python tools/validation/scorecard_20261225/second/run_second.py. The optional groups are kept, bay, chloride, fish, puget, strait, newyork and tracer.
- Run python tools/validation/scorecard_20261225/second/verify_results.py to check the results. With FDMR_RESULTS unset it checks the committed evidence. Checks cover reproducibility, timestamps, common samples, signs, closed flows and conservative budgets. They do not assign grades.
