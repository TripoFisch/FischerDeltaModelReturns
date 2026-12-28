# First Mallard and its neighbor

Three diagnostic studies registered December 28, 2026 UTC. The [unflagged study](../bay_mallard_sensors_20261228/README.md) lacked any qualifying USGS observations. The results here use the separately labeled provisional observations and cannot establish real-time availability, independent sensors or the direction convention of the flow gauge.

## Agreement at First Mallard

In November, 586 exact shared hours at the two First Mallard sites gave a correlation of 0.998 between reserve salinity and USGS conductivity. Their consecutive hourly changes had a correlation of 0.979. The reserve's fitted semidiurnal component peaked about three minutes later. The temperature correlations were 0.999 for readings and 0.965 for changes. December supplied only 52 hours, too few to pass the second-month check.

The stations are about 20 m apart in the registry. One may share instrumentation or processing with the other. We compared timing using standardized series and retained the original units. Conductivity was never equated numerically with salinity. Second Mallard was different. On the same 586 hours its salinity changes correlated only 0.114 with USGS First Mallard.

## Across the two reserve branches

These are simultaneous hourly observations in the same units. Negative means Second Mallard was fresher or colder.

| Month | Paired hours | Mean salinity difference in PSU | RMS difference in PSU | Mean temperature difference in °C | Salinity change correlation |
| --- | ---: | ---: | ---: | ---: | ---: |
| October | 478 | −0.318 | 0.792 | −0.246 | −0.115 |
| November | 713 | −0.678 | 1.012 | −0.109 | 0.134 |
| December, partial | 56 | −0.352 | 0.644 | −0.050 | Insufficient |

The Second Mallard salt tide peaked 0.013 and 0.287 hours after First Mallard in October and November in the two-component fits. The average differences repeat in both supported months. The hour-to-hour changes show that treating the branches as interchangeable would be misleading.

## Does the sign of the flow tell us where salt is going?

The November 19 noon UTC issue through December 3 at 08 UTC had 313 common hours at First Mallard, with 19 missing. We skipped 17 gaps and 47 sign transitions or zero endpoints, leaving 111 positive and 137 negative hourly intervals. The observed flow component peaked 5.73 hours before the modeled 12.4206-hour component on their shared clock. The water solution and the observation stay in their original conventions.

| Reported flow | Mean hourly conductivity change in µS/cm | Mean hourly salinity change in PSU | Reserve rises, falls, unchanged |
| --- | ---: | ---: | --- |
| Positive | +111.8 | +0.070 | 44, 26, 41 |
| Negative | −177.4 | −0.104 | 40, 64, 33 |

The first week had equally many conductivity rises and falls during the 60 consistently positive intervals. Neither week met the two-thirds requirement for both sensors on both signs. Changes smaller than or equal to 10⁻¹⁰ in absolute value count as unchanged. The relationship is too inconsistent to resolve the flow convention. Keep both measurements and the water equations intact.

## Reproduction

Use `PYTHONPATH=python python -B tools/validation/bay_mallard_provisional_20261228/verify.py` with Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` and the earlier local studies. To regenerate the provisional subset, use `extract.py PATH_TO_NOV19_GAUGES_SQLITE` in empty bounded research space. The archive hash and provisional counts must agree with the prior inventory. The guest extraction took one second with peak memory of 20,451,328 bytes. Both machines verified the results. The guest check included 121 tests, took six seconds and peaked at 100,421,632 bytes.
