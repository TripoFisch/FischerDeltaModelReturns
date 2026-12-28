# Where does the repaired model beat holding the last reading?

These are internal 2026 historical runs on the repaired water handoff. Each cell shows Sturgeon / holding the last reading (number of matched observations). Numbers are root mean square errors. Smaller is better. Bold marks a Sturgeon win using the unrounded scores. Comparisons require at least 24 measurements and a reading in the six hours through issue. N/A means the hold was unavailable. A dash means no run.

The first three starts use later boundary information. November 19 has fewer measurements and only 20 hours on day 14. These runs test the local Old River and reserve updates separately. They do not reproduce an issued forecast. No same-clock DSM2 forecast was available. The counts describe this sample, with no weighting by station density or claim of statistical independence.

## Whole period

### Eight independent river gauges (µS/cm)

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old River at Bacon Island | 44.6 / 41.4 (1,344) | 192.5 / 100.8 (1,343) | 123.7 / 53.2 (1,344) | 171.2 / 19.7 (306) | 0 of 4 |
| Middle River at Middle River | **9.9** / 18.3 (1,344) | 55.7 / 34.4 (1,344) | 79.0 / 20.0 (1,314) | 113.1 / 38.0 (309) | 1 of 4 |
| San Joaquin River at Prisoners Point | **15.6** / 25.6 (1,344) | **49.4** / 50.0 (1,344) | 74.0 / 20.9 (1,344) | 87.3 / 48.9 (332) | 2 of 4 |
| San Joaquin River at Antioch | 1589.6 / 971.3 (1,344) | 1651.4 / 1350.6 (1,344) | **1163.2** / 2649.0 (1,341) | **1309.4** / 1351.7 (964) | 2 of 4 |
| San Joaquin River at Jersey Point | 458.1 / 240.0 (1,341) | 611.0 / 526.0 (1,343) | **315.5** / 614.8 (1,344) | **402.0** / 647.3 (1,328) | 2 of 4 |
| Sacramento River at Emmaton | 830.0 / 159.0 (1,344) | 1285.6 / 636.8 (1,344) | **1449.4** / 1870.3 (1,344) | 918.5 / 688.1 (1,189) | 1 of 4 |
| Sacramento River at Port Chicago | **1988.5** / 4267.2 (1,280) | **2863.8** / 3866.6 (1,274) | **2539.3** / 3793.0 (1,290) | **2322.1** / 4263.4 (796) | 4 of 4 |
| Sacramento River at Collinsville | **1372.5** / 1734.9 (1,338) | **1519.1** / 2088.4 (1,325) | **1269.2** / 2650.7 (1,308) | **2005.1** / 2308.2 (1,307) | 4 of 4 |

Sturgeon had lower error in 16 of 32 supported comparisons.

### River gauges used for initialization when both were available (µS/cm)

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old River at Highway 4 | 47.4 / 28.7 (1,344) | No pairs | 135.4 / N/A (617) | 194.8 / 42.1 (286) | 0 of 2 |
| Victoria Canal near Byron | **9.8** / 17.6 (1,342) | 65.6 / 37.8 (1,342) | 104.3 / 6.1 (1,341) | 113.4 / 46.7 (1,221) | 1 of 4 |

Sturgeon had lower error in 1 of 6 supported comparisons.

### Reserve salinity (PSU). Only First Mallard supplied the start.

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| First Mallard | — | — | 1.126 / 1.117 (1,332) | 1.092 / 0.345 (1,310) | 0 of 2 |
| Second Mallard | — | — | 1.614 / 1.008 (1,344) | 1.607 / 0.534 (1,328) | 0 of 2 |

Sturgeon had lower error in 0 of 4 supported comparisons.

## First two days

### Eight independent river gauges (µS/cm)

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old River at Bacon Island | 18.4 / 8.6 (192) | 154.2 / 16.1 (192) | 105.4 / 7.1 (192) | 189.6 / 15.8 (22) | 0 of 3 |
| Middle River at Middle River | 16.0 / 3.1 (192) | 41.7 / 8.8 (192) | 78.7 / 38.0 (184) | 92.6 / 9.2 (28) | 0 of 4 |
| San Joaquin River at Prisoners Point | 21.6 / 13.7 (192) | **46.3** / 71.5 (192) | 49.4 / 12.0 (192) | 101.3 / 18.3 (48) | 1 of 4 |
| San Joaquin River at Antioch | 1432.0 / 979.9 (192) | 2088.3 / 1314.3 (192) | **1012.3** / 2883.3 (192) | **830.9** / 1455.0 (188) | 2 of 4 |
| San Joaquin River at Jersey Point | 414.6 / 177.5 (192) | 766.4 / 410.5 (192) | **264.8** / 431.4 (192) | **312.8** / 418.7 (192) | 2 of 4 |
| Sacramento River at Emmaton | 726.9 / 180.9 (192) | 1224.7 / 543.3 (192) | **1154.0** / 1997.5 (192) | 902.8 / 709.9 (192) | 1 of 4 |
| Sacramento River at Port Chicago | **2482.8** / 4918.3 (174) | **2886.7** / 4561.3 (177) | **1988.2** / 3284.3 (181) | **2361.7** / 3979.2 (185) | 4 of 4 |
| Sacramento River at Collinsville | **1164.3** / 2088.3 (191) | **2143.4** / 2304.6 (189) | **1123.3** / 2707.9 (187) | **1085.2** / 2820.1 (190) | 4 of 4 |

Sturgeon had lower error in 14 of 31 supported comparisons.

### River gauges used for initialization when both were available (µS/cm)

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old River at Highway 4 | 9.0 / 5.9 (192) | No pairs | No pairs | 81.8 / 5.7 (9) | 0 of 1 |
| Victoria Canal near Byron | 10.5 / 6.2 (191) | 48.9 / 6.8 (191) | 105.8 / 3.2 (190) | 55.5 / 6.7 (86) | 0 of 4 |

Sturgeon had lower error in 0 of 5 supported comparisons.

### Reserve salinity (PSU). Only First Mallard supplied the start.

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| First Mallard | — | — | 0.834 / 0.592 (184) | 1.288 / 0.296 (192) | 0 of 2 |
| Second Mallard | — | — | **0.904** / 0.921 (192) | 2.587 / 0.383 (192) | 1 of 2 |

Sturgeon had lower error in 1 of 4 supported comparisons.

## Day 14

### Eight independent river gauges (µS/cm)

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old River at Bacon Island | **46.9** / 91.3 (96) | 158.0 / 156.0 (96) | 177.8 / 85.1 (96) | 103.1 / 30.6 (20) | 1 of 3 |
| Middle River at Middle River | **7.0** / 34.3 (96) | **63.5** / 63.6 (96) | 90.2 / 14.1 (95) | 111.5 / 46.4 (20) | 2 of 3 |
| San Joaquin River at Prisoners Point | **21.9** / 42.0 (96) | 66.0 / 29.8 (96) | 103.0 / 23.8 (96) | 24.1 / 89.9 (20) | 1 of 3 |
| San Joaquin River at Antioch | 1941.3 / 1348.2 (96) | 1534.6 / 1292.7 (96) | **1058.1** / 2386.1 (95) | 1594.7 / 1275.9 (65) | 1 of 4 |
| San Joaquin River at Jersey Point | 523.1 / 406.9 (95) | **252.1** / 435.7 (96) | **291.5** / 464.0 (96) | **581.2** / 778.0 (80) | 3 of 4 |
| Sacramento River at Emmaton | 1030.4 / 273.6 (96) | 1293.2 / 874.8 (96) | **1148.0** / 1477.3 (96) | 718.5 / 597.4 (78) | 1 of 4 |
| Sacramento River at Port Chicago | **1630.6** / 4494.0 (94) | **2888.2** / 4164.5 (89) | **2147.3** / 3487.3 (89) | 3601.5 / 3968.2 (20) | 3 of 3 |
| Sacramento River at Collinsville | **1543.2** / 1860.8 (96) | 2218.1 / 1531.8 (92) | **1614.3** / 2808.5 (89) | 3175.8 / 2394.9 (80) | 2 of 4 |

Sturgeon had lower error in 14 of 28 supported comparisons.

### River gauges used for initialization when both were available (µS/cm)

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old River at Highway 4 | **58.2** / 66.9 (96) | No pairs | 143.0 / N/A (96) | 176.9 / 31.9 (20) | 1 of 1 |
| Victoria Canal near Byron | **12.2** / 34.1 (96) | 80.0 / 69.9 (96) | 106.2 / 8.2 (96) | 116.2 / 58.4 (80) | 1 of 4 |

Sturgeon had lower error in 2 of 5 supported comparisons.

### Reserve salinity (PSU). Only First Mallard supplied the start.

| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |
| --- | ---: | ---: | ---: | ---: | ---: |
| First Mallard | — | — | 1.806 / 1.637 (96) | 1.063 / 0.410 (80) | 0 of 2 |
| Second Mallard | — | — | 2.849 / 1.405 (96) | 1.623 / 0.435 (80) | 0 of 2 |

Sturgeon had lower error in 0 of 4 supported comparisons.
