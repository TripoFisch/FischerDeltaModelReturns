# Reservoir surface temperature from space

[Earlier monitoring](https://sitesreservoirproject.riptideweb.com/references/REF17/_Ch19_IndianTrustAssets/DWR_2005_App/DWR_2005_App_Part1.pdf#page=181) found different temperatures within Thermalito Afterbay. The [historical outlet site](https://pubs.usgs.gov/wdr/1988/ca-88/WDR-1988-vol4.pdf#page=169) is on a release channel, about 291 m downstream of the dam. It provides a geographical reference only. We use approximate longitude −121.63611, latitude 39.45639 from that description. We will not infer the location of a modern submerged intake or the channel's geometry from a thermal pixel.

## Evidence

Landsat data courtesy of the U.S. Geological Survey. See [public data use](https://www.usgs.gov/faqs/are-there-any-restrictions-use-or-redistribution-landsat-data), [Microsoft's Landsat collection](https://planetarycomputer.microsoft.com/dataset/group/landsat), [USGS surface temperature guidance](https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature), [pixel quality](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands) and the [band conversion table](https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2).

Choose a small rectangle from −121.72 to −121.60 and 39.44 to 39.55. Focus on reservoir water north of the historical station. Select at most one Tier 1 Landsat 8 or 9 Level 2 science image per 25-day period, beginning May 15 in each of 2021, 2022, 2023, 2024 and 2026. Use the least scene cloud, then closest to the midpoint, then item identifier. Preserve unfilled periods. The selection does not refer to retrieved temperature values. No temperature window may be replaced after reading the results.

Temperature and its uncertainty are reported on a 30 m grid. The native thermal footprint is much larger. Keep groups of water pixels, require a four-pixel interior margin as primary and test two and six pixels. Exclude clouds and shadows. Use 2 K reported uncertainty as primary with 1 K and 3 K sensitivities. Compare scene medians by approximate distance from the old channel site. Keep disconnected northern and southern water separate and exclude small isolated patches. Further checks will use 300 m spatial blocks and reference shifts of about 100 m. A surface reading cannot establish release depth or the temperature of the mixed channel.

## Forecast boundary

A daylight satellite snapshot is not a daily maximum or daily mean. Only the previous archived thermometer and release records support a simultaneous downstream diagnostic. Direct forecast evaluation requires independent evidence of public availability at launch and five different usable scenes in a year. The three-period image limit places this study below that requirement from the outset. Still count issue support at each launch. Do not represent a hindsight surface measurement as a contemporaneous predictor.
