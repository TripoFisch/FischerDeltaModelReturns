# Delta conductivity · local restart test

The candidate here is **spreadtwice**. See the [study decision](README.md) for its stress tests and adoption status. The [starting benchmark](matched.md) retains the previous Sturgeon analysis. Conductivity is an indicator of dissolved salt. All errors are relative to measurements, in µS/cm. Smaller root mean squared error (RMSE) is better.

## At the same sites as DSM2 QUAL

These three replays have historical external inputs and different starting analyses. They measure reconstructing the same dates. No operational lead time is inferred. Each station-start counts once. The five-station comparison excludes Port Chicago and Prisoners Point, where map support is in doubt. Emmaton has different support and is scored separately.

Lead | Sites | Sturgeon wins | Previous RMSE | Trial RMSE | QUAL RMSE | Hold RMSE | Typical win | Typical loss
---|---:|---:|---:|---:|---:|---:|---:|---:
Full 14 days | 5 | 12/15 | 607.94 | 604.04 | 616.17 | 1,011.56 | 6.82% | 0.25%
Full 14 days | 7 | 15/21 | 853.08 | 850.88 | 859.41 | 1,266.42 | 5.09% | 0.31%
First five days | 5 | 11/15 | 593.32 | 587.98 | 606.86 | 950.60 | 13.23% | 0.54%
First five days | 7 | 14/21 | 851.02 | 847.65 | 860.91 | 1,190.79 | 8.79% | 0.35%
Second week | 5 | 11/15 | 626.97 | 623.63 | 631.68 | 1,053.34 | 5.37% | 0.56%
Second week | 7 | 15/21 | 851.64 | 849.86 | 855.61 | 1,330.83 | 2.52% | 0.35%

Typical margins are median percentage differences among the wins or losses. In the table below positive margins favor the trial. A positive bias means it predicted too much salt.

Site | Lead | Start | Previous | Trial | Bias | QUAL | Hold | Margin vs QUAL | Margin vs hold
---|---|---|---:|---:|---:|---:|---:|---:|---:
Bacon Island | Full 14 days | oct03 | 145.28 | 143.79 | +141.68 | 181.34 | 100.80 | +37.55 | -42.99
Bacon Island | Full 14 days | oct18 | 70.42 | 70.06 | +67.50 | 81.43 | 61.99 | +11.37 | -8.07
Bacon Island | Full 14 days | nov02 | 102.12 | 101.91 | +97.68 | 116.86 | 53.17 | +14.95 | -48.74
Bacon Island | First five days | oct03 | 122.37 | 122.19 | +121.70 | 166.15 | 17.50 | +43.96 | -104.69
Bacon Island | First five days | oct18 | 85.43 | 85.40 | +83.67 | 98.42 | 33.37 | +13.02 | -52.03
Bacon Island | First five days | nov02 | 76.17 | 76.14 | +75.70 | 102.07 | 20.22 | +25.93 | -55.92
Bacon Island | Second week | oct03 | 160.35 | 158.03 | +156.15 | 190.38 | 137.14 | +32.35 | -20.89
Bacon Island | Second week | oct18 | 60.52 | 59.79 | +58.33 | 69.39 | 78.38 | +9.61 | +18.60
Bacon Island | Second week | nov02 | 121.60 | 121.29 | +117.88 | 130.68 | 69.43 | +9.39 | -51.86
Middle River | Full 14 days | oct03 | 48.68 | 48.63 | +47.16 | 53.19 | 34.42 | +4.55 | -14.21
Middle River | Full 14 days | oct18 | 51.45 | 51.60 | +47.82 | 52.35 | 33.79 | +0.75 | -17.81
Middle River | Full 14 days | nov02 | 66.24 | 66.10 | +63.90 | 74.96 | 20.05 | +8.86 | -46.05
Middle River | First five days | oct03 | 44.08 | 44.08 | +42.65 | 46.14 | 7.86 | +2.06 | -36.22
Middle River | First five days | oct18 | 55.85 | 55.88 | +55.27 | 59.32 | 4.88 | +3.44 | -50.99
Middle River | First five days | nov02 | 59.31 | 59.20 | +55.04 | 75.59 | 26.58 | +16.39 | -32.62
Middle River | Second week | oct03 | 52.98 | 52.89 | +51.65 | 58.93 | 47.29 | +6.04 | -5.60
Middle River | Second week | oct18 | 47.80 | 48.07 | +41.27 | 46.99 | 47.40 | -1.08 | -0.67
Middle River | Second week | nov02 | 72.02 | 71.83 | +71.10 | 76.17 | 15.79 | +4.34 | -56.04
Prisoners Point | Full 14 days | oct03 | 42.57 | 42.34 | +19.71 | 46.93 | 49.99 | +4.59 | +7.65
Prisoners Point | Full 14 days | oct18 | 51.73 | 51.66 | +42.14 | 51.24 | 34.88 | -0.41 | -16.78
Prisoners Point | Full 14 days | nov02 | 70.49 | 70.43 | +63.96 | 71.82 | 20.87 | +1.39 | -49.56
Prisoners Point | First five days | oct03 | 41.04 | 41.02 | +23.99 | 42.64 | 64.15 | +1.62 | +23.13
Prisoners Point | First five days | oct18 | 59.31 | 59.30 | +51.33 | 57.65 | 27.73 | -1.65 | -31.57
Prisoners Point | First five days | nov02 | 50.71 | 50.70 | +44.44 | 51.45 | 15.44 | +0.75 | -35.26
Prisoners Point | Second week | oct03 | 44.25 | 43.81 | +22.74 | 51.32 | 35.29 | +7.51 | -8.52
Prisoners Point | Second week | oct18 | 45.10 | 44.96 | +35.24 | 45.44 | 38.08 | +0.49 | -6.87
Prisoners Point | Second week | nov02 | 83.47 | 83.37 | +79.21 | 85.02 | 23.31 | +1.65 | -60.06
Port Chicago | Full 14 days | oct03 | 2,865.02 | 2,873.80 | -2,547.27 | 2,863.56 | 3,866.61 | -10.24 | +992.81
Port Chicago | Full 14 days | oct18 | 3,225.79 | 3,229.16 | -2,910.92 | 3,228.11 | 3,656.16 | -1.05 | +427.00
Port Chicago | Full 14 days | nov02 | 2,540.02 | 2,540.54 | -2,179.28 | 2,543.41 | 3,792.98 | +2.88 | +1,252.45
Port Chicago | First five days | oct03 | 2,870.08 | 2,877.74 | -2,516.53 | 2,870.35 | 4,050.20 | -7.40 | +1,172.46
Port Chicago | First five days | oct18 | 3,685.51 | 3,687.14 | -3,437.67 | 3,689.82 | 3,274.53 | +2.68 | -412.61
Port Chicago | First five days | nov02 | 2,264.87 | 2,265.09 | -1,912.79 | 2,264.26 | 3,315.47 | -0.83 | +1,050.38
Port Chicago | Second week | oct03 | 2,810.50 | 2,819.06 | -2,468.18 | 2,807.85 | 3,890.13 | -11.21 | +1,071.07
Port Chicago | Second week | oct18 | 2,767.18 | 2,771.32 | -2,428.98 | 2,766.14 | 3,997.78 | -5.18 | +1,226.46
Port Chicago | Second week | nov02 | 2,729.34 | 2,729.97 | -2,382.79 | 2,736.81 | 4,162.69 | +6.85 | +1,432.72
Collinsville | Full 14 days | oct03 | 1,516.39 | 1,503.22 | +494.50 | 1,514.68 | 2,088.38 | +11.46 | +585.16
Collinsville | Full 14 days | oct18 | 1,137.26 | 1,143.12 | -360.58 | 1,142.14 | 2,611.16 | -0.98 | +1,468.04
Collinsville | Full 14 days | nov02 | 1,265.80 | 1,264.01 | +633.08 | 1,260.80 | 2,650.74 | -3.20 | +1,386.73
Collinsville | First five days | oct03 | 1,682.01 | 1,652.19 | +889.37 | 1,674.49 | 2,135.89 | +22.30 | +483.70
Collinsville | First five days | oct18 | 1,235.79 | 1,242.14 | -332.18 | 1,241.96 | 2,204.36 | -0.18 | +962.22
Collinsville | First five days | nov02 | 926.26 | 924.95 | +341.14 | 921.70 | 2,736.90 | -3.25 | +1,811.95
Collinsville | Second week | oct03 | 1,449.77 | 1,442.41 | +552.12 | 1,452.79 | 2,012.15 | +10.38 | +569.74
Collinsville | Second week | oct18 | 1,093.75 | 1,097.49 | -313.71 | 1,096.77 | 3,000.93 | -0.72 | +1,903.44
Collinsville | Second week | nov02 | 1,519.99 | 1,518.03 | +885.56 | 1,513.45 | 2,636.08 | -4.58 | +1,118.05
Antioch | Full 14 days | oct03 | 1,624.01 | 1,595.36 | +1,488.23 | 1,620.74 | 1,350.61 | +25.38 | -244.76
Antioch | Full 14 days | oct18 | 833.34 | 825.81 | +420.21 | 826.94 | 1,831.29 | +1.13 | +1,005.48
Antioch | Full 14 days | nov02 | 1,153.92 | 1,150.54 | +764.81 | 1,139.17 | 2,649.03 | -11.37 | +1,498.50
Antioch | First five days | oct03 | 1,841.25 | 1,805.92 | +1,736.53 | 1,838.24 | 1,236.48 | +32.32 | -569.44
Antioch | First five days | oct18 | 770.59 | 760.11 | +456.12 | 754.58 | 1,603.53 | -5.53 | +843.42
Antioch | First five days | nov02 | 999.58 | 994.54 | +569.68 | 980.65 | 2,968.71 | -13.89 | +1,974.18
Antioch | Second week | oct03 | 1,526.28 | 1,503.80 | +1,389.25 | 1,521.70 | 1,415.20 | +17.91 | -88.60
Antioch | Second week | oct18 | 913.62 | 907.73 | +446.82 | 912.91 | 2,021.29 | +5.19 | +1,113.57
Antioch | Second week | nov02 | 1,248.76 | 1,246.31 | +901.02 | 1,236.29 | 2,371.24 | -10.02 | +1,124.93
Jersey Point | Full 14 days | oct03 | 539.99 | 533.40 | +365.92 | 585.17 | 526.03 | +51.77 | -7.37
Jersey Point | Full 14 days | oct18 | 269.31 | 268.61 | +92.81 | 283.01 | 547.04 | +14.39 | +278.43
Jersey Point | Full 14 days | nov02 | 294.81 | 294.41 | +167.15 | 309.73 | 614.83 | +15.32 | +320.42
Jersey Point | First five days | oct03 | 628.17 | 625.24 | +468.52 | 708.65 | 418.26 | +83.41 | -206.97
Jersey Point | First five days | oct18 | 164.51 | 163.71 | +79.45 | 193.99 | 388.83 | +30.28 | +225.12
Jersey Point | First five days | nov02 | 208.45 | 208.03 | +171.06 | 240.90 | 455.63 | +32.87 | +247.59
Jersey Point | Second week | oct03 | 448.19 | 438.81 | +287.92 | 463.72 | 556.16 | +24.91 | +117.35
Jersey Point | Second week | oct18 | 338.74 | 338.19 | +93.81 | 346.92 | 657.34 | +8.73 | +319.15
Jersey Point | Second week | nov02 | 350.17 | 349.82 | +156.81 | 358.10 | 734.34 | +8.28 | +384.53

## How far off was the trial across the Delta?

These six historical starts cover August 19, September 3, October 3 and 18 and November 2 and 19. The last has 332 hours, the rest 336. Each station needs 24 readings within the window. Means here give each eligible date equal weight. The hold repeats the last observation. Two eligible records lack a hold. Only common records enter the win count. Eight stations were kept out of the starting analysis. A positive change in error is worse.

Station | Use in analysis | Starts | Previous | Trial | Bias | Change | Hold wins by trial | Week two | Last day
---|---|---:|---:|---:|---:|---:|---:|---:|---:
OH4 | Input allowed | 4 | 92.84 | 92.55 | +65.03 | -0.31% | 0/3 | 94.61 | 68.14
VCU | Input allowed | 6 | 61.14 | 61.03 | +46.34 | -0.18% | 1/6 | 63.08 | 64.91
Old R at Bacon Island | Excluded | 6 | 94.25 | 93.76 | +65.84 | -0.53% | 1/6 | 96.62 | 86.08
Middle R at Middle River | Excluded | 6 | 53.24 | 53.21 | +38.21 | -0.06% | 1/6 | 52.26 | 42.13
San Joaquin R at Prisoners Point | Excluded | 6 | 49.41 | 49.35 | +26.47 | -0.13% | 2/6 | 45.40 | 48.09
Sacramento R at Port Chicago | Excluded | 6 | 2,458.06 | 2,460.34 | -1,745.78 | +0.09% | 6/6 | 2,544.25 | 2,141.93
Sacramento R at Collinsville | Excluded | 6 | 1,399.47 | 1,396.76 | +418.23 | -0.19% | 5/6 | 1,542.21 | 1,810.60
Sacramento R at Emmaton | Excluded | 6 | 861.40 | 854.80 | +449.50 | -0.77% | 2/6 | 943.22 | 874.95
San Joaquin R at Antioch | Excluded | 6 | 1,278.16 | 1,270.56 | +925.76 | -0.59% | 3/6 | 1,364.34 | 1,421.07
San Joaquin R at Jersey Point | Excluded | 6 | 355.66 | 354.20 | +159.94 | -0.41% | 3/6 | 386.95 | 384.61
Holland Cut near Bethel Island | Input allowed | 6 | 78.98 | 78.51 | +28.19 | -0.59% | 3/6 | 79.97 | 72.03
Sacramento R at Mallard Island | Input allowed | 6 | 1,259.15 | 1,257.05 | +265.55 | -0.17% | 6/6 | 1,379.01 | 983.73
Grizzly Bay | Input allowed | 6 | 1,013.51 | 1,014.34 | -386.94 | +0.08% | 6/6 | 1,017.97 | 828.63
Hunter Cut at Montezuma Slough | Input allowed | 6 | 1,807.24 | 1,808.30 | -313.20 | +0.06% | 6/6 | 2,059.22 | 2,097.06
Montezuma Slough at Beldon Landing | No support | 0 | — | — | — | — | — | — | —
Montezuma Slough at Roaring River | Input allowed | 6 | 1,282.68 | 1,275.79 | +161.35 | -0.54% | 3/6 | 1,360.54 | 1,291.82
Montezuma Slough at National Steel | Input allowed | 5 | 1,059.05 | 1,035.53 | +751.42 | -2.22% | 3/5 | 1,072.06 | 1,150.71
Sacramento R near Sherman Island | Input allowed | 5 | 778.81 | 771.72 | +524.38 | -0.91% | 3/5 | 839.04 | 761.52
Threemile Slough at San Joaquin R | Input allowed | 5 | 473.08 | 469.99 | +223.93 | -0.65% | 0/5 | 539.86 | 456.13
Sacramento R at Rio Vista Bridge | Input allowed | 6 | 134.66 | 134.13 | +79.96 | -0.39% | 0/6 | 153.04 | 139.88
Cache Slough at Liberty Island | Input allowed | 6 | 18.76 | 18.74 | -17.32 | -0.09% | 1/6 | 18.09 | 19.18
Georgiana Slough at Sacramento R | Input allowed | 6 | 11.06 | 11.06 | -8.27 | -0.02% | 4/6 | 13.50 | 16.48
Sacramento R at Hood | Input allowed | 6 | 11.12 | 11.12 | -6.80 | -0.00% | 3/6 | 13.69 | 7.53
False River near Oakley | Input allowed | 6 | 238.50 | 237.44 | +92.93 | -0.45% | 4/6 | 256.80 | 266.36
Dutch Slough at Jersey Island | Input allowed | 6 | 199.80 | 198.75 | +132.64 | -0.53% | 1/6 | 208.73 | 243.66
Turner Cut near Holt | Input allowed | 6 | 46.47 | 45.66 | -16.36 | -1.75% | 1/6 | 39.57 | 39.60
Victoria Island | Input allowed | 5 | 55.82 | 55.75 | +45.05 | -0.12% | 1/5 | 56.73 | 62.16
West Canal at Clifton Court Intake | Input allowed | 5 | 86.89 | 86.08 | +56.24 | -0.94% | 1/5 | 88.71 | 93.25
Old R at Clifton Court Intake | Input allowed | 5 | 79.98 | 79.12 | +53.95 | -1.08% | 1/5 | 78.42 | 88.26
Old R upstream of Mountain House Creek | Input allowed | 5 | 203.16 | 199.61 | -69.47 | -1.75% | 2/5 | 189.73 | 187.52
Old R above Doughty Cut | Input allowed | 5 | 113.80 | 113.87 | +16.33 | +0.06% | 3/5 | 136.63 | 117.20
Union Island | Input allowed | 5 | 113.28 | 113.19 | -9.26 | -0.08% | 3/5 | 131.07 | 101.13
Old R near Tracy | Input allowed | 6 | 117.67 | 117.70 | +53.94 | +0.03% | 1/6 | 116.41 | 159.31
Old R at Tracy Wildlife Association | Input allowed | 5 | 116.70 | 116.44 | +48.31 | -0.22% | 1/5 | 117.12 | 138.78
Doughty Cut above Grant Line Canal | Input allowed | 5 | 99.02 | 99.28 | +58.45 | +0.26% | 1/5 | 118.77 | 140.82
Grant Line Canal East | Input allowed | 5 | 134.42 | 134.51 | +71.86 | +0.06% | 1/4 | 138.95 | 166.87
Grant Line Canal | Input allowed | 6 | 132.06 | 131.41 | +19.70 | -0.49% | 4/6 | 129.14 | 141.15
Middle R at Undine Road | Input allowed | 5 | 128.61 | 126.07 | -11.43 | -1.97% | 3/5 | 143.31 | 153.23
Middle R at Tracy Blvd | Input allowed | 5 | 195.33 | 191.48 | -117.80 | -1.97% | 1/5 | 158.78 | 178.04
Tom Paine Slough near Pescadero | Input allowed | 5 | 472.18 | 472.21 | +357.16 | +0.01% | 2/5 | 463.40 | 403.56
San Joaquin R at Mossdale Bridge | Input allowed | 6 | 131.03 | 131.02 | +15.44 | -0.01% | 2/6 | 173.44 | 132.76
San Joaquin R at Garwood Bridge | Input allowed | 5 | 154.05 | 151.66 | -89.64 | -1.55% | 1/5 | 158.07 | 177.87
Rough and Ready Island | Input allowed | 5 | 170.26 | 166.03 | -136.06 | -2.48% | 1/5 | 156.77 | 156.41

See [every supported interval](localization-effects.json), [each paired station score](localization-scores.json) and the [competitor comparisons](localization-paired.json).
