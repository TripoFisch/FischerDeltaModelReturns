# How far the two models missed the measured conductivity

Every error uses the same observation times. Root mean square error (RMSE) gives extra weight to large misses. Mean absolute error (MAE) is the average size of a miss. Bias is the signed average model minus measurement. A positive bias means the model is too salty. All three use µS/cm.

The margin is the difference in the two models' RMSE, expressed in µS/cm and as a percentage of QUAL's RMSE. The smaller error wins. A tie needs equal error. Observations are the reference for both. A hold uses the last known reading at issue.

The dates are 2026 starts, 08 UTC. These historical runs share external forcing. Sturgeon had more recent information at other gauges and each model has its own water representation. No inference about operational forecast skill follows from this comparison.

## Historical comparison at seven nominal stations

Two sites have location concerns. [See the five-station comparison first](matched.md). The legacy outputs below retain all original observations and distances.

Window | Wins | Losses | Mean Sturgeon RMSE | Mean QUAL RMSE | Mean hold RMSE | Typical win | Typical loss | Beats hold
--- | --- | --- | --- | --- | --- | --- | --- | ---
Full 14 days | 14 | 7 | 853.08 | 859.41 | 1,266.42 | 6.28% | 0.40% | 11/21
First five days | 14 | 7 | 851.02 | 860.91 | 1,190.79 | 8.61% | 0.50% | 10/21
Second week | 14 | 7 | 851.64 | 855.61 | 1,330.83 | 2.85% | 0.30% | 12/21

Each of seven stations contributes one comparison per start. The mean is the arithmetic mean of the 21 RMSE values, so high-conductivity sites have more influence. Typical margins are medians within wins and losses separately. The windows overlap.

## Full 14 days

Start | Station | N | Mean observed | Sturgeon RMSE | QUAL RMSE | Hold RMSE | Smaller RMSE | Gap | Gap % | Sturgeon MAE | QUAL MAE | Sturgeon bias | QUAL bias
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
oct03 | Bacon Island | 1343 | 544.0 | 145.28 | 181.34 | 100.80 | Sturgeon | 36.06 | 19.885% | 143.08 | 179.51 | +143.08 | +179.51
oct03 | Middle River | 1344 | 274.9 | 48.68 | 53.19 | 34.42 | Sturgeon | 4.50 | 8.462% | 47.21 | 51.82 | +47.21 | +51.82
oct03 | Prisoners Point | 1344 | 340.1 | 42.57 | 46.93 | 49.99 | Sturgeon | 4.36 | 9.286% | 34.51 | 38.01 | +20.02 | +24.85
oct03 | Port Chicago | 1274 | 19,314.1 | 2,865.02 | 2,863.56 | 3,866.61 | QUAL | 1.45 | 0.051% | 2,561.48 | 2,559.19 | -2,536.32 | -2,533.20
oct03 | Collinsville | 1325 | 6,540.3 | 1,516.39 | 1,514.68 | 2,088.38 | QUAL | 1.71 | 0.113% | 1,244.25 | 1,243.24 | +532.08 | +530.11
oct03 | Antioch | 1344 | 3,933.0 | 1,624.01 | 1,620.74 | 1,350.61 | QUAL | 3.27 | 0.202% | 1,518.07 | 1,515.38 | +1,517.76 | +1,514.92
oct03 | Jersey Point | 1343 | 1,436.0 | 539.99 | 585.17 | 526.03 | Sturgeon | 45.19 | 7.722% | 394.31 | 439.95 | +373.32 | +427.61
oct18 | Bacon Island | 1343 | 558.4 | 70.42 | 81.43 | 61.99 | Sturgeon | 11.02 | 13.527% | 67.93 | 79.12 | +67.93 | +79.12
oct18 | Middle River | 1336 | 343.5 | 51.45 | 52.35 | 33.79 | Sturgeon | 0.90 | 1.724% | 47.84 | 48.52 | +47.63 | +48.30
oct18 | Prisoners Point | 1343 | 289.7 | 51.73 | 51.24 | 34.88 | QUAL | 0.49 | 0.953% | 43.64 | 42.88 | +42.20 | +40.98
oct18 | Port Chicago | 1278 | 20,225.6 | 3,225.79 | 3,228.11 | 3,656.16 | Sturgeon | 2.32 | 0.072% | 2,918.34 | 2,919.19 | -2,907.03 | -2,907.74
oct18 | Collinsville | 1317 | 7,780.0 | 1,137.26 | 1,142.14 | 2,611.16 | Sturgeon | 4.87 | 0.427% | 865.89 | 868.05 | -340.90 | -353.87
oct18 | Antioch | 1343 | 4,292.4 | 833.34 | 826.94 | 1,831.29 | QUAL | 6.40 | 0.774% | 643.55 | 639.41 | +431.01 | +410.18
oct18 | Jersey Point | 1343 | 1,097.0 | 269.31 | 283.01 | 547.04 | Sturgeon | 13.70 | 4.841% | 201.23 | 217.08 | +95.27 | +117.94
nov02 | Bacon Island | 1344 | 466.8 | 102.12 | 116.86 | 53.17 | Sturgeon | 14.74 | 12.610% | 97.86 | 114.57 | +97.86 | +114.57
nov02 | Middle River | 1314 | 356.3 | 66.24 | 74.96 | 20.05 | Sturgeon | 8.71 | 11.626% | 64.06 | 73.58 | +64.05 | +73.58
nov02 | Prisoners Point | 1344 | 275.0 | 70.49 | 71.82 | 20.87 | Sturgeon | 1.32 | 1.843% | 64.09 | 65.06 | +64.01 | +64.96
nov02 | Port Chicago | 1290 | 19,284.1 | 2,540.02 | 2,543.41 | 3,792.98 | Sturgeon | 3.39 | 0.133% | 2,211.57 | 2,213.71 | -2,178.58 | -2,180.12
nov02 | Collinsville | 1308 | 7,036.8 | 1,265.80 | 1,260.80 | 2,650.74 | QUAL | 5.00 | 0.397% | 1,040.43 | 1,035.74 | +639.47 | +627.56
nov02 | Antioch | 1341 | 4,009.4 | 1,153.92 | 1,139.17 | 2,649.03 | QUAL | 14.75 | 1.294% | 877.14 | 863.07 | +768.59 | +742.90
nov02 | Jersey Point | 1344 | 963.1 | 294.81 | 309.73 | 614.83 | Sturgeon | 14.92 | 4.816% | 251.87 | 267.82 | +168.06 | +183.17

## First five days

Start | Station | N | Mean observed | Sturgeon RMSE | QUAL RMSE | Hold RMSE | Smaller RMSE | Gap | Gap % | Sturgeon MAE | QUAL MAE | Sturgeon bias | QUAL bias
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
oct03 | Bacon Island | 480 | 466.8 | 122.37 | 166.15 | 17.50 | Sturgeon | 43.78 | 26.350% | 121.86 | 164.84 | +121.86 | +164.84
oct03 | Middle River | 480 | 246.6 | 44.08 | 46.14 | 7.86 | Sturgeon | 2.06 | 4.465% | 42.65 | 45.21 | +42.65 | +45.21
oct03 | Prisoners Point | 480 | 300.7 | 41.04 | 42.64 | 64.15 | Sturgeon | 1.60 | 3.756% | 33.36 | 34.70 | +24.01 | +23.84
oct03 | Port Chicago | 449 | 18,612.6 | 2,870.08 | 2,870.35 | 4,050.20 | Sturgeon | 0.27 | 0.009% | 2,526.64 | 2,527.66 | -2,505.71 | -2,505.30
oct03 | Collinsville | 473 | 5,603.9 | 1,682.01 | 1,674.49 | 2,135.89 | QUAL | 7.52 | 0.449% | 1,429.81 | 1,421.98 | +948.23 | +936.51
oct03 | Antioch | 480 | 3,491.5 | 1,841.25 | 1,838.24 | 1,236.48 | QUAL | 3.02 | 0.164% | 1,771.95 | 1,771.18 | +1,771.95 | +1,771.18
oct03 | Jersey Point | 480 | 1,231.3 | 628.17 | 708.65 | 418.26 | Sturgeon | 80.49 | 11.358% | 478.16 | 573.83 | +471.68 | +573.61
oct18 | Bacon Island | 480 | 584.9 | 85.43 | 98.42 | 33.37 | Sturgeon | 12.99 | 13.203% | 83.70 | 97.19 | +83.70 | +97.19
oct18 | Middle River | 480 | 324.6 | 55.85 | 59.32 | 4.88 | Sturgeon | 3.47 | 5.854% | 55.24 | 58.70 | +55.24 | +58.70
oct18 | Prisoners Point | 480 | 298.1 | 59.31 | 57.65 | 27.73 | QUAL | 1.65 | 2.869% | 51.51 | 49.51 | +51.34 | +48.64
oct18 | Port Chicago | 451 | 20,163.3 | 3,685.51 | 3,689.82 | 3,274.53 | Sturgeon | 4.31 | 0.117% | 3,435.95 | 3,439.45 | -3,435.95 | -3,439.45
oct18 | Collinsville | 471 | 7,243.0 | 1,235.79 | 1,241.96 | 2,204.36 | Sturgeon | 6.17 | 0.497% | 963.92 | 966.88 | -303.12 | -319.42
oct18 | Antioch | 480 | 4,098.0 | 770.59 | 754.58 | 1,603.53 | QUAL | 16.01 | 2.122% | 602.15 | 593.52 | +468.44 | +443.48
oct18 | Jersey Point | 480 | 1,123.1 | 164.51 | 193.99 | 388.83 | Sturgeon | 29.48 | 15.195% | 124.00 | 151.20 | +80.71 | +126.52
nov02 | Bacon Island | 480 | 496.4 | 76.17 | 102.07 | 20.22 | Sturgeon | 25.90 | 25.375% | 75.72 | 101.93 | +75.72 | +101.93
nov02 | Middle River | 466 | 363.1 | 59.31 | 75.59 | 26.58 | Sturgeon | 16.28 | 21.540% | 55.19 | 72.85 | +55.16 | +72.85
nov02 | Prisoners Point | 480 | 281.9 | 50.71 | 51.45 | 15.44 | Sturgeon | 0.74 | 1.441% | 44.62 | 44.77 | +44.45 | +44.52
nov02 | Port Chicago | 464 | 18,108.6 | 2,264.87 | 2,264.26 | 3,315.47 | QUAL | 0.61 | 0.027% | 1,957.33 | 1,955.86 | -1,912.49 | -1,910.68
nov02 | Collinsville | 472 | 6,563.5 | 926.26 | 921.70 | 2,736.90 | QUAL | 4.57 | 0.496% | 784.27 | 779.46 | +352.08 | +332.35
nov02 | Antioch | 480 | 3,291.3 | 999.58 | 980.65 | 2,968.71 | QUAL | 18.93 | 1.931% | 706.09 | 691.97 | +574.48 | +548.81
nov02 | Jersey Point | 480 | 731.8 | 208.45 | 240.90 | 455.63 | Sturgeon | 32.45 | 13.470% | 185.54 | 216.40 | +171.52 | +209.24

## Second week

Start | Station | N | Mean observed | Sturgeon RMSE | QUAL RMSE | Hold RMSE | Smaller RMSE | Gap | Gap % | Sturgeon MAE | QUAL MAE | Sturgeon bias | QUAL bias
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
oct03 | Bacon Island | 671 | 602.8 | 160.35 | 190.38 | 137.14 | Sturgeon | 30.03 | 15.774% | 158.51 | 188.44 | +158.51 | +188.44
oct03 | Middle River | 672 | 297.1 | 52.98 | 58.93 | 47.29 | Sturgeon | 5.95 | 10.097% | 51.74 | 57.81 | +51.74 | +57.81
oct03 | Prisoners Point | 672 | 360.5 | 44.25 | 51.32 | 35.29 | Sturgeon | 7.07 | 13.774% | 36.34 | 42.35 | +23.30 | +31.75
oct03 | Port Chicago | 639 | 19,784.5 | 2,810.50 | 2,807.85 | 3,890.13 | QUAL | 2.65 | 0.094% | 2,493.21 | 2,488.78 | -2,457.75 | -2,452.68
oct03 | Collinsville | 661 | 6,891.2 | 1,449.77 | 1,452.79 | 2,012.15 | Sturgeon | 3.02 | 0.208% | 1,168.71 | 1,172.30 | +575.46 | +579.93
oct03 | Antioch | 672 | 4,118.9 | 1,526.28 | 1,521.70 | 1,415.20 | QUAL | 4.58 | 0.301% | 1,413.41 | 1,407.99 | +1,413.28 | +1,407.84
oct03 | Jersey Point | 672 | 1,514.8 | 448.19 | 463.72 | 556.16 | Sturgeon | 15.53 | 3.350% | 321.62 | 337.51 | +297.61 | +320.88
oct18 | Bacon Island | 671 | 537.8 | 60.52 | 69.39 | 78.38 | Sturgeon | 8.87 | 12.789% | 59.09 | 68.15 | +59.09 | +68.15
oct18 | Middle River | 664 | 360.3 | 47.80 | 46.99 | 47.40 | QUAL | 0.82 | 1.739% | 41.37 | 40.46 | +40.96 | +40.03
oct18 | Prisoners Point | 671 | 285.2 | 45.10 | 45.44 | 38.08 | Sturgeon | 0.35 | 0.766% | 38.00 | 38.03 | +35.34 | +35.08
oct18 | Port Chicago | 647 | 20,480.2 | 2,767.18 | 2,766.14 | 3,997.78 | QUAL | 1.04 | 0.038% | 2,446.58 | 2,444.34 | -2,424.23 | -2,421.72
oct18 | Collinsville | 660 | 8,242.0 | 1,093.75 | 1,096.77 | 3,000.93 | Sturgeon | 3.02 | 0.276% | 818.54 | 818.87 | -300.93 | -312.76
oct18 | Antioch | 671 | 4,527.4 | 913.62 | 912.91 | 2,021.29 | QUAL | 0.71 | 0.078% | 714.79 | 713.38 | +456.32 | +437.68
oct18 | Jersey Point | 671 | 1,111.9 | 338.74 | 346.92 | 657.34 | Sturgeon | 8.18 | 2.358% | 270.98 | 278.64 | +97.07 | +103.39
nov02 | Bacon Island | 672 | 444.7 | 121.60 | 130.68 | 69.43 | Sturgeon | 9.08 | 6.945% | 118.18 | 128.09 | +118.18 | +128.09
nov02 | Middle River | 658 | 351.5 | 72.02 | 76.17 | 15.79 | Sturgeon | 4.15 | 5.445% | 71.29 | 75.58 | +71.29 | +75.58
nov02 | Prisoners Point | 672 | 271.2 | 83.47 | 85.02 | 23.31 | Sturgeon | 1.55 | 1.825% | 79.34 | 80.75 | +79.31 | +80.73
nov02 | Port Chicago | 639 | 20,304.4 | 2,729.34 | 2,736.81 | 4,162.69 | Sturgeon | 7.47 | 0.273% | 2,408.00 | 2,414.30 | -2,381.91 | -2,387.26
nov02 | Collinsville | 648 | 7,383.7 | 1,519.99 | 1,513.45 | 2,636.08 | QUAL | 6.55 | 0.432% | 1,281.05 | 1,274.97 | +888.93 | +881.53
nov02 | Antioch | 669 | 4,614.7 | 1,248.76 | 1,236.29 | 2,371.24 | QUAL | 12.47 | 1.009% | 1,007.28 | 994.12 | +904.04 | +879.15
nov02 | Jersey Point | 672 | 1,169.8 | 350.17 | 358.10 | 734.34 | Sturgeon | 7.93 | 2.213% | 301.43 | 307.70 | +158.04 | +156.90

## Do small shifts flip the ordering?

The uniform scale check shifts all readings together by ±3% and separately removes the most influential point. The wider bound allows every reading to move by up to 3% in its own worst direction. Neither is a confidence interval. Nominally aligned stations can still sample different parts of a channel.

Start | Station | Stable to common shift and single point | Stable to independent perturbations | Percentage of squared error in the common component
--- | --- | --- | --- | ---
oct03 | Bacon Island | Yes | Yes | 98.677%
oct03 | Middle River | Yes | Yes | 99.710%
oct03 | Prisoners Point | Yes | Yes | 99.303%
oct03 | Port Chicago | Yes | No | 99.994%
oct03 | Collinsville | Yes | No | 99.984%
oct03 | Antioch | Yes | Yes | 99.987%
oct03 | Jersey Point | Yes | Yes | 99.566%
oct18 | Bacon Island | Yes | Yes | 99.424%
oct18 | Middle River | Yes | Yes | 99.915%
oct18 | Prisoners Point | Yes | Yes | 99.935%
oct18 | Port Chicago | Yes | No | 99.995%
oct18 | Collinsville | Yes | No | 99.969%
oct18 | Antioch | Yes | No | 99.900%
oct18 | Jersey Point | Yes | Yes | 99.610%
nov02 | Bacon Island | Yes | Yes | 99.281%
nov02 | Middle River | Yes | Yes | 99.305%
nov02 | Prisoners Point | Yes | Yes | 99.980%
nov02 | Port Chicago | Yes | No | 99.993%
nov02 | Collinsville | Yes | No | 99.974%
nov02 | Antioch | Yes | Yes | 99.938%
nov02 | Jersey Point | Yes | Yes | 99.759%

The common component is the squared error of the average of the two predictions divided by the average of their squared errors, summed over matching timestamps. A large value says the errors move together. It cannot assign a cause.

## Emmaton has different sampling locations

These runs stay outside the seven-station comparison. The stream matches the upper probe on most of the six checked days.

Start | Sturgeon RMSE | QUAL RMSE | Hold RMSE
--- | --- | --- | ---
oct03 | 1,086.17 | 1,194.38 | 636.81
oct18 | 1,004.99 | 1,097.22 | 1,489.07
nov02 | 1,199.81 | 1,299.31 | 1,870.26
