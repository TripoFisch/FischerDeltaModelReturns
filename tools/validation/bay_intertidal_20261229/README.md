# Does letting the Bay drain and refill across shallow flats improve tide forecasts?

**Keep the earlier research control.** Each of five changes worsened the 14-day average water-level error on the 600 m grid in all three historical replays. On the 300 m grid, allowing shallow water to cross from one channel to another helped in 2021 by less than 0.02 cm. That gain vanished in both later years. Separate local estimates remained much closer to the observations. No live solver, forecast archive or map changed.

## The question came from the Netherlands

In an [Eastern Scheldt trial](../bay_inlet_20261229/README.md), a narrow opening carried the tide of a much larger basin. Letting the water take shallow paths at high tide reduced an excessive simulated current peak. Here we asked whether the same mechanism was missing between the Golden Gate and the Delta. The California test changes only the storage and shallow transfers. It uses different terrain and a frequency-domain approximation. Agreement in the two places would have been a reason to test a fully time-dependent solver.

## What we found on the map

Both grids recover the same 1,132.65 km² of connected water at the original reference depth. [The first dry run](domain.json) caught an obsolete edge of the survey. We [restored the earlier extended rectangle](bay_extent.py) and checked the overlap before assigning any flats. We kept all existing mobile cells, including 8.14 km² beyond the display outline. No new flat can use those unmapped areas as additional storage. Only the mapped, surveyed side receives new parcels.

The [threshold test](paths.json) reached 6.37 km² of additional mapped water at mean level, 30.62 km² at a uniform 1 m rise and 38.03 km² at 2 m. In total 38.18 km² has a path at some height. Of this, 6.17 km² needs water to pass over ground higher than the local bed. There are 103.52 km² of other mapped parcels with a finite elevation but no path under these rules. Another 478.88 km² in the survey rectangle have a water label and no finite model bed, which includes areas deliberately outside the hydraulic footprint. None were filled in. A pond behind a berm can be wet yet have little influence on the tide.

## Storage of moving water

For each 60 m parcel we computed the slope of its water volume against the earlier tide. A low-lying parcel that stays covered contributes its full surface. A dry parcel contributes nothing. A periodically submerged one contributes a fraction that depends on the earlier water levels, the bed and any intervening sill. We counted only changeable volume above each sill. These are **effective areas**, distinct from a mapped surface observed at any given hour.

| Prior tide | Pressure spacing | Existing surface after drainage, km² | New effective surface, km² | Total, km² | Median filling time, s |
|---|---:|---:|---:|---:|---:|
| [2020](area-2020-parts.json) | 600 m | 1,111.07 | 8.40 | 1,119.47 | 25.1 |
| [2020](area-2020-fine.json) | 300 m | 1,111.25 | 8.61 | 1,119.86 | 24.9 |
| [2022](area-2022-parts.json) | 600 m | 1,109.35 | 8.20 | 1,117.55 | 24.2 |
| [2022](area-2022-fine.json) | 300 m | 1,109.53 | 8.41 | 1,117.94 | 24.1 |

The surface lost at low tide exceeds the amount gained at high tide in this experiment. Moving to alternate training hours changed total effective area by less than 0.002% in each case. Median filling times were short relative to the principal lunar tide's 12.42 hours. A few were much longer. The longest was about 108 minutes. These are calculated response times based on how many edges lead into a patch and how deep they are. No measured pond delay was supplied.

## Which part mattered?

For each 2024 historical launch we predicted 336 hours at five water-level stations. The table gives the equal-station average of the root mean squared errors. The other column shows the simulated flood volume at the Golden Gate for the main lunar tide alone, using the 2022 calibration. Unlike the station errors, those volumes have no field reference in this experiment.

| Change to the 600 m calculation | Predicted lunar flood, million m³ | 14-day level error, cm |
|---|---:|---:|
| [Earlier compound drag, constant area](trial-2022-standard.json) | 1,521.0 | 14.15 |
| [Drain the existing flats](trial-2022-drain.json) | 1,475.7 | 14.49 |
| [Also allow additional flats to fill](trial-2022-wet.json) | 1,489.6 | 14.30 |
| [Also give them time to fill](trial-2022-delay.json) | 1,487.5 | 14.30 |
| [Immediate storage with interchannel crossings](trial-2022-direct.json) | 1,488.7 | 14.22 |
| [Delayed storage with interchannel crossings](trial-2022-joint.json) | 1,486.6 | 14.21 |

Subtracting storage on its own did the most harm. Adding new area recovered about half the lost accuracy. The remaining effect of delay alone was small. Letting shallow water cross between channels helped more, especially at Martinez and Port Chicago. In the combined experiment their 2024 errors fell from 19.17 to 19.10 cm and from 22.80 to 22.75 cm. Redwood City moved the other way from 11.94 to 12.28 cm. The differences are small compared with gauge, depth, clock and shoreline uncertainties.

One local current looked encouraging until we repeated the calculation at finer resolution. At Oakland Outer Harbor in 2024, the first depth's velocity error fell from 21.32 to 20.60 cm/s and false directions fell by 37. On the 300 m grid, that change was only 17.96 to 17.92 cm/s with **12 more** false directions. Neither grid justified a new velocity method.

Read the [complete level and current comparisons](stations.md), [numerical checks](checks.txt) and [reproduction guide](reproduce.md). The more useful follow-up is to check the actual geometry and water-control structures of the southern flats, and where the northern channels connect to the river network. A larger water polygon alone cannot establish the direction or size of a tidal exchange.
