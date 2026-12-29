# What do the cross sections look like?

The central navigation route stays over mapped water at **2,933 of 2,933 samples** about 25 m apart. The largest discrepancy in a narrow reach is west Carquinez. There the connected water is much narrower and deeper than the equivalent section in the original eight-reach experiment.

![Bay bathymetry and surveyed model paths](sections.png)

The colored background is water depth relative to mean sea level at San Francisco. This is a visualization of the archived survey atlas. The solid red path follows the main channel through the Bay. The dashed red line tests a possible northern connection. It crosses a mapped gap near 121.98°W. Neither line is a navigation guide.

## Survey evidence

The [first plan](strait-section-survey-plan.md) called for the [NOAA regional DEM](https://repository.library.noaa.gov/view/noaa/1189). We obtained catalog metadata but no usable subset. The [subset request](static_bed.py) timed out, then returned HTTP 500. Separate attempts to read a bounded part of the grid also failed. No value from that service was substituted.

The [alternative plan](strait-section-atlas-plan.md) uses an existing elevation archive verified against its [previous receipt](../scorecard_20261225/second/inputs.json). The [source configuration](../../../regions/sf-bay-delta/seabed.toml) lists NOAA, USGS, CSUMB and DWR surveys. Using the [original decoder](../../seabed.py), read each point at zoom 14 or the highest available lower level. Zero-coded terrain is unknown. Mean sea level at San Francisco is 0.969 m above NAVD88. The [DWR 10 m model DEM](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d/download/dem_delta_10m_20250312.zip) overlaps the eastern reaches. It is also one of the ingredients of the survey atlas. The two measurements are related, and DWR's release postdates the forecast windows.

The survey follows the main submerged route east of Angel Island, through San Pablo Bay and Carquinez Strait to Port Chicago, continuing toward Chipps Island. The strait includes points from the [older independent section study](../scorecard_20261225/second/strait.py). The [coarser NASA view](shore.md) helps identify the separate basins. At seven equally spaced locations along each reach we cut across the tangent, sampling every 10 m to 14 km on either side. The table uses the contiguous submerged width around the route center. Widths and areas are averaged across the seven cross sections. Mean depth equals mean area divided by mean width. The final columns give the number of transects with a second surface and the mean of their within-transect median absolute elevation differences.

| Route | km | Earlier km | Width m | Earlier m | Area m² | Earlier m² | Depth m | Earlier m | DWR cuts | Difference m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 14.4 | 12 | 9484 | 4675 | 143172 | 49375 | 15.10 | 10.56 | 0 | — |
| 2 | 27.2 | 18 | 10323 | 6338 | 49874 | 24783 | 4.83 | 3.91 | 1 | 0.11 |
| 3 | 6.9 | 8 | 1259 | 2369 | 18523 | 13474 | 14.72 | 5.69 | 7 | 0.12 |
| 4 | 5.7 | 9 | 1843 | 1183 | 19870 | 11869 | 10.78 | 10.04 | 7 | 0.49 |
| 5 | 8.0 | 9.5 | 4424 | 3675 | 24927 | 12945 | 5.63 | 3.52 | 7 | 0.28 |
| 6 | 10.9 | 9.5 | 2539 | 2761 | 15745 | 9308 | 6.20 | 3.37 | 7 | 0.21 |
| 7 | 22.8 | — | 4174 | — | 19737 | — | 4.73 | — | 7 | 0.14 |

1. Golden Gate to Central Bay. One oblique section reaches the sample limit. Keep the original effective section in physical follow-ups.
2. Central Bay through San Pablo Bay. The route extends about 9 km farther than the original schematic segment. A wide wet section includes both shallow and deep water.
3. West Carquinez. The central channel narrows. The estimated mean depth is 14.72 m against 5.69 m in the schematic profile. The DWR overlap also shows a narrow deep channel.
4. East Carquinez to Benicia. Similar mean depth hides a large difference in cross-sectional area.
5. Benicia to Port Chicago. The Port Chicago gauge is on the southern bank at 38.056°N. The main path crosses the same longitude at 38.064°N, roughly 0.89 km north. A centerline hydraulic result here has different support from a pier measurement.
6. Port Chicago toward Chipps. The cross sections widen and narrow around islands. Neighboring shoals can appear in more than one transect.
7. Northern route proposal. Of 912 sampled points, 32 fall outside registered water and lack atlas depth. The proposed line overlaps the main branch near its end. **Exclude this line as drawn.** The open-water branches visible to either side do not prove this particular connection.

[Profile data](sections.json) include the all-wet alternative, disconnected water, map edges, DWR overlap and both endpoint lists. [Elevation strips](transects.npz) store cross-channel coordinate in metres, then two levels relative to San Francisco MSL, a connected indicator, a nearest-path partition indicator and the map mask. The [script](sections.py) computes the inventory before any forecast comparison. Widths measure open water. They do not supply marsh topography or a surveyed friction coefficient. The angle of the transect matters at a bend or a fork. No retained width is added as a separate volume to a model that already counts that water.
