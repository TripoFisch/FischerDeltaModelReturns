# Does the Miner Slough result hold outside the storm?

Three experiments registered on December 27 and completed December 28, 2026 UTC. The [November storm test](../bay_slough_bends_20261227/README.md) showed a small benefit from bend resistance in channels 388–390. In three other historical windows, both estimates made Sutter carry too little water and both lost accuracy in September. The small salt gains did not offset the failed flow checks. Leave the existing roughness in place.

## What happened at Sutter

Each run began at 08 UTC and covered 14 days after a seven-day warmup. RMS discharge error in m³/s is compared on exactly the same quarter-hour observations in each row. The last two columns use additional bend losses derived at spacings of five and ten nominal channel widths.

| Start | Pairs | Sturgeon | DSM2 | Hold | Five widths | Ten widths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| September 3 | 1,335 | 6.13 | 5.98 | 36.20 | 6.36 | 6.18 |
| October 3 | 1,344 | 33.25 | 33.05 | 32.89 | 32.30 | 32.67 |
| November 2 | 1,263 | 47.51 | 47.38 | 22.21 | 46.36 | 46.81 |
| Pooled readings | 3,942 | 33.36 | 33.22 | 31.16 | 32.53 | 32.85 |

Mean bias at Sutter went from −7.81 to −8.97 and −8.51 m³/s. Each event worsened. False upstream counts went from 571 to 567 and 569. September had none. September's simulated tide was 1.11 times observed before the change, October's 2.80 and November's 3.60. The five-width case brought these to 1.06, 2.70 and 3.50. Additional drag reduced the oscillation but left an error in mean transport. The direction of the original bias was different in the November 19 storm.

## Neighbor checks and water

Steamboat pooled RMS moved from 29.45 to 29.42 and 29.43 m³/s over 3,022 pairs. DSM2 scored 29.57. Its November 2 record had only 350 of 1,344 readings and no recent reading for a hold. The three-branch sum had 2,982 observations and improved from 67.24 to 66.33 and 66.68. The Sacramento above the cross channel lost accuracy from 56.35 to 57.19 and 56.85. The full table preserves every gauge and band. There was no usable stage record in this archive for these windows. Freeport discharge was missing for both earlier starts. No Sutter reading in the six hours up to each issue had a verified receipt by issue. Treat the comparison as historical.

Three losses exceeded the limits, all at Sutter in September. Over the first two days the increases were 12.97% and 6.49%. The five-width run also lost 6.54% on days three through five. The nine original and altered hydraulic runs kept channel volumes positive. Both control volumes closed in every case, with RMS below 0.0025 m³/s and peak below 0.122. The balances span Freeport to the three branch midpoints and lower Sutter at nodes 300–302.

## Salt at eight withheld stations

Mean absolute error in µS/cm, one vote per daily station mean. Each event has 112 paired days across the eight stations. The original archived chemistry control was reused after the new water runs reproduced every hydraulic digest. The bend tests used the existing warmup, transport and issue initialization on the altered water. There was no matched DSM2 conductivity forecast for these comparisons.

| Start | Original | Five widths | Ten widths | Last reading |
| --- | ---: | ---: | ---: | ---: |
| September 3 | 468.74 | 468.56 | 468.63 | 361.12 |
| October 3 | 626.95 | 627.01 | 626.99 | 371.75 |
| November 2 | 514.47 | 514.32 | 514.39 | 867.76 |
| Pooled | 536.72 | 536.63 | 536.67 | 533.54 |

The last day worsened slightly from 610.90 to 611.03 and 610.97. No tested salt group lost five percent. Free simulations without the issue correction averaged 688.79, 688.44 and 688.60 respectively. The largest absolute unaccounted fraction was below 0.51 parts per million in the six altered simulations across both branches. The pooled improvement is less than 0.1 µS/cm, too small to establish a practical benefit here.

## Reproduction

Use `PYTHONPATH=python python -B tools/validation/bay_miner_seasons_20261227/verify.py` in the Sturgeon 2.1.2 environment at `511623e1969e0cfd3aa880995c5d1310c82f4379` with earlier local changes and [seasonal controls](../bay_seasons_20261227/README.md). Full reproduction uses `trial.py SNAP CASE MODE` in fresh bounded research space. Use the frozen-20261204 snapshot, cases `sep03`, `oct03` and `nov02`, and modes `control`, `miner5` and `miner10`. For the station subset run `sensors.py PATH_TO_NOV19_GAUGES_SQLITE`. Keep that module separate from the earlier fork sensor reader. These simulations use historical boundary inputs of mixed origin and cannot establish as-issued skill.

All 53 materialized files passed before and after. Up to eight single-threaded jobs ran on the guest for 380 seconds with peak memory of 5,353,328,640 bytes. Sensor extraction took one second and peaked at 21,229,568 bytes. Both machines reproduced the resulting tables. Combined guest verification with the Mallard checks included 121 tests and took six seconds with peak memory of 118,951,936 bytes.
