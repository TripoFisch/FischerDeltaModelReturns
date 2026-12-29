# What the satellite measures

[The comparison plan](design.md) set the place, years, number of scenes and quality checks before reading any temperatures. The [catalog](catalog.json) lists the candidates and cloud rankings. Each [chosen item](scenes.json) preserves its full processing identifier, overpass and scale. Microsoft Planetary Computer provided the public Landsat data. The [public read mechanism](https://planetarycomputer.microsoft.com/docs/concepts/sas/) requires no subscription. The reader requested only the TIFF headers and compressed blocks covering the small window on the full-resolution grid. Where an entire block crosses the study boundary, only the rectangle was retained. A single object version was required per band.

## Water first

The [geography check](geometry.json) uses the water flag alone before testing any temperatures. Keep the northward side of the old outlet reference and classify a location as persistent water when at least two thirds of the scenes show clear water there. Use four-neighbor connectivity. The [GNIS reservoir references](https://edits.nationalmap.gov/apps/gaz-domestic/public/search/names/236232) provide a separate location check. Water flags cannot see through a bridge or measure disconnection of the flow beneath it. The largest group covers both GNIS coordinates within 21 m. Keep that group for the comparison. The [next three groups](detached.json) are retained separately, without asserting their connection to the reservoir.

For each overpass require a water flag and no fill, dilated cloud, cirrus, cloud, cloud shadow or snow. The stricter version also discards medium, high and reserved confidence codes for cloud, shadow, snow and cirrus. Require a raster-center distance to the nearest rejected center of at least 120 m, separately testing 60 m and 180 m. This excludes many shallow or narrow places, where heating may differ. It does not measure a precise distance from land.

## Surface statistics

For a nonzero temperature code v use 0.00341802 v + 149 − 273.15 °C. For nonnegative uncertainty codes multiply by 0.01 K. A change of one kelvin is a difference of one degree Celsius. Keep uncertainty up to 2 K, then repeat at 1 and 3 K. For each sector require at least 25 centers and three 300 m squares containing nine or more retained centers each. Record the median of the individual centers and a second median giving each qualifying square equal weight. The 30 m grid oversamples the roughly 100 m thermal measurement. Neither cells nor adjacent squares represent independent samples.

The main distance bands use distance from the outlet reference in metres on a projected grid. The northern belt by this definition includes sites west of the reference at least 5 km away. We included a secondary test before inspecting temperatures that uses northing alone. Neither treatment claims to map the [State Route 162 bridge](https://sitesreservoirproject.riptideweb.com/references/REF17/_Ch19_IndianTrustAssets/DWR_2005_App/DWR_2005_App_Part1.pdf#page=185) or trace the real path of each release.

Shift the historical reference by 100 m in each cardinal direction in turn, keeping the mapped footprint fixed. Test the temperature contrast again leaving out each complete date. For a severe uncertainty test subtract every uncertainty from the southern values and add every uncertainty in the northern group. Then reverse the directions. These are stresses, without an independence assumption or a stated confidence level.

## Channel and timing

[Hourly comparison](gauges.json) uses unflagged valid readings at the nearest hour and preserves the preceding and following hours. Archived timestamps use fixed standard time. [An alternate interpretation](summer.json) treats them as summer civil time. Keep flagged or missing observations out of the primary calculations without substituting a different hour.

The reported release must be positive. The sum of fish barrier, hatchery and Afterbay contributions has to agree to 10% of that release. Where the Afterbay share s of their sum is at least 0.2, the conditional outlet temperature is FRA + (FTA − FRA) / s. A simultaneous ±0.3°C stress on the two thermometers moves that proxy by as much as 0.3(2 − s) / s degrees. This assumes known flows, complete instantaneous mixing, no travel time or lateral heating and thermometers representative of the branches. None is established by a surface overpass.

[The launch audit](launches.json) compares the acquisition, day after processing, catalog creation and latest band modification against each launch separately. The combined screen requires all four to precede launch and the image to be no older than seven days. The timestamp checks cannot establish actual access at the time. The footprint itself uses all scenes and would have to be rebuilt from earlier independent data for forecasting.
