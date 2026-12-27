# Nearshore waves and salt transport · 25 December 2026

Benicia’s new mixing method reduced deep-water errors in all nine fortnights, including two periods reserved for validation. It becomes the preferred historical replay. Rotterdam still misses the changing salt contrast between depths. Local waves did little to raise Sandy’s modeled peak at Keansburg. Live forecasts are unchanged.

## Decisions

| Scorecard row | Main result | Decision |
| --- | --- | --- |
| Amber · Hurricane Sandy | Keansburg’s peak was 27 cm low on the main grid and 26 cm low on the finer grid. South Amboy was about 33 cm high. | Keep the storm benchmark. The crest record is incomplete and both height errors exceed 10 cm. |
| Amber · Rotterdam | All six full trials reduced errors at each depth. All six increased error in the time-varying difference between depths. | Keep the previous harbour replay. The new Dutch periods remain reserved. |
| Amber · Benicia | Deep conductivity error fell from 10,416 to 9,838 µS/cm across nine fortnights. Late flood error fell from 3,581 to 3,312 µS/cm. | Promote the historical mixing method. The last day still has too much deep salt. |

The [protocol](protocol.md) compares each candidate with the [previous review](../fifth/README.md) and its original controls. All errors below are root mean square errors unless indicated. Pooled errors weight each simultaneous reading equally. Overlapping flood subsets are excluded from the pooled statistics. The 26 scorecard rows stay at 18 green and 8 amber. Port Chicago tide timing and Lake 658 recovery remain separate open questions.

## Keansburg · Hurricane Sandy

We traced wind waves through Raritan Bay, starting from submerged cells and following [GMRT bathymetry](https://www.gmrt.org/services/GridServer?minlongitude=-74.31&maxlongitude=-73.97&minlatitude=40.385&maxlatitude=40.61&format=geotiff&resolution=high&layer=topo) to the two gauges. The Keansburg transect covers 1.37 km on the main grid. The earlier sensitivity applied the same offshore fraction everywhere and missed other storms. This trial accounts for shelter, wave direction and the local water depth at each six-minute step.

| Location and event | Paired readings | Signed height error | Peak timing | Paired error |
| --- | --- | --- | --- | --- |
| Keansburg · Sandy | 201 of 421 | −27.5 cm | 6 min early | 18.56 cm |
| Keansburg · finer grid | 201 of 421 | −26.0 cm | 12 min early | 19.11 cm |
| South Amboy · Sandy | 210 of 421 | +32.5 cm | On time | 18.80 cm |
| South Amboy · finer grid | 210 of 421 | +32.8 cm | On time | 19.27 cm |
| Keansburg · Dec 2022 | 1,441 | +8.2 cm | 6 min early | 7.30 cm |
| Keansburg · Jan 2024 | 1,921 | +10.2 cm | 18 min early | 6.73 cm |

The [USGS station catalogue](https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata/items?f=json&monitoring_location_id=USGS-01407081&limit=100) lists one continuous water-level series. There are 240 missing six-minute readings between 03:54 UTC on October 29 and 04:00 UTC on October 30. The [published peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) of 4.206 m at 00:54 UTC on October 30 is a separate check. We never filled the crest gap. The timing of the rising and falling crossings 20 cm below it remains unverified.

The main grid uses 372 m cells and 24 directions. The sensitivity run uses 233 m cells and 48 directions. Only two rays reached the open ocean on the main Keansburg grid. We estimated the local wind sea using [fetch and depth limited growth](https://repository.library.noaa.gov/view/noaa/1595/noaa_1595_DS1.pdf#page=192) from Robbins Reef winds. Sheltered directions exclude incoming [buoy 44065 waves](https://www.ndbc.noaa.gov/station_page.php?station=44065). In open directions we use the larger energy estimate to avoid counting waves twice.

The model conserves incoming energy flux normal to the transect between breaking points, applies refraction and converts [radiation stress gradients](https://geo.libretexts.org/Bookshelves/Oceanography/Coastal_Dynamics_%28Bosboom_and_Stive%29/05%3A_Coastal_hydrodynamics/5.05%3A_Wave-induced_set-up_and_currents/5.5.4%3A_Cross-shore_balance-wave_set-up_and_set-down) to changes in still-water level. It tests breaking limits of 0.45, 0.60 and 0.78 times water depth. This is a steady transect approximation. It omits diffraction, individual wave runup, and feedback into the bay circulation.

At the modeled Keansburg crest the estimated significant wave height was 1.09 m in about 4 m of water. The local correction was −2 mm. Changing the breaking limit did little at that time. Waves can still break closer to the moving shoreline. At low water we retain the submerged grid level wherever any transect point has 15 cm of water or less. This occurred at 64 of 421 Sandy times at Keansburg. Those steps cannot validate shoreline waves. The results point to a need for better inlet and spatial surge data before assigning the missing height to wave setup.

## Rotterdam · Salt intrusion

The earlier model used one shallow chloride reading throughout the Oude Maas inflow. We tested separate measurements at 2.5, 4.5 and 9 m below NAP. Where only two depths were available we interpolated the middle concentration. Where the deep record was absent we used the deepest available measurement. We also traced the channel another 512 m to the projected Spijkenisse water-level station. The bridge chloride station is still several hundred metres away.

| Nine-period replay | Upper mg/L | Middle mg/L | Lower mg/L | Lower minus upper mg/L |
| --- | --- | --- | --- | --- |
| Previous harbour model | 722.4 | 757.2 | 985.6 | 553.5 |
| Layered inflow | 713.5 | 748.9 | 964.5 | 567.1 |
| Layered inflow and extended channel | 716.4 | 747.3 | 958.3 | 564.4 |
| Tapered inlet slope | 608.0 | 666.5 | 809.3 | 723.9 |
| Tapered slope and extended channel | 586.1 | 621.1 | 761.1 | 684.3 |
| Tapered slope, extended channel and layer energy | 622.3 | 643.3 | 836.7 | 608.5 |
| Cross-section averages | 683.6 | 696.9 | 904.0 | 575.5 |

The most effective trial at each separate height continued the inlet salinity slope below the 9 m sensor and let it decay to zero over one sensor spacing. It also extended the channel. In August 2025 the mean vertical difference rose from 54 to 199 mg/L against 317 measured. Its paired difference error fell from 440 to 416 mg/L. In July 2025 the trial overshot the difference, averaging 1,120 against 820 measured. Its difference error rose from 989 to 1,353 mg/L. The mean absolute bias of the difference across windows fell from 177 to 110 mg/L, yet the tidal excursions grew too large.

The other five screening methods tested upper-layer protection, that protection with measured side layers, midpoint boundaries, untapered deep extrapolation, and layer energy without extrapolation. Each has three recorded windows. The four earlier data gaps remain excluded. No full candidate met the development criteria. The proposed October 2024 and September 2025 checks were left unopened. The next useful observation is a deep inlet profile below 9 m paired with an independent measure of how fast the salt front moves.

## Benicia · Deep salt rebound

Opposing currents in the three layers can cancel in a depth average. Squaring that average understated the energy available for mixing. The new method averages squared layer velocities by wetted area at each face and then takes the root mean square speed over the faces. It retains the whole-column density limit at the upper interface, surveyed channel, fixed sensor elevations, shoal salt inventory and four-day warm-up. The [Benicia instrument](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) supplies evaluation data only.

| Scored dates | Deep pairs | Original µS/cm | Previous µS/cm | Energy µS/cm |
| --- | --- | --- | --- | --- |
| 1–14 Feb 2024 | 1,344 | 12,838 | 9,551 | 9,109 |
| 10–14 Feb 2024 · subset | 480 | 19,468 | 3,581 | 3,312 |
| 23 Nov–6 Dec 2026 | 1,341 | 10,701 | 8,370 | 7,839 |
| 5–18 Apr 2025 | 1,342 | 27,484 | 17,815 | 17,335 |
| 5–18 Jul 2025 | 1,277 | 7,941 | 7,706 | 7,100 |
| 9–22 Jan 2025 | 1,344 | 14,497 | 14,353 | 12,952 |
| 5–18 Oct 2024 | 1,342 | 10,168 | 9,471 | 8,594 |
| 5–18 Feb 2025 | 1,344 | 23,826 | 6,632 | 6,199 |
| 14–27 Mar 2023 · new | 1,344 | 21,700 | 4,388 | 4,344 |
| 9–22 Oct 2025 · new | 1,344 | 12,048 | 8,786 | 8,643 |

The [selection](benicia.md) was frozen before loading either new window. The method improved all 30 comparisons against the original control and 25 against the previous preferred method. Pooled upper error fell from 6,777 to 6,755 µS/cm and paired difference error from 5,222 to 4,758. Over the last five flood days the upper error rose from 989 to 1,001, while the difference error fell from 3,075 to 2,718. The deep errors from the two other late-flood trials were 3,557 using bed velocity and 3,565 using surveyed interface widths.

Over the final five days the deep maximum fell from 20,015 to 17,896 µS/cm against 12,200 observed. The final daily mean fell from 5,585 to 5,411 against 2,156. The remaining rebound is substantial. The tests check local vertical mixing, remapping and 8,640 conservative shoal exchanges per run. They do not establish a forecast lead time.

## Reproduction

- The [decision file](evidence/decisions.json) records the full methods, screened alternatives and rejection reasons. Run `python decide.py` in this folder with FDMR_RESULTS unset to check the [archived scores](evidence/) and chart samples without the native solver.
- Extract the six archives in [inputs.json](inputs.json) under the same checks-data directory. Use the [previous review](../fifth/README.md) environment. The new archive contains 16 USGS and NOAA snapshots plus the Keansburg station catalogue. The collector is fresh.py. Versioned replays should use the archived observations.
- Set FDMR_EVIDENCE_ROOT to the absolute checks-data path and FDMR_RESULTS to an empty output directory. Run `python run_sixth.py` for the full replay or select groups benicia, rotterdam, alternatives, sandy and traces. Set FDMR_JOBS for parallel workers. The coastal run writes intermediate arrays to the output cache. The earlier controls remain in the fourth and fifth reviews.
- Run `python run_sixth.py test` for regression checks. Use `python run_sixth.py preferred benicia flood`, `python run_sixth.py preferred benicia oct25` or `python run_sixth.py preferred rotterdam aug25` to exercise the historical defaults. The live engine and operational forecast series are unchanged.
