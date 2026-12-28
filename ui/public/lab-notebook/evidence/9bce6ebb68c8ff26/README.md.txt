# Are the Mallard gauges on the modeled branches?

Two studies registered December 28, 2026 UTC. We checked the coordinates in the regional overlay against 553 channels in the historical map. Both First Mallard sensors project close to the midpoint of 489. They are farther from the line than its nominal half width. The simplified line alone cannot establish exact placement or which way a flow meter counts positive.

| Site | Nearest channel | Across the line | Half width | From upstream end | Next nearest line |
| --- | ---: | ---: | ---: | ---: | ---: |
| USGS First Mallard | 489 | 45.11 m | 21.90 m | 490.61 m | 488 at 175.96 m |
| Reserve First Mallard | 489 | 37.42 m | 21.90 m | 489.54 m | 488 at 188.87 m |
| Reserve Second Mallard | 490 | 5.19 m | 18.55 m | 1,850.78 m | 491 at 312.71 m |

The two First Mallard registry points are about 20 m apart. Only Second Mallard passed all placement criteria. The three corresponding lines are directed consistently with the map endpoints. Nominal widths and drawn alignments are approximate. Keep the prior channel assignments provisional and preserve the original direction of water flow.

## Can the reserve verify timing?

The frozen file covers the search window from April 1, 2026 at 07 UTC through December 3 at 08 UTC. First and Second Mallard have 4,983 and 5,025 unflagged observations respectively for each of salinity and water temperature. There were 1,247 and 1,257 samples exactly on the hour. The reserve records begin only in October. Neither has a stored receipt within an hour of measurement.

Every available USGS value in this archive is marked provisional. This applies to 2,677 discharges, 2,655 conductivity measurements and 2,655 water temperatures. The unflagged comparison therefore had zero paired hours. There is no separate velocity or stage measurement at these three stations in the extracted record. No independent positive direction was established. A [separate provisional comparison](../bay_mallard_provisional_20261228/README.md) keeps these two evidence levels separate.

## Reproduction

Use `PYTHONPATH=python python -B tools/validation/bay_mallard_sensors_20261228/verify.py` with Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` and earlier local studies. The synthetic tests cover phase, a gap, short support and constant values. Recreate the map subset with `marsh_map.py PATH_TO_AMBER24_EXTRACT_ZIP` in an empty directory. Use `rush.py PATH_TO_NOV19_GAUGES_SQLITE` in isolated research space for the unflagged series and the full qualifier inventory. Both scripts check their archive identities. The two sensor extractions for this and the [seasonal study](../bay_miner_seasons_20261227/README.md) finished together in one second with peak memory of 24,162,304 bytes. The workstation and guest agreed. Combined verification took six seconds and peaked at 118,951,936 bytes including 121 guest tests.
