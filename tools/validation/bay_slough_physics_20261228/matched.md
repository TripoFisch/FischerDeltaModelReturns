# What changed at each station

Each test uses the same six development starts. Smaller errors are better. Percentage changes compare matched errors with the guarded Sturgeon control. Conductivity is in µS/cm and discharge in m³/s. The [study notes](README.md) explain the stations, time periods and limits.

Negative changes mean less error. The overall mean gives every eligible station and start one vote. The local change is the median paired change. A large error at one site can coexist with a small median change.

## Local conductivity and the whole Delta

Test | Local wins | Local RMSE | Local MAE | Week two local RMSE | Overall mean RMSE change | Excluded stations mean | Hold wins | Worst increase
--- | --- | --- | --- | --- | --- | --- | --- | ---
path | 5 | -8.3002% | -9.8855% | -8.7801% | +1.2174% | +1.7582% | 92 of 231 | +38.5514%
bend | 2 | +20.3854% | +28.9830% | +15.5526% | +27.9652% | +44.7677% | 84 of 231 | +567.5181%
constriction | 5 | -0.1224% | -0.1444% | -0.1286% | +0.0112% | +0.0162% | 96 of 231 | +0.4778%
direct | 3 | +0.0527% | +0.0348% | -0.0125% | +0.0695% | +0.1124% | 96 of 231 | +1.1967%
connected | 3 | +0.0554% | +0.0344% | -0.0145% | +0.0726% | +0.1205% | 96 of 231 | +1.2768%
travel | 3 | +0.1986% | +0.1944% | +0.0010% | +0.1039% | +0.1655% | 96 of 231 | +1.5822%
remote | 5 | -0.5199% | -0.6231% | -0.6691% | -0.0093% | +0.0002% | 96 of 231 | +0.4546%
near | 5 | -0.2540% | -0.2749% | -0.1875% | -0.0046% | +0.0001% | 96 of 231 | +0.1489%
pulse | 1 | +0.0020% | +0.0018% | +0.0040% | +0.0000% | +0.0000% | 96 of 231 | +0.0047%

The first three tests target Threemile. The other six target Cache Slough at Liberty Island. Overall 233 station runs have 24 or more observations. Holding the latest reading is available on 231, with 96 wins for the control. All 48 excluded station runs have a hold comparison. The control wins 23.

## Discharge and reversals

Test | Channel | RMSE before | RMSE after | Wins out of six | Median absolute timing error before and after in minutes | Largest RMSE change
--- | --- | --- | --- | --- | --- | ---
path | 106 | 56.52 | 55.85 | 6 | 15.68 → 15.37 | -0.8481%
path | 144 | 135.10 | 135.72 | 0 | 25.94 → 25.68 | +0.5197%
path | 310 | 220.30 | 174.32 | 6 | 5.52 → 6.21 | -18.3470%
path | 430 | 636.04 | 646.36 | 0 | 27.58 → 28.27 | +2.1722%
bend | 106 | 56.52 | 51.60 | 6 | 15.68 → 12.77 | -7.6298%
bend | 144 | 135.10 | 139.96 | 0 | 25.94 → 24.38 | +3.9910%
bend | 310 | 220.30 | 217.30 | 6 | 5.52 → 20.63 | -0.3699%
bend | 430 | 636.04 | 746.62 | 0 | 27.58 → 32.50 | +22.1074%
constriction | 106 | 56.52 | 56.51 | 6 | 15.68 → 15.68 | -0.0119%
constriction | 144 | 135.10 | 135.11 | 0 | 25.94 → 25.94 | +0.0073%
constriction | 310 | 220.30 | 219.65 | 6 | 5.52 → 5.54 | -0.2583%
constriction | 430 | 636.04 | 636.18 | 0 | 27.58 → 27.59 | +0.0286%
direct | 106 | 56.52 | 56.35 | 6 | 15.68 → 15.67 | -0.1321%
direct | 144 | 135.10 | 134.96 | 6 | 25.94 → 25.82 | -0.0673%
direct | 310 | 220.30 | 221.93 | 0 | 5.52 → 5.31 | +1.0079%
direct | 430 | 636.04 | 647.49 | 0 | 27.58 → 28.17 | +3.1362%
connected | 106 | 56.52 | 56.34 | 6 | 15.68 → 15.67 | -0.1406%
connected | 144 | 135.10 | 134.95 | 6 | 25.94 → 25.81 | -0.0706%
connected | 310 | 220.30 | 222.04 | 0 | 5.52 → 5.30 | +1.0781%
connected | 430 | 636.04 | 648.21 | 0 | 27.58 → 28.19 | +3.3473%
travel | 106 | 56.52 | 56.28 | 6 | 15.68 → 15.64 | -0.2665%
travel | 144 | 135.10 | 134.90 | 6 | 25.94 → 25.76 | -0.1255%
travel | 310 | 220.30 | 222.64 | 0 | 5.52 → 5.07 | +1.3761%
travel | 430 | 636.04 | 653.68 | 0 | 27.58 → 28.47 | +4.3186%

106 is Bacon Island, 144 Middle River, 310 Threemile and 430 Rio Vista. The residence experiments use the control water unchanged. No series at the Liberty Island opening was available for a direct discharge comparison.

## Sensor stress on whole runs

Test | Consistent gains | Consistent losses | Sign flips | Primary losses above 5% | Still above 5% in every test
--- | --- | --- | --- | --- | ---
path | 106 | 98 | 29 | 28 | 25
bend | 90 | 120 | 23 | 67 | 63
constriction | 110 | 90 | 33 | 0 | 0
direct | 86 | 117 | 30 | 0 | 0
connected | 86 | 116 | 31 | 0 | 0
travel | 88 | 118 | 27 | 0 | 0
remote | 67 | 81 | 12 | 0 | 0
near | 67 | 83 | 10 | 0 | 0
pulse | 49 | 73 | 6 | 0 | 0

Shifts in conductivity are ±3% or omission of the single sample contributing most to the change in squared error. Very small changes can be unresolved. The primary data are untouched.

## Raw historical DSM2 QUAL and holding the latest value

Model | Days 1–5 vs QUAL | 14 days vs QUAL | Week two vs QUAL | 14 days vs hold
--- | --- | --- | --- | ---
prior | 14 of 21 | 14 of 21 | 14 of 21 | 11 of 21
path | 11 of 21 | 12 of 21 | 11 of 21 | 11 of 21
bend | 8 of 21 | 6 of 21 | 8 of 21 | 10 of 21
constriction | 14 of 21 | 14 of 21 | 14 of 21 | 11 of 21
direct | 14 of 21 | 14 of 21 | 14 of 21 | 11 of 21
connected | 14 of 21 | 14 of 21 | 15 of 21 | 11 of 21
travel | 15 of 21 | 15 of 21 | 14 of 21 | 11 of 21
remote | 14 of 21 | 14 of 21 | 14 of 21 | 11 of 21
near | 14 of 21 | 14 of 21 | 14 of 21 | 11 of 21
pulse | 14 of 21 | 14 of 21 | 14 of 21 | 11 of 21

Prior means the local guarded control. Seven excluded stations have coincident nominal distances in this archive. A different output position excludes Emmaton from this count. October 3, October 18 and November 2 are the only shared starts. These are historical runs with different initialization.

## Full replay by station with Emmaton shown separately

UTC start | Station | Readings | Sturgeon control RMSE | QUAL RMSE | Hold RMSE
--- | --- | --- | --- | --- | ---
oct03 | Old R at Bacon Island | 1343 | 145.28 | 181.34 | 100.80
oct03 | Middle R at Middle River | 1344 | 48.68 | 53.19 | 34.42
oct03 | San Joaquin R at Prisoners Point | 1344 | 42.57 | 46.93 | 49.99
oct03 | Sacramento R at Port Chicago | 1274 | 2865.02 | 2863.56 | 3866.61
oct03 | Sacramento R at Collinsville | 1325 | 1516.39 | 1514.68 | 2088.38
oct03 | Sacramento R at Emmaton (position differs) | 1344 | 1086.17 | 1194.38 | 636.81
oct03 | San Joaquin R at Antioch | 1344 | 1624.01 | 1620.74 | 1350.61
oct03 | San Joaquin R at Jersey Point | 1343 | 539.99 | 585.17 | 526.03
oct18 | Old R at Bacon Island | 1343 | 70.42 | 81.43 | 61.99
oct18 | Middle R at Middle River | 1336 | 51.45 | 52.35 | 33.79
oct18 | San Joaquin R at Prisoners Point | 1343 | 51.73 | 51.24 | 34.88
oct18 | Sacramento R at Port Chicago | 1278 | 3225.79 | 3228.11 | 3656.16
oct18 | Sacramento R at Collinsville | 1317 | 1137.26 | 1142.14 | 2611.16
oct18 | Sacramento R at Emmaton (position differs) | 1343 | 1004.99 | 1097.22 | 1489.07
oct18 | San Joaquin R at Antioch | 1343 | 833.34 | 826.94 | 1831.29
oct18 | San Joaquin R at Jersey Point | 1343 | 269.31 | 283.01 | 547.04
nov02 | Old R at Bacon Island | 1344 | 102.12 | 116.86 | 53.17
nov02 | Middle R at Middle River | 1314 | 66.24 | 74.96 | 20.05
nov02 | San Joaquin R at Prisoners Point | 1344 | 70.49 | 71.82 | 20.87
nov02 | Sacramento R at Port Chicago | 1290 | 2540.02 | 2543.41 | 3792.98
nov02 | Sacramento R at Collinsville | 1308 | 1265.80 | 1260.80 | 2650.74
nov02 | Sacramento R at Emmaton (position differs) | 1344 | 1199.81 | 1299.31 | 1870.26
nov02 | San Joaquin R at Antioch | 1341 | 1153.92 | 1139.17 | 2649.03
nov02 | San Joaquin R at Jersey Point | 1344 | 294.81 | 309.73 | 614.83

## Emmaton sampling sensitivity

Position | Test | Supported quarter hours | Median RMSE change | Median MAE change | Maximum change across bands | Median absolute timing error after in minutes
--- | --- | --- | --- | --- | --- | ---
original | bank | 8048 | -0.1046% | -0.0365% | -0.0245% | 96.53
original | upper-bank | 8048 | +0.0368% | +0.0456% | +0.0623% | 96.96
original | upper-section | 8048 | +0.1536% | +0.0777% | +0.3474% | 97.37
original | float | 8048 | +0.0368% | +0.0456% | +0.0623% | 96.96
original | float-linear | 8048 | +0.1027% | +0.0893% | +0.1697% | 97.15
original | fixed | 8048 | +0.0368% | +0.0456% | +0.0623% | 96.96
original | fixed-linear | 8048 | +0.0154% | +0.0237% | +0.0352% | 96.96
agency | bank | 5559 | -0.2106% | -0.1570% | +0.0018% | 96.59
agency | upper-bank | 5559 | -0.0547% | -0.0553% | +0.0172% | 96.94
agency | upper-section | 5559 | +0.0758% | +0.0161% | +0.1683% | 97.25
agency | float | 107 | -0.0091% | -0.0059% | +0.0000% | 96.89
agency | float-linear | 107 | -0.0125% | -0.0082% | +0.0000% | 96.88
agency | fixed | 0 | N/A | N/A | N/A | N/A
agency | fixed-linear | 0 | N/A | N/A | N/A | N/A

The full comparison falls back to the original model when the alternative is unsupported. A partial interval does not establish a viable deployment. Wet-only, positive and negative flow scores accompany the full data in [the depth file](depth-by-start.json).

## Horizontal coordinate checks

Station | Alternate shift in m | Old bed in m | New bed in m | Original above water count | Alternative supported count | Median change in whole RMSE
--- | --- | --- | --- | --- | --- | ---
MDM | 16.5 | 3.57 | -3.95 | 8048 | 8048 | -0.1058%
VCU | 0.2 | -2.71 | 0.31 | 0 | 8048 | +0.0003%
TSL | 101.8 | -3.46 | -5.62 | 0 | 8048 | +1.4115%
EMM | -2.8 | -5.76 | 1.3 | 0 | 5559 | -0.0961%
RVB | 247.5 | -3.25 | -0.8 | 0 | 8048 | +9.0340%
OBI | 6.2 | -2.22 | 0.14 | 0 | 8048 | -0.0003%

The bed is one terrain pixel at a reported coordinate. An apparent dry point could indicate a bank reference, coordinate rounding, a datum issue, survey age, or stage estimation error. It does not prove a dry instrument. Shift refers to distance from the model sample along its channel.
