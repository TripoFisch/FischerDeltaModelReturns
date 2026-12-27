# Surge propagation and tidal salt transport · 25 December 2026

Rotterdam’s new salt transport method passed both usable validation periods and becomes the preferred historical replay. Benicia improved at depth but missed one upper-sensor check. The expanded New York Harbor model still puts Sandy’s peak too low at Keansburg and too high at South Amboy. Live forecasts are unchanged.

## Decisions

| Scorecard row | Finding | Decision |
| --- | --- | --- |
| Amber · Hurricane Sandy | On the finer grid, Keansburg was 17 cm low and South Amboy 37 cm high. Flooding the banks left both about 23 cm off. | Keep the previous storm replay. The height limit is 10 cm and the Keansburg crest record has a gap. |
| Amber · Rotterdam | Error in the difference between deep and upper chloride fell from 719 to 640 mg/L over 11 periods. | Promote the new historical method. The timing of salt pulses is still uncertain. Lake 658 whitefish remains unresolved. |
| Amber · Benicia | Five-day deep error fell from 3,312 to 2,324 µS/cm. February 2026 upper error exceeded the original control by 354 µS/cm. | Keep the previous energy replay. Retain the new experiment for investigation. Port Chicago timing remains open. |

The [protocol](protocol.md) compares new results with the [previous review](../sixth/README.md) and the original controls. Errors are root mean square errors unless stated otherwise. Pools weight each simultaneous reading equally and exclude overlapping subsets. All three rows stay amber. The scorecard remains at 18 green, 8 amber and 0 red.

## Keansburg · Inlet geometry and surge propagation

The previous coastal cut closed the Narrows. We extended the [depth grid](https://www.gmrt.org/services/GridServer?minlongitude=-74.39&maxlongitude=-73.90&minlatitude=40.385&maxlatitude=40.708&format=geotiff&resolution=high&layer=topo) to the Battery, moved the Atlantic opening east of the Sandy Hook peninsula, and tested [NOAA Battery levels](https://tidesandcurrents.noaa.gov/stationhome.html?id=8518750) and [Raritan flow](https://waterdata.usgs.gov/monitoring-location/USGS-01403060/) separately. The signed errors below compare each event peak with the gauge. Negative times mean early.

| Sandy configuration | Keansburg height | Peak time | South Amboy height | Peak time |
| --- | --- | --- | --- | --- |
| Expanded inlet, Narrows closed | −14.1 cm | −6 min | +41.1 cm | +6 min |
| Narrows open | −19.2 cm | −6 min | +38.0 cm | +6 min |
| Open with river, 372 m cells | −19.2 cm | −6 min | +38.0 cm | +6 min |
| Open with river, 233 m cells | −17.0 cm | −6 min | +37.3 cm | +6 min |
| Floodable banks, 372 m cells | −23.9 cm | −6 min | +25.8 cm | +12 min |
| Floodable banks, 233 m cells | −23.4 cm | −6 min | +23.4 cm | +12 min |
| Offshore level inferred from Sandy Hook | −36.8 cm | −18 min | +27.1 cm | 0 min |

On the 372 m river run, the prescribed sea level peaked at 00:18 UTC on 30 October 2012, the simulated Sandy Hook station at 00:30 and the mid-bay point at 00:42. Both grading sites peaked at 00:48. The model can reproduce much of the timing while exaggerating the increase toward South Amboy. Adding river flow shifted the peaks by less than a millimetre.

The finer floodable grid brought the Keansburg sampling point within 167 m of the gauge. Its crest was 24.5 cm low. That cell sometimes dries, so we kept the submerged point 896 m away for the main comparison. Changing the sampling distance alone cannot explain the missing height. These are local-inertia experiments with approximate wetting and no added wave correction.

We also estimated the offshore boundary from the mismatch at Sandy Hook alone, using the 12.9 minute travel time computed from depth. The corrected December 2022 Keansburg peak passed at 1.8 cm high and 12 minutes early. January 2024 was 10.4 cm high and 42 minutes early. This inverse calculation uses later observations and the existing reconstructed Sandy Hook outage. It is only suitable for historical experiments.

The [USGS peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) at Keansburg was 4.206 m at 00:54 UTC. We left 240 missing readings blank. The rise and fall around the crest cannot be verified. The unchanged masks retained 201 Keansburg and 210 South Amboy readings. The six additional South Amboy measurements without paired wind data are displayed but excluded from scoring.

## Rotterdam · Salt-front propagation

The native solver interprets 220 as a dispersion length in metres. The [earlier report](../fifth/README.md) described it as a constant diffusivity in m²/s. The actual mixing varies with discharge and can nearly stop in a slow layer even while denser water is advancing underneath fresher water.

The [selected method](nl_selection.md) uses the simulated density contrast on each side of an internal face to estimate a speed for residual spreading. The speed scale follows the [two-layer internal wave relation](https://oceanrep.geomar.de/id/eprint/52876/1/K%C3%A4mpf2009_Book_OceanModellingForBeginners.pdf#page=99) with two equal depths. The use of this scale for dispersion is experimental. We add only the exchange above the native flow, limit the volume available at junctions and move equal amounts of salt out of one cell and into its neighbour. The method adds no salt at the boundary.

| Error in mg/L | Previous | Selected |
| --- | --- | --- |
| All periods · upper | 761.8 | 721.1 |
| All periods · middle | 833.8 | 787.9 |
| All periods · lower | 1,055.4 | 963.0 |
| All periods · lower minus upper | 718.8 | 639.7 |
| Nine development periods · difference | 553.5 | 544.6 |
| October 2023 validation · difference | 784.2 | 669.1 |
| September 2025 validation · difference | 1,518.8 | 1,175.4 |

The new method beat the original control in 44 of 44 comparisons and the prior preferred replay in 38. We checked 29 full variants and 12 shorter alternatives. Only one cleared all development checks. A constant diffusivity improved pooled deep error substantially but lost to the original at two depths in Storm Pia. Separating the 56,363 m² [Lekhaven basin](https://essay.utwente.nl/fileshare/file/79687/Linneman%2C%20R.%201124927%20_openbaar.pdf#page=67) from the existing city pool without adding storage delayed many peaks too far.

Two of the three inlet records at Hoek van Holland were missing throughout the planned October 2024 test. All 1,441 values at both 4.5 and 9 m below NAP had quality code 99. The [coverage amendment](coverage.md) recorded the outage and the same dates in 2023 before collecting those data. We kept September 2025 and changed no model settings. October 2024 remains unscored alongside four earlier exclusions.

Over 142 complete tidal cycles, the mean absolute difference in the timing of the lower chloride maximum fell from 151 to 145 minutes. It increased from 107 to 123 minutes in September 2025. A peak can fall at a cycle edge when chloride is nearly flat. This diagnostic does not establish accurate arrival times. In August 2025 the mean vertical difference increased only from 54 to 61 mg/L against 317 measured.

## Benicia · Tidal flushing

The [selected trial](bay_selection.md) uses surveyed changes in channel area to resist flow. It removes curvature losses from synthetic bend angles through the surveyed reach. The mixing calculation adds the variance of layer speeds to the previous mean squared speed to represent shear. We tested nine methods over the full nine-period development set, plus three flood screens. The table shows the frozen trial against the preferred energy replay.

| Conductivity error in µS/cm | Previous | Trial |
| --- | --- | --- |
| All 11 fortnights · upper | 6,959 | 6,556 |
| All 11 fortnights · deep | 10,446 | 9,053 |
| All 11 fortnights · deep minus upper | 5,366 | 4,552 |
| Last five flood days · upper | 1,001 | 1,068 |
| Last five flood days · deep | 3,312 | 2,324 |
| April 2023 validation · deep | 12,235 | 9,766 |
| February 2026 validation · deep | 13,382 | 12,044 |
| February 2026 validation · upper | 9,238 | 8,779 |

At the [Benicia gauge](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/), the final flood day averaged 2,156 µS/cm at depth. The modeled mean fell from 5,411 to 3,024. During the 309 samples with landward bottom flow on the previous replay’s western face, deep error fell from 3,594 to 1,920. For the other 171 samples with seaward flow, error rose from 2,729 to 2,916. Both methods used the same time groups. At 23:45 UTC on February 14 the trial still gave 9,132 against 313 observed.

All six new comparisons improved on the previous replay. The trial beat the original in 35 of 36 comparisons. In February 2026 the original control had 8,425 µS/cm upper error. The trial exceeded it, so it did not qualify. The next issue to resolve is how quickly fresh water clears the upper layer and the deep channel on the ebb.

## Reproduction

- [Decisions](evidence/decisions.json) and [individual results](evidence/) include failed alternatives. Use Python with assertions enabled. Run `python verdict.py` here to check the evidence offline without the native solver.
- Use the [previous environment](../sixth/README.md) and the seven archives in [inputs.json](inputs.json). Set FDMR_EVIDENCE_ROOT to the extracted checks-data directory and FDMR_RESULTS to a new absolute output directory. The additional archive contains 37 public station snapshots and one GMRT grid. The committed times and input hashes identify this historical experiment.
- Run `python run_seventh.py` to regenerate the comparisons. FDMR_JOBS controls parallel processes. Use the release build of the fdmr_py extension from this repository, NumPy, SciPy, tifffile and Node. Run `python run_seventh.py test` to check the archive and regressions.
- Run `python run_seventh.py preferred rotterdam sep25` or `python run_seventh.py preferred benicia flood` for the approved replays. Historical results do not establish operational forecast accuracy.
