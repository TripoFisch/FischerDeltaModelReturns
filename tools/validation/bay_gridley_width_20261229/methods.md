# Where the satellite comparison worked and where it failed

## Location and shape

[DWR's Gridley station](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=GRL) is at 39.366577° N, 121.647369° W. A prior pair of [May and July 2022 crops](../bay_spawn_exposure_20261229/shoreline.md) defined the corridor before acquiring the new optical data. Two of four votes across dates and masks identify likely water. A 5 by 5 pixel closing links small breaks for locating the nearest river. Only original classified pixels then define the buffered search area. Inside 700 m the selected water has 1,180 m of north-south extent, spanning 810 m east-west. Its nearest supported pixel center is about 23 m from the metadata point. That offset is compatible with a bank instrument or rounded coordinate.

The [40 m outline](corridor.json) is a coarse summary of the 2022 grid. A plus indicates one to six water pixels within a square, a hash indicates seven or more and @ marks the station vicinity. North is up. The bend broadens southeast of the gauge. An adjoining patch might be connected, separated or seasonally flooded. The 2022 outline motivated a split 200 m south of the gauge before acquiring the newer imagery. No depths are inferred.

## Measured timing and optical support

The 2024 and 2026 source catalogues supplied 14 and 17 complete overpasses respectively. All selected scenes were inside their registered time bins. The exact [UTC matches](timing.json) include the nearest quarter-hour, its status and spread over adjacent samples. The June 12, 17 and 22 acquisitions were about 19:04 UTC. Their nearest readings were 19 UTC. The June 17 scene occurred after the last of the three original warm/high-flow daily intervals ended at 08 UTC. No image directly locates fish or validates that day's mean.

The nearest possible comparison in 2026, [June 27](cloud.json), had 34.42% whole-scene cloud cover and 2,702 cloud or cirrus cells out of 3,291 in the analyzed corridor. Only 589 passed the basic mask. Even under the crude assumption that every valid label is correct, allowing all obscured cells to be wet or dry spans 0–270,200 m². The narrower valid overlap contained 214 water pixels on June 22 and none on June 27, an unusable diagnostic. At neither the 5% nor 10% tolerance was there an adequate same-year paired release among the clear scenes.

## What the alternatives show

The 2024 stage range was 0.77 m. Green minus near-infrared signal had rank correlation 0.476 with stage. Scene classification had 0.905. Their leave-one-date-out errors were 0.279 and 0.298 m, respectively. No original [sensitivity panel](sensitivity.json) passed all checks. For the primary optical test the downstream lobe alone suggested a difference of −0.290 m on disputed dates. The narrower stem suggested −0.032 m. Differences are fitted minus reported height. Combined evidence does not confirm a level change of the inferred size.

After seeing these failures, we separately registered two new optical estimates. Each uses a per-scene median deep-in-the-mask endpoint from the 2022 outline eroded by 20 m and a second median from 35–60 m outside that outline. These are optical references without observed depths. A linear projection gives a fraction clipped to zero or one. A two-band model achieved rank correlation 0.952 with earlier stage and a single near-infrared band 0.905. The near-infrared signal was often at one digital count in apparently wet areas. The [cloud and endpoint records](cloud.json) preserve this saturation. The [alternate estimates](fraction.json) failed the original coverage requirement.

Two 2026 disputed days could be matched within 5% of a 2024 release. The June 17 2026 mapped contrast area exceeded its earlier comparison by 9,809 m². The June 22 area was 4,400 m² smaller. The same field could change between years. In [cross-year checks](alternate.json), even the July control dates at comparable high releases show contrasting estimates between methods. The 2024 controls therefore cannot replace the missing 2026 overlap. A separate independently referenced staff or pressure measurement and local bank survey would be more informative.

Contains modified Copernicus Sentinel data 2022, 2024 and 2026.
