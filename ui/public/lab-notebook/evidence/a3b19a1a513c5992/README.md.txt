# Salt rebound and nearshore waves · 25 December 2026

Benicia’s improved salt rebound passed both independent tests. Rotterdam’s chloride peaks improved at the expense of timing and vertical structure. Waves raised both Raritan Bay crests and left the higher one on the wrong side of the bay.

## Decisions

| Scorecard row | Result | Decision |
| --- | --- | --- |
| Amber · Rotterdam | Deep peak error fell 1.9% over 217 tides. Timing error rose by 5.4 minutes. | Keep the previous replay. |
| Amber · Benicia | Deep error fell 10.1% across 19 periods and 17.0% over the final five flood days. | Promote the historical replay. |
| Amber · Hurricane Sandy | Waves raised Keansburg by 5.8 cm and South Amboy by 4.7 cm on the finer grid with the Sandy Hook correction. | Keep the current storm model. |

The [protocol](protocol.md) fixed the checks before simulation. All 34 salt controls matched the [previous review](../tenth/README.md) exactly. We repeated both selected salt comparisons, including the two new California periods, and verified the scores against the archived readings. The scorecard remains 18 green, 8 amber and 0 red. The historical selection changes future benchmark comparisons. The live forecast model is unchanged.

RMSE means root mean square error. MAE means mean absolute error. Pooled scores give each valid observation equal weight. The five-day subset of the flood counts only once. The two new periods give a limited check after a large development search.

## Rotterdam · Where the salt goes

The model conserves salt across its three boundaries and storage. The Oude Maas changes roles between events. In May 2025 the mouth supplied a net 1,394 salinity units times m³/s and the Oude Maas exported 1,349 in the same units. In September 2014 the branch supplied 423 and the mouth exported 2,212 as the estuary lost stored salt. These are modeled net fluxes over eight scoring days. They do not establish that the split is correct.

In September the modeled mean bottom chloride dropped from 1,798 mg/L about 12 km inland to 592 at the junction and 164 in the Lekhaven cell. In May the corresponding values were 8,127, 5,154 and 1,266. We tested mixing near slack water, layer collapse, branch salinity and harbour entrances while retaining the mapped storage volume.

| Deep chloride at Lekhaven | Previous | Lowest peak MAE in development |
| --- | --- | --- |
| Mean absolute error over 217 peaks | 1,119 mg/L | 1,098 mg/L |
| September 2014 · 13 peaks | 1,456 mg/L | 1,454 mg/L |
| May 2025 · 8 peaks | 2,318 mg/L | 2,068 mg/L |
| Mean modeled peak against 2,395 measured | 1,303 mg/L | 1,326 mg/L |
| Mean absolute timing error | 113 min | 119 min |
| Upper, middle and lower RMSE | 568, 655 and 749 mg/L | 556, 658 and 744 mg/L |
| Vertical difference RMSE | 506 mg/L | 513 mg/L |

The [trial](nl_selection.md) increased exchange near slack where the water was stratified. It beat 68 of 68 original comparisons and 43 of 68 previous ones. It underestimated 193 of 217 [Rijkswaterstaat](https://waterinfo.rws.nl/) peaks. None of eight complete trials qualified. We also screened 52 variants on subsets. All nine narrower harbour entrance tests worsened September peak error. The two reserved windows stay unopened. The next discriminating check is measured flow and chloride transport on both sides of the junction. Lake 658 whitefish recovery is a separate test.

## Benicia · Deep water returning after the flood

On 14 February 2024 the previous model left less than 1 m² in the deepest layer for 49, 54 and 24 of 96 samples in three consecutive San Pablo Bay sections. The water column remained wet. When the bottom layer thinned to almost nothing, little salt could move through it. The [new replay](bay_selection.md) keeps a minimum area for this layer using local depth and width. It moves the salt already present with the water it transfers. All three sections stayed open throughout the day.

In Carquinez Strait the replay suppresses extra upper mixing when the surface flows seaward over a landward bottom current. Those changes alone raised upper sensor RMSE. Moving the starting salt front 6 km seaward to 40.5 km helped correct that bias. This position was calibrated on the 17 development periods. The model still runs four days before scoring begins. We froze the choice before collecting the [two independent periods](coverage.md).

| Conductivity at the Benicia bridge | Previous | Promoted |
| --- | --- | --- |
| Development · 17 periods at depth | 8,452 µS/cm | 7,647 µS/cm |
| December 2022 validation · deep RMSE | 3,528 µS/cm | 3,192 µS/cm |
| August 2025 validation · deep RMSE | 5,623 µS/cm | 3,600 µS/cm |
| All 19 periods · deep RMSE | 8,141 µS/cm | 7,320 µS/cm |
| Upper and vertical difference RMSE | 5,527 and 4,675 µS/cm | 5,364 and 4,103 µS/cm |
| Mean absolute period bias at depth | 5,396 µS/cm | 4,161 µS/cm |
| February 2024 · last five days at depth | 2,011 µS/cm | 1,670 µS/cm |
| Ebb · 171 readings | 2,121 µS/cm | 2,060 µS/cm |
| Flood tide · 309 readings | 1,948 µS/cm | 1,408 µS/cm |
| Final day mean against 2,156 measured | 670 µS/cm | 2,678 µS/cm |
| Final day peak against 10,500 measured | 1,137 µS/cm | 6,796 µS/cm |

At the [USGS bridge gauge](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) peak at 15:00 UTC, the model rose from 1,100 to 6,743 µS/cm. Its own peak was 15 minutes late and 35% low. The final day mean is now 522 µS/cm high. Deep RMSE fell in all 19 periods. The trial beat 60 of 60 original and 53 of 60 previous comparisons. The largest upper regression was 384 µS/cm in spring 2025. The vertical difference error rose by 211 µS/cm in June 2025. Only one of four full trials passed. We screened another 45 on subsets. Port Chicago water levels remain a separate check.

## Raritan Bay · Wave amplification during Sandy

We applied the force from wave radiation stress inside the two-dimensional momentum equations. Local wind waves grow over open water following the [USACE fetch relation](https://www.poa.usace.army.mil/Portals/34/docs/civilworks/publicreview/HomerNavImprovements/AppendixAHydraulicsandHydrology.pdf#page=46). Offshore height, direction and period come from [NDBC buoy 44065](https://www.ndbc.noaa.gov/station_page.php?station=44065). Wave energy travels across wet cells with depth-dependent group velocity. Dry ridges block it. The larger of the local and incoming energies sets the [radiation stress](https://csdms.colorado.edu/w/images/Erdc-chl-sr-01-11.pdf#page=19) so overlapping wind seas are counted once. Wave height never enters the station scores.

| Sandy storm tide on NAVD 88 | Keansburg | South Amboy | South Amboy minus Keansburg |
| --- | --- | --- | --- |
| USGS crests | 4.206 m | 4.087 m | −11.9 cm |
| Wave-free · 372 m | 3.842 m | 4.086 m | +24.5 cm |
| Local wind waves · 372 m | 3.828 m | 4.063 m | +23.5 cm |
| Incoming waves · 372 m | 3.909 m | 4.155 m | +24.6 cm |
| Both wave sources · 372 m | 3.903 m | 4.136 m | +23.3 cm |
| Wave-free · 233 m | 3.858 m | 4.091 m | +23.3 cm |
| Both wave sources · 233 m | 3.916 m | 4.138 m | +22.2 cm |

The differences use separate maxima from the [USGS crest table](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24). Each simulation in the table uses the same method to correct the offshore level from Sandy Hook. Neither validation gauge drives the correction. On the fine grid Keansburg remained 29 cm low and 12 minutes early. South Amboy was 5 cm high and 12 minutes late. Its paired RMSE worsened from 16.5 to 17.5 cm. Halving the time step on the coarse grid changed both crests by less than 1 mm. Reducing the height limit from 60% to 45% of water depth left the order reversed.

Holding the offshore levels fixed instead shows why the boundary matters. Adding waves to the 233 m grid then raised Keansburg from 3.875 to 4.141 m, only 6.6 cm low and six minutes late. South Amboy rose from 4.091 to 4.325 m, 24 cm high and 24 minutes late. Sandy Hook RMSE reached 25.7 cm compared with 7.9 cm when corrected. No case reversed the order. Sandy Hook failed before the crest and its continuation is uncertain. Separating the incoming water level from wave setup is the next priority. Relative volume imbalance was below 1 in 10¹³ across all 12 runs.

The wave fields update every six minutes with a single direction per source, a representative 10 km fetch for local period and no refraction or diffraction. The fine-grid Keansburg probe lies 896 m from the gauge. Moving to the nearer shallow cell still left the crest 29 cm low. Errors at six independent [temporary gauges](https://pubs.usgs.gov/of/2013/1043/downloads/Table3_Sandy.xlsx) ranged from 96 cm low to 55 cm high. We excluded wave-height instruments. Keansburg lacks 220 of 421 digital samples. The [published plot](https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43) remains unscored.

The December 2022 test passed at Keansburg with a crest 8.4 cm high and 12 minutes early. January 2024 failed with a crest 13.7 cm high and a rising shoulder 35 minutes late. These results do not support changing the storm model.

## Reproduction

- Run `python verify11.py` here with assertions enabled to reproduce the [decisions](evidence/decisions.json) from the archived scores and observation traces. This step uses only the standard library.
- For simulations use the previous environment and extract the archives in [inputs.json](inputs.json). Set FDMR_EVIDENCE_ROOT to the absolute checks-data directory and FDMR_RESULTS to a fresh absolute output directory. The gauge collection step is separate.
- Run `python run_eleventh.py` for the manifest or append `bay`, `nl` or `sandy` for one region. FDMR_JOBS controls concurrency. Run `python run_eleventh.py test` with the archived results for the physics checks and offline decisions.
- Run `python run_eleventh.py preferred benicia aug25bay` or `python run_eleventh.py preferred rotterdam sep14nl` to reproduce a selected historical replay. The archive keeps all trial scores and the full time series for the two detailed comparisons.
