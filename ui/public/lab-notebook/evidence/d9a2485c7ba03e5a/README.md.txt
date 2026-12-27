# Salt peaks, seasonal retention and Sandy’s surge · 25 December 2026

Benicia’s new historical replay reduced deep conductivity error in all 15 periods. Rotterdam’s peak error fell by 2.5%, although all 26 new peaks remained too low. Raritan Bay still puts the higher storm tide on the wrong side of the bay. Live forecasts are unchanged.

## Decisions

| Scorecard row | Finding | Decision |
| --- | --- | --- |
| Amber · Rotterdam | Average deep peak error fell from 1,161 to 1,132 mg/L across 196 tides. | Promote the historical replay. The salt wedge is still too weak. |
| Amber · Benicia | Deep error fell from 10,379 to 8,788 µS/cm. Both new tests passed. | Promote the historical replay. The last flood day was too fresh. |
| Amber · Hurricane Sandy | South Amboy peaked 12 cm below Keansburg in the observations and 22 cm above in the fine-grid momentum trial. | Hold. Neither the spatial order nor the timing at South Amboy passed. |

The [protocol](protocol.md) was committed before the trials. We compared the [previous replays](../eighth/README.md) with each new method at the same times and depths, using the same original controls. The scorecard remains at 18 green, 8 amber and 0 red. Errors are root mean square errors (RMSE) unless marked as mean absolute error (MAE). Pooled RMSE weights every valid reading equally. Development includes the earlier validation periods. This round uses two additional periods per estuary. None of the scored gauges set the boundary conditions.

## Rotterdam · How much chloride reaches Lekhaven

The previous replay underestimated 145 of 170 deep peaks. At the seaward boundary the deepest measured chloride value is at 9 m below datum. Extrapolating the measured gradient farther down raised peaks, but several trials made the vertical contrast worse. We also tested channel width, stratification, friction and shear. Two of nine full trials passed development. Another 27 were screened on shorter sets.

The [selected trial](nl_selection.md) increases the mixing length multiplying the magnitude of the layer flow from 220 to 330 m. Faster currents now exchange more salt between neighbouring cells in either direction. The separate correction for internal waves at slack water stays in place. The coefficient is calibrated. It cannot establish how much of the real transport comes from lateral currents. The boundary profile, harbour storage, side branch, vertical mixing and sensor elevations are unchanged.

| Chloride comparison | Previous | Promoted |
| --- | --- | --- |
| Development · 170 peak MAE | 1,172 mg/L | 1,141 mg/L |
| June 2024 · 14 peak MAE | 435 mg/L | 432 mg/L |
| November 2025 · 14 peak MAE | 1,647 mg/L | 1,615 mg/L |
| August 2023 validation · 12 peak MAE | 888 mg/L | 870 mg/L |
| March 2025 validation · 14 peak MAE | 1,256 mg/L | 1,251 mg/L |
| All 196 tides · peak MAE | 1,161 mg/L | 1,132 mg/L |
| All 196 tides · timing MAE | 126 min | 120 min |
| Upper, middle, lower RMSE | 622, 694, 805 mg/L | 585, 667, 772 mg/L |
| Lower minus upper RMSE | 515 mg/L | 511 mg/L |

The trial beat all 60 original scores and 44 of 60 previous scores. Peak timing uses each complete low-water interval at the mouth, including flat peaks. The new timing errors averaged 204 minutes in August 2023 and 198 minutes in March 2025. The [Rijkswaterstaat observations](https://waterinfo.rws.nl/) show an average peak of 2,372 mg/L over the 196 tides. The new method reached 1,265 mg/L and undershot 170 times. The measured August side branch lacked a middle sensor, so the previous interpolation between depths was retained. The separate Lake 658 test remains unresolved.

## Benicia · Where the estuary retains salt

The previous replay added vertical mixing in Carquinez Strait and stopped it at the edge of the surveyed reach. Extending the same stirring across the full corridor reduced much of the seasonal bias but made September 2025 and the flood’s ebb samples worse. Only one of eight full trials met the development checks. Another 39 were screened on subsets.

The [selected trial](bay_selection.md) combines the previous survey and ebb experiment with mixing in the nine San Pablo Bay approach cells. It uses the balance of tidal mixing and freshwater buoyancy described by the [estuarine Richardson number](https://19january2021snapshot.epa.gov/sites/static/files/2019-12/documents/technical-guidance-wasteload-allocations-book3part1.pdf#page=70). The instantaneous weighting is an experimental adaptation. It compares reduced gravity times trailing net inflow with hydraulic width times the cubed magnitude of the depth-mean current. Only the positive fraction left after subtracting the buoyancy term powers extra stirring. Each exchange moves equal amounts of salt out of one layer and into the other. The existing model still assumes 145 m³/s of exports.

| Conductivity comparison | Previous | Promoted |
| --- | --- | --- |
| March 2022 · deep | 12,687 µS/cm | 11,060 µS/cm |
| September 2025 · deep | 4,416 µS/cm | 4,281 µS/cm |
| February 2024 · ebb | 2,729 µS/cm | 2,425 µS/cm |
| February 2024 · flood tide | 3,594 µS/cm | 2,062 µS/cm |
| May 2023 validation · deep | 13,601 µS/cm | 12,081 µS/cm |
| November 2025 validation · deep | 7,117 µS/cm | 4,169 µS/cm |
| All 15 periods · upper | 7,285 µS/cm | 6,061 µS/cm |
| All 15 periods · deep | 10,379 µS/cm | 8,788 µS/cm |
| All 15 periods · deep minus upper | 5,225 µS/cm | 4,789 µS/cm |
| Mean absolute deep period bias | 7,818 µS/cm | 6,120 µS/cm |

A [Golden Gate outage](coverage.md) exceeded the six-hour limit in May 2024. We retained the failed inputs and used May 2023 as planned. The trial beat 48 of 48 original scores and 41 of 48 previous scores. The last five days of the February 2024 flood count separately for the 48 comparisons and only once in pooled scores. The 171 ebb and 309 flood samples use the previous replay’s bottom velocity at the west face. The [USGS bridge gauge](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) averaged 2,156 µS/cm at depth on the last day. The model changed from 5,411 to 524. September’s upper and vertical difference errors increased. Port Chicago water levels remain a separate test.

## Raritan Bay · Which crest was higher

The [USGS crest table](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) places both stations on NAVD 88. The comparison uses total storm tide, including the astronomical tide. Keansburg peaked at 4.206 m at 00:54 UTC on 30 October 2012. South Amboy reached 4.087 m 12 minutes earlier. Comparing the two separate maxima gives a difference of −11.9 cm for South Amboy minus Keansburg.

| Sandy experiment | Keansburg | South Amboy | Difference |
| --- | --- | --- | --- |
| Previous fine grid | 3.967 m | 4.299 m | +33.2 cm |
| No local wind · 372 m | 3.684 m | 3.809 m | +12.5 cm |
| East–west stress only · 372 m | 3.966 m | 4.299 m | +33.3 cm |
| North–south stress only · 372 m | 3.673 m | 3.805 m | +13.2 cm |
| Spatial wind, pressure and rotation · 233 m | 3.846 m | 4.088 m | +24.2 cm |
| Also transport momentum · 233 m | 3.822 m | 4.040 m | +21.8 cm |
| Measured | 4.206 m | 4.087 m | −11.9 cm |

East–west wind stress adds about 21 cm to the modeled difference on the coarse grid. The reversal persists with local wind switched off. We retained the earlier offshore water level, Battery and river forcing, terrain, storage and partial openings. We added Coriolis acceleration and a pressure gradient fitted to three coastal barometers and [buoy 44065](https://www.ndbc.noaa.gov/station_history.php?station=44065). The spatial case interpolates stress from the buoy, Robbins Reef and Bergen Point. Exposure and instrument height differ. The velocity trial uses first-order upwind advection on staggered faces. Water fluxes are shared and volume is checked. This does not enforce a complete momentum budget at drying banks.

Spatial wind with pressure and rotation put South Amboy within 1 mm of its peak but 18 minutes late. Keansburg was 36 cm low. Adding advection left Keansburg 38 cm low and South Amboy 5 cm low, still 18 minutes late. Halving the coarse time step changed both peak heights by less than 1 mm. The separate December 2022 and January 2024 rotation and advection tests at Keansburg were each 8.7 cm high. December missed the paired RMSE check and January was 30 minutes late.

The [published USGS hydrograph, figure 18A](https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43) covers the crest missing from the digital series. We read the plotted blue path on its printed time and elevation axes. It gives a peak near 4.20 m and agrees within 1.6 cm RMSE over 201 available readings. At 00:54 UTC it places South Amboy about 13 cm below Keansburg while the fine advection trial places it 21 cm above. The plotted points can be 24 minutes apart. We kept all 220 missing digital samples blank and excluded the plot from the validation scores. No storm experiment passed.

## Reproduction

- Run `python recheck.py` here with assertions enabled to verify the [decisions](evidence/decisions.json) using the standard library and archived results.
- For simulations follow the [environment instructions](../eighth/README.md) and extract the archives in [inputs.json](inputs.json). Set FDMR_EVIDENCE_ROOT to the absolute checks-data directory and FDMR_RESULTS to a fresh absolute directory. The figure diagnostic uses pypdf 6.16.1 and a pinned USGS report. Station collection is separate from the replays.
- Run `python run_ninth.py` for the complete manifest, with FDMR_JOBS controlling parallel processes. Then run `python run_ninth.py test` for the physics checks and decision tests.
- Use `python run_ninth.py preferred rotterdam mar25nl` and `python run_ninth.py preferred benicia nov25bay` to run the promoted historical methods. Neither promotion establishes live forecast accuracy.
