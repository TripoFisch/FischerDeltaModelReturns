# Floodplain storage and tidal timing · 25 December 2026

Rotterdam’s new historical replay cut mean peak timing error from 145 to 113 minutes across 170 tides. It passed both reserved tests. Benicia flushed better during the February 2024 flood but left too much deep salt in both new tests. Raritan Bay still amplifies Sandy’s surge too much toward South Amboy. Live forecasts are unchanged.

## Decisions

| Scorecard row | Finding | Decision |
| --- | --- | --- |
| Amber · Hurricane Sandy | The finer grid put Keansburg 24 cm low and South Amboy 21 cm high. | Keep the earlier storm replay. Both miss the 10 cm height limit. |
| Amber · Rotterdam | The trial beat the original in 52 of 52 comparisons and the previous replay in 40. In the 28 reserved tides the timing error fell from 146 to 100 minutes. | Promote the historical replay. Timing still varies by event. Lake 658 remains unresolved. |
| Amber · Benicia | Ebb error fell 29% in the flood. Deep error rose in March 2022 and September 2025. | Retain the previous energy method. Port Chicago timing is a separate question. |

The [protocol](protocol.md) preserved the original controls and the [previous review](../seventh/README.md). The scorecard remains at 18 green, 8 amber and 0 red. Concentration and conductivity errors are root mean square errors (RMSE). Timing errors are mean absolute errors unless signed.

## Raritan Bay · Where the surge grows

We kept the same Atlantic, Battery and Raritan inputs. The previous calculation assigned each grid cell a single elevation. The trial integrates volume across the elevations of the underlying [GMRT terrain](https://www.gmrt.org/services/GridServer?minlongitude=-74.39&maxlongitude=-73.90&minlatitude=40.385&maxlatitude=40.708&format=geotiff&resolution=high&layer=topo) pixels. At each cell boundary it uses the higher of the two adjacent pixel elevations to compute how much of that opening carries flow. This follows the general [subgrid approach described by the US Army Corps of Engineers](https://www.hec.usace.army.mil/confluence/rasdocs/hecras/beta/technical-reference/hydraulic-property-tables). The solver still uses one water level per cell. It cannot resolve isolated depressions, individual barriers or storm drains within a cell.

| Sandy experiment | Peak storage | Keansburg height | Time | South Amboy height | Time |
| --- | --- | --- | --- | --- | --- |
| Volume only, 372 m | 274 million m³ | −23.8 cm | −6 min | +25.2 cm | +12 min |
| Volume and openings, 372 m | 310 million m³ | −25.4 cm | −6 min | +21.0 cm | +12 min |
| Volume and openings, 233 m | 317 million m³ | −23.9 cm | −6 min | +21.2 cm | +18 min |
| Two-component drag, 233 m | 310 million m³ | −24.4 cm | −6 min | +20.6 cm | +18 min |
| Spatial wind, 233 m | 299 million m³ | −34.4 cm | −6 min | +1.6 cm | +18 min |
| No wind, 372 m | 267 million m³ | −51.6 cm | −6 min | −27.0 cm | +18 min |

Storage counts simulated water over pixels at or above the terrain zero across the active domain, including tidal flats. It is sensitive to the elevation reference and is unverified. The finer grid peaked at 3.545 m at the modeled Hook, 3.967 m at Keansburg and 4.299 m at South Amboy. The latter two peaks differ by 33 cm in the wrong direction. The [published Keansburg peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) was 4.206 m and the paired South Amboy peak was 4.087 m. Halving the 372 m grid time step changed the two heights by less than a millimetre.

The spatial sensitivity interpolated stress from Robbins Reef, Bergen Point and [offshore buoy 44065](https://www.ndbc.noaa.gov/station_history.php?station=44065) by inverse squared distance. Their exposure and instrument heights can differ. Even this run missed South Amboy’s 15-minute limit. Using the regular wind and resolved openings, Keansburg peaked 10.8 cm high in December 2022 and 11.7 cm high in January 2024. The January peak was 30 minutes late.

The [Keansburg gauge](https://waterdata.usgs.gov/monitoring-location/USGS-01407081/) has 240 missing six-minute readings between October 29 at 03:54 and October 30 at 04:00 UTC. Of those, 220 fall inside the comparison. We left them blank. Only 201 Keansburg and 210 South Amboy values contribute to RMSE. No independent rise and fall check is possible at Keansburg.

## Rotterdam · Timing the deep salt pulse

The [selected method](nl_selection.md) distributes the existing city harbour storage over three river entrances. It extends the Oude Maas reach to its water-level station and uses bridge chloride at available depths. It integrates the sea profile over the inlet section and uses the modeled thickness of the upper and lower water masses when estimating the speed of internal waves. Mixing uses the energy of all three layers. No target readings or time shifts enter the forcing.

| Comparison | Previous | Selected |
| --- | --- | --- |
| 142 development tides | 145.1 min | 115.8 min |
| September 2025 subset | 123.1 min | 111.5 min |
| 28 reserved tides | 146.4 min | 100.4 min |
| All 170 tides | 145.3 min | 113.3 min |
| June 2024 validation · difference | 60.966 mg/L | 60.877 mg/L |
| November 2025 validation · difference | 322.5 mg/L | 289.2 mg/L |
| All 13 periods · upper | 687.6 mg/L | 651.9 mg/L |
| All 13 periods · middle | 749.3 mg/L | 725.4 mg/L |
| All 13 periods · lower | 919.8 mg/L | 838.7 mg/L |
| All 13 periods · lower minus upper | 595.3 mg/L | 544.9 mg/L |
| Mean absolute period bias in the difference | 178.8 mg/L | 171.7 mg/L |

Only one of 21 full experiments passed development. We also screened 57 alternatives on shorter sets. In the June test the difference improved by just 0.09 mg/L and each individual sensor was slightly worse than the previous method. At the side branch the middle record was unavailable in June. We estimated it between observed depths where possible and used the shallow value where deeper data were missing. November had almost complete depth coverage. The main boundary inputs were complete in both tests.

Peak time uses the maximum deep concentration within each complete tide, even when the series is nearly flat. First arrival is a separate question. Timing worsened in three of 13 periods. Mean error still exceeds an hour and a half. The October 2024 boundary outage and earlier exclusions remain unscored.

## Benicia · Flushing on the ebb

We placed surveyed sections at the same 2 km spacing as the model cells along the measured channel path, preserving the bridge location. The original samples were 1.45 to 2.24 km apart. We tested resistance around bends, contact widths and vertical exchange. The [frozen trial](bay_selection.md) suppresses extra upper stirring during seaward section flow. Native mixing and convective adjustment continue.

| Conductivity error at the bridge | Previous | Trial |
| --- | --- | --- |
| Ebb · 171 deep samples | 2,729 µS/cm | 1,930 µS/cm |
| Flood tide · 309 deep samples | 3,594 µS/cm | 1,718 µS/cm |
| Last five days · upper | 1,001 µS/cm | 979 µS/cm |
| Last five days · deep | 3,312 µS/cm | 1,796 µS/cm |
| February 2026 · upper | 9,238 µS/cm | 8,262 µS/cm |
| March 2022 validation · deep | 12,687 µS/cm | 14,766 µS/cm |
| September 2025 validation · deep | 4,416 µS/cm | 5,455 µS/cm |
| All 13 periods · deep | 10,305 µS/cm | 10,494 µS/cm |

The ebb and flood groups use the previous replay’s western bottom velocity over exactly the same five days. The [USGS bridge gauge](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) averaged 2,156 µS/cm at depth on the last day. The trial gave 1,174 and the previous replay 5,411. The trial beat all 36 original development results but only five of six new ones. Both new deep errors exceeded the current method. The improvements during the flood did not transfer.

A [9-hour 24-minute gap](coverage.md) at the Golden Gate made March 2024 unusable. We ran March 2023 separately because it overlaps an earlier benchmark by five scored days. Its deep error rose from 13,773 to 16,729 µS/cm. Only March 2022 and September 2025 enter the independent comparison.

## Reproduction

- Run `python recheck.py` here with assertions enabled to reconstruct the [decisions](evidence/decisions.json) from the [archived results](evidence/) using only the standard library.
- For solver runs use the [previous environment](../seventh/README.md) and extract the archives in [inputs.json](inputs.json). Set FDMR_EVIDENCE_ROOT to the absolute checks-data directory. Set FDMR_RESULTS to a fresh absolute output directory for new simulations. Without it, use the committed results for the offline checks.
- Run `python run_eighth.py` for all experiments. The optional FDMR_JOBS setting limits concurrent processes. Run `python run_eighth.py test` to check the physics fixtures, availability and decisions. The input collection step is separate, and replay does not refresh station data.
- For the preferred runs use `python run_eighth.py preferred rotterdam nov25nl` and `python run_eighth.py preferred benicia flood`. These are historical experiments. They do not establish live forecast accuracy.
