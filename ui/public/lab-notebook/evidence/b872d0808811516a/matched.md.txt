# Measured error by station and start

Each number is the root mean square error at the same times. Smaller is closer. The controls are historical simulations. Hold keeps the last available reading. Mean keeps the preceding 25-hour mean. A dash means there was no comparison. Results with fewer than 24 readings do not count towards paired totals.

Old River stations report conductivity in µS/cm. FFFC1 and RYEC1 report practical salinity at First and Second Mallard. These runs share several stations and dates. Do not add them together as independent tests.

November 19 ends at hour 332. Its sparse Old River times do not describe a complete 14-day forecast. The earlier starts include later measurements at the model boundaries. No matched DSM2 conductivity or marsh salinity forecast is available.

The precision shows small numerical differences between alternatives. It does not indicate sensor accuracy. [All bands](scores.json) and [the two-junction test](stagger.json) include bias, mean absolute error and sample counts.

## Holland Cut and Bacon Island

Divided and connected use +1.7 m. Low uses +1.0 m. Ordered gives priority to water already on each side of the long junction. Half uses half that transfer. Each experiment starts from the original control.

### September 3

Original beat hold at 5 of 10 eligible stations and the mean at 5 of 10.

| Site | Readings | Hold | Mean | Original | Divided | Connected | Divided low | Connected low | Half | Ordered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| OH4 | 1344 | 28.67114 | 30.92255 | 47.36427 | 47.36493 | 47.36431 | 47.36472 | 47.36432 | 47.36769 | 47.37110 |
| VCU | 1342 | 17.58918 | 15.65944 | 9.79335 | 9.79332 | 9.79335 | 9.79333 | 9.79335 | 9.79311 | 9.79287 |
| Old R at Bacon Island | 1344 | 41.36155 | 44.38517 | 44.63238 | 44.63309 | 44.63240 | 44.63287 | 44.63241 | 44.63735 | 44.64231 |
| Middle R at Middle River | 1344 | 18.34392 | 19.03598 | 9.85644 | 9.85642 | 9.85644 | 9.85643 | 9.85644 | 9.85634 | 9.85623 |
| San Joaquin R at Prisoners Point | 1344 | 25.64474 | 28.88862 | 15.57873 | 15.57872 | 15.57873 | 15.57872 | 15.57873 | 15.57862 | 15.57851 |
| Sacramento R at Port Chicago | 1280 | 4267.18495 | 4293.45461 | 1988.54449 | 1988.54449 | 1988.54449 | 1988.54449 | 1988.54449 | 1988.54449 | 1988.54449 |
| Sacramento R at Collinsville | 1338 | 1734.93385 | 1951.82077 | 1372.52352 | 1372.52351 | 1372.52352 | 1372.52351 | 1372.52352 | 1372.52349 | 1372.52346 |
| Sacramento R at Emmaton | 1344 | 158.98363 | 170.15924 | 830.03310 | 830.03309 | 830.03310 | 830.03309 | 830.03310 | 830.03300 | 830.03290 |
| San Joaquin R at Antioch | 1344 | 971.34692 | 1001.32099 | 1589.59075 | 1589.59074 | 1589.59075 | 1589.59074 | 1589.59075 | 1589.59066 | 1589.59058 |
| San Joaquin R at Jersey Point | 1341 | 239.95911 | 269.57320 | 458.13708 | 458.13702 | 458.13708 | 458.13704 | 458.13708 | 458.13664 | 458.13620 |

#### Where the water came from

Shares apply to the receiving channel at that junction during inflow. Net water is positive toward the junction. A large negative value can accompany an incoming contribution during the other half of the tide. Unassigned input and rounding can keep the percentages from summing to 100.

| Junction | Receiving | From | Gross water share | Gross tracer share | Donor µS/cm | Net million m³ |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 99 | 115 | 116 | 0.36% | 0.35% | 327.2 | -29.25 |
| 99 | 115 | 117 | 86.49% | 88.46% | 340.5 | +103.54 |
| 99 | 115 | 118 | 13.16% | 11.19% | 283.1 | +47.70 |
| 97 | 111 | 114 | 28.08% | 26.63% | 309.4 | +73.78 |
| 97 | 111 | 115 | 71.92% | 73.37% | 332.8 | +122.00 |
| 94 | 107 and 108 | 107 | 0.10% | 0.09% | 309.3 | -88.41 |
| 94 | 107 and 108 | 108 | 0.04% | 0.04% | 319.2 | -107.38 |
| 94 | 107 and 108 | 111 | 99.87% | 99.87% | 323.8 | +195.79 |
| 93 | 106 | 107 | 46.11% | 46.24% | 322.6 | +88.41 |
| 93 | 106 | 108 | 52.51% | 52.26% | 320.1 | +107.39 |
| 93 | 106 | 244 | 1.31% | 1.27% | 312.9 | -15.42 |
| 92 | 106 | 105 | 100.00% | 100.00% | 318.1 | -180.15 |

#### Error by time ahead

| Site | Hours | Readings | Hold | Mean | Original | Trial |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Old R at Bacon Island | 0-48 | 192 | 8.64551 | 10.70083 | 18.37379 | 18.37378 |
| Old R at Bacon Island | 48-120 | 288 | 9.14334 | 12.06570 | 20.88232 | 20.88228 |
| Old R at Bacon Island | 120-240 | 480 | 20.86799 | 24.77950 | 55.35914 | 55.35916 |
| Old R at Bacon Island | 240-336 | 384 | 73.09793 | 77.20869 | 51.43470 | 51.43475 |
| Old R at Bacon Island | 312-336 | 96 | 91.29131 | 95.53774 | 46.85507 | 46.85515 |

The trial is the connected column above. The last row is part of the preceding band.

### October 3

Original beat hold at 3 of 9 eligible stations and the mean at 3 of 9.

| Site | Readings | Hold | Mean | Original | Divided | Connected | Divided low | Connected low | Half | Ordered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| OH4 | 0 | - | - | - | - | - | - | - | - | - |
| VCU | 1342 | 37.83459 | 36.32794 | 65.56730 | 65.56715 | 65.56728 | 65.56720 | 65.56728 | 65.56658 | 65.56586 |
| Old R at Bacon Island | 1343 | 100.79611 | 105.83235 | 192.54536 | 192.54820 | 192.54553 | 192.54730 | 192.54556 | 192.55726 | 192.56915 |
| Middle R at Middle River | 1344 | 34.42111 | 39.66026 | 55.71003 | 55.70984 | 55.71001 | 55.70990 | 55.71001 | 55.70913 | 55.70822 |
| San Joaquin R at Prisoners Point | 1344 | 49.98932 | 69.95647 | 49.35085 | 49.35060 | 49.35082 | 49.35068 | 49.35082 | 49.34960 | 49.34835 |
| Sacramento R at Port Chicago | 1274 | 3866.61085 | 3856.34048 | 2863.82507 | 2863.82508 | 2863.82507 | 2863.82507 | 2863.82507 | 2863.82508 | 2863.82508 |
| Sacramento R at Collinsville | 1325 | 2088.38091 | 2412.73112 | 1519.11482 | 1519.11480 | 1519.11482 | 1519.11481 | 1519.11482 | 1519.11476 | 1519.11470 |
| Sacramento R at Emmaton | 1344 | 636.80881 | 686.26915 | 1285.63065 | 1285.63060 | 1285.63065 | 1285.63062 | 1285.63065 | 1285.63043 | 1285.63020 |
| San Joaquin R at Antioch | 1344 | 1350.60660 | 1487.95290 | 1651.41990 | 1651.41984 | 1651.41990 | 1651.41986 | 1651.41989 | 1651.41964 | 1651.41939 |
| San Joaquin R at Jersey Point | 1343 | 526.03179 | 579.24035 | 611.02456 | 611.02435 | 611.02455 | 611.02441 | 611.02455 | 611.02370 | 611.02285 |

#### Where the water came from

Shares apply to the receiving channel at that junction during inflow. Net water is positive toward the junction. A large negative value can accompany an incoming contribution during the other half of the tide. Unassigned input and rounding can keep the percentages from summing to 100.

| Junction | Receiving | From | Gross water share | Gross tracer share | Donor µS/cm | Net million m³ |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 99 | 115 | 116 | 0.24% | 0.23% | 739.8 | -18.15 |
| 99 | 115 | 117 | 87.89% | 89.52% | 767.5 | +50.69 |
| 99 | 115 | 118 | 11.87% | 10.24% | 650.5 | +33.35 |
| 97 | 111 | 114 | 27.58% | 26.42% | 711.3 | +50.92 |
| 97 | 111 | 115 | 72.42% | 73.58% | 754.3 | +65.93 |
| 94 | 107 and 108 | 107 | 0.07% | 0.08% | 745.2 | -54.11 |
| 94 | 107 and 108 | 108 | 0.06% | 0.07% | 749.6 | -62.89 |
| 94 | 107 and 108 | 111 | 99.86% | 99.86% | 738.2 | +117.00 |
| 93 | 106 | 107 | 46.63% | 46.77% | 734.9 | +54.13 |
| 93 | 106 | 108 | 52.35% | 52.20% | 730.5 | +62.99 |
| 93 | 106 | 244 | 0.95% | 0.94% | 723.3 | -9.80 |
| 92 | 106 | 105 | 100.00% | 100.00% | 743.5 | -107.24 |

#### Error by time ahead

| Site | Hours | Readings | Hold | Mean | Original | Trial |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Old R at Bacon Island | 0-48 | 192 | 16.11612 | 12.54390 | 154.15419 | 154.15408 |
| Old R at Bacon Island | 48-120 | 288 | 18.36333 | 21.23445 | 188.84216 | 188.84238 |
| Old R at Bacon Island | 120-240 | 480 | 101.90808 | 108.11612 | 205.89949 | 205.89992 |
| Old R at Bacon Island | 240-336 | 383 | 149.08579 | 155.58714 | 195.29402 | 195.29394 |
| Old R at Bacon Island | 312-336 | 96 | 155.98447 | 162.52450 | 158.04443 | 158.04384 |

The trial is the connected column above. The last row is part of the preceding band.

### November 2

Original beat hold at 5 of 9 eligible stations and the mean at 4 of 9.

| Site | Readings | Hold | Mean | Original | Divided | Connected | Divided low | Connected low | Half | Ordered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| OH4 | 617 | - | - | 135.42528 | 135.42522 | 135.42515 | 135.42523 | 135.42518 | 135.42929 | 135.43330 |
| VCU | 1341 | 6.09941 | 6.39616 | 104.26625 | 104.26623 | 104.26624 | 104.26624 | 104.26624 | 104.26642 | 104.26660 |
| Old R at Bacon Island | 1344 | 53.17500 | 54.77605 | 123.72861 | 123.72900 | 123.72850 | 123.72887 | 123.72854 | 123.73297 | 123.73732 |
| Middle R at Middle River | 1314 | 20.04523 | 27.60698 | 79.01904 | 79.01905 | 79.01904 | 79.01905 | 79.01904 | 79.01912 | 79.01919 |
| San Joaquin R at Prisoners Point | 1344 | 20.86912 | 20.98898 | 74.00227 | 74.00224 | 74.00227 | 74.00225 | 74.00227 | 74.00181 | 74.00136 |
| Sacramento R at Port Chicago | 1290 | 3792.98402 | 3849.50840 | 2539.29167 | 2539.29167 | 2539.29167 | 2539.29167 | 2539.29167 | 2539.29167 | 2539.29167 |
| Sacramento R at Collinsville | 1308 | 2650.73903 | 2127.13462 | 1269.22365 | 1269.22365 | 1269.22365 | 1269.22365 | 1269.22365 | 1269.22364 | 1269.22363 |
| Sacramento R at Emmaton | 1344 | 1870.26305 | 1054.63146 | 1449.41278 | 1449.41279 | 1449.41279 | 1449.41279 | 1449.41279 | 1449.41278 | 1449.41277 |
| San Joaquin R at Antioch | 1341 | 2649.03487 | 1840.48408 | 1163.21553 | 1163.21554 | 1163.21553 | 1163.21553 | 1163.21553 | 1163.21551 | 1163.21548 |
| San Joaquin R at Jersey Point | 1344 | 614.83238 | 597.23655 | 315.53510 | 315.53513 | 315.53512 | 315.53512 | 315.53512 | 315.53487 | 315.53464 |

#### Where the water came from

Shares apply to the receiving channel at that junction during inflow. Net water is positive toward the junction. A large negative value can accompany an incoming contribution during the other half of the tide. Unassigned input and rounding can keep the percentages from summing to 100.

| Junction | Receiving | From | Gross water share | Gross tracer share | Donor µS/cm | Net million m³ |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 99 | 115 | 116 | 0.20% | 0.20% | 580.9 | -5.01 |
| 99 | 115 | 117 | 89.35% | 89.96% | 587.8 | -3.00 |
| 99 | 115 | 118 | 10.45% | 9.84% | 549.4 | +16.25 |
| 97 | 111 | 114 | 26.96% | 26.56% | 573.7 | +25.01 |
| 97 | 111 | 115 | 73.04% | 73.44% | 585.6 | +8.30 |
| 94 | 107 and 108 | 107 | 0.08% | 0.08% | 586.2 | -18.01 |
| 94 | 107 and 108 | 108 | 0.11% | 0.11% | 589.9 | -15.57 |
| 94 | 107 and 108 | 111 | 99.81% | 99.81% | 584.9 | +33.58 |
| 93 | 106 | 107 | 47.03% | 46.92% | 585.8 | +18.05 |
| 93 | 106 | 108 | 52.01% | 52.05% | 587.7 | +15.75 |
| 93 | 106 | 244 | 0.88% | 0.88% | 585.7 | -1.79 |
| 92 | 106 | 105 | 100.00% | 100.00% | 589.0 | -31.86 |

#### Error by time ahead

| Site | Hours | Readings | Hold | Mean | Original | Trial |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Old R at Bacon Island | 0-48 | 192 | 7.08615 | 8.60616 | 105.40803 | 105.40800 |
| Old R at Bacon Island | 48-120 | 288 | 25.44984 | 27.18230 | 111.64066 | 111.64029 |
| Old R at Bacon Island | 120-240 | 480 | 51.85487 | 53.66064 | 109.48744 | 109.48723 |
| Old R at Bacon Island | 240-336 | 384 | 77.61762 | 79.44139 | 153.92585 | 153.92592 |
| Old R at Bacon Island | 312-336 | 96 | 85.13531 | 86.96359 | 177.76614 | 177.76626 |

The trial is the connected column above. The last row is part of the preceding band.

### November 19

Original beat hold at 4 of 10 eligible stations and the mean at 4 of 10.

| Site | Readings | Hold | Mean | Original | Divided | Connected | Divided low | Connected low | Half | Ordered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| OH4 | 286 | 42.05611 | 46.23224 | 194.77065 | 194.77068 | 194.77052 | 194.77067 | 194.77056 | 194.77516 | 194.77966 |
| VCU | 1221 | 46.69462 | 54.08362 | 113.39427 | 113.39429 | 113.39427 | 113.39428 | 113.39427 | 113.39419 | 113.39412 |
| Old R at Bacon Island | 306 | 19.72176 | 23.54488 | 171.20865 | 171.20843 | 171.20845 | 171.20850 | 171.20850 | 171.21424 | 171.21982 |
| Middle R at Middle River | 309 | 37.95629 | 44.12831 | 113.10943 | 113.10946 | 113.10944 | 113.10945 | 113.10944 | 113.10933 | 113.10923 |
| San Joaquin R at Prisoners Point | 332 | 48.92600 | 47.82338 | 87.29596 | 87.29595 | 87.29597 | 87.29595 | 87.29596 | 87.29553 | 87.29509 |
| Sacramento R at Port Chicago | 796 | 4263.38886 | 4456.45051 | 2322.12841 | 2322.12841 | 2322.12841 | 2322.12841 | 2322.12841 | 2322.12841 | 2322.12842 |
| Sacramento R at Collinsville | 1307 | 2308.16421 | 2024.04855 | 2005.06809 | 2005.06809 | 2005.06809 | 2005.06809 | 2005.06809 | 2005.06815 | 2005.06822 |
| Sacramento R at Emmaton | 1189 | 688.08139 | 899.24298 | 918.45183 | 918.45183 | 918.45182 | 918.45183 | 918.45182 | 918.45187 | 918.45192 |
| San Joaquin R at Antioch | 964 | 1351.68798 | 1666.18693 | 1309.40620 | 1309.40620 | 1309.40620 | 1309.40620 | 1309.40620 | 1309.40629 | 1309.40637 |
| San Joaquin R at Jersey Point | 1328 | 647.30580 | 491.84829 | 401.97736 | 401.97737 | 401.97735 | 401.97736 | 401.97736 | 401.97761 | 401.97785 |

#### Where the water came from

Shares apply to the receiving channel at that junction during inflow. Net water is positive toward the junction. A large negative value can accompany an incoming contribution during the other half of the tide. Unassigned input and rounding can keep the percentages from summing to 100.

| Junction | Receiving | From | Gross water share | Gross tracer share | Donor µS/cm | Net million m³ |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 99 | 115 | 116 | 0.28% | 0.27% | 533.2 | -14.41 |
| 99 | 115 | 117 | 87.70% | 88.64% | 544.5 | +39.50 |
| 99 | 115 | 118 | 12.02% | 11.09% | 496.9 | +30.44 |
| 97 | 111 | 114 | 27.45% | 27.01% | 529.4 | +45.69 |
| 97 | 111 | 115 | 72.55% | 72.99% | 541.2 | +55.44 |
| 94 | 107 and 108 | 107 | 0.07% | 0.07% | 540.9 | -47.01 |
| 94 | 107 and 108 | 108 | 0.07% | 0.07% | 542.0 | -53.73 |
| 94 | 107 and 108 | 111 | 99.85% | 99.85% | 540.3 | +100.75 |
| 93 | 106 | 107 | 46.51% | 46.39% | 540.8 | +46.96 |
| 93 | 106 | 108 | 52.39% | 52.33% | 541.6 | +53.48 |
| 93 | 106 | 244 | 0.96% | 0.97% | 542.4 | -11.75 |
| 92 | 106 | 105 | 100.00% | 100.00% | 539.4 | -88.69 |

#### Error by time ahead

| Site | Hours | Readings | Hold | Mean | Original | Trial |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Old R at Bacon Island | 0-48 | 22 | 15.79845 | 21.03719 | 189.58774 | 189.58773 |
| Old R at Bacon Island | 48-120 | 72 | 20.04197 | 25.78430 | 191.44187 | 191.44152 |
| Old R at Bacon Island | 120-240 | 120 | 21.05845 | 26.67534 | 174.04093 | 174.04083 |
| Old R at Bacon Island | 240-336 | 92 | 18.47178 | 17.01714 | 143.90552 | 143.90523 |
| Old R at Bacon Island | 312-336 | 20 | 30.55732 | 25.67434 | 103.13356 | 103.13323 |

The trial is the connected column above. The last row is part of the preceding band.

## Mallard marshes

Banks combines 1 m lidar with 2 m bathymetry. Higher and lower shift the bank elevations by 15 cm. DWR uses the state grid for both.

### November 2

Original beat hold at 5 of 10 eligible stations and the mean at 4 of 10.

| Site | Readings | Hold | Mean | Original | Banks | Higher | Lower | DWR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FFFC1 | 1332 | 1.11723 | 0.87739 | 1.12561 | 1.12855 | 1.12822 | 1.12921 | 1.12974 |
| RYEC1 | 1344 | 1.00794 | 0.95090 | 1.61450 | 1.61525 | 1.61511 | 1.61548 | 1.61560 |
| Old R at Bacon Island | 1344 | 53.17500 | 54.77605 | 123.76607 | 123.76607 | 123.76607 | 123.76607 | 123.76607 |
| Middle R at Middle River | 1314 | 20.04523 | 27.60698 | 79.02944 | 79.02944 | 79.02944 | 79.02944 | 79.02944 |
| San Joaquin R at Prisoners Point | 1344 | 20.86912 | 20.98898 | 74.01738 | 74.01738 | 74.01738 | 74.01738 | 74.01738 |
| Sacramento R at Port Chicago | 1290 | 3792.98402 | 3849.50840 | 2541.47770 | 2541.47881 | 2541.47852 | 2541.47911 | 2541.47910 |
| Sacramento R at Collinsville | 1308 | 2650.73903 | 2127.13462 | 1268.28928 | 1268.28858 | 1268.28876 | 1268.28839 | 1268.28841 |
| Sacramento R at Emmaton | 1344 | 1870.26305 | 1054.63146 | 1449.58725 | 1449.58712 | 1449.58715 | 1449.58708 | 1449.58709 |
| San Joaquin R at Antioch | 1341 | 2649.03487 | 1840.48408 | 1163.00220 | 1163.00177 | 1163.00188 | 1163.00165 | 1163.00167 |
| San Joaquin R at Jersey Point | 1344 | 614.83238 | 597.23655 | 315.59233 | 315.59234 | 315.59234 | 315.59234 | 315.59234 |

#### Error by time ahead

| Site | Hours | Readings | Hold | Mean | Original | Trial |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| FFFC1 | 0-48 | 184 | 0.59202 | 0.53467 | 0.83392 | 0.83232 |
| FFFC1 | 48-120 | 284 | 0.85002 | 0.67050 | 0.92065 | 0.90865 |
| FFFC1 | 120-240 | 480 | 1.14152 | 0.88903 | 0.99530 | 0.99430 |
| FFFC1 | 240-336 | 384 | 1.41371 | 1.10131 | 1.48207 | 1.49649 |
| FFFC1 | 312-336 | 96 | 1.63682 | 1.31976 | 1.80584 | 1.81813 |
| RYEC1 | 0-48 | 192 | 0.92105 | 0.91855 | 0.90358 | 0.90144 |
| RYEC1 | 48-120 | 288 | 0.77701 | 0.78693 | 0.84468 | 0.84028 |
| RYEC1 | 120-240 | 480 | 0.79678 | 0.74529 | 1.07681 | 1.08232 |
| RYEC1 | 240-336 | 384 | 1.37306 | 1.25862 | 2.59429 | 2.59450 |
| RYEC1 | 312-336 | 96 | 1.40464 | 1.28313 | 2.84875 | 2.84735 |

The trial is the banks column above. The last row is part of the preceding band.

### November 19

Original beat hold at 4 of 10 eligible stations and the mean at 4 of 10.

| Site | Readings | Hold | Mean | Original | Banks | Higher | Lower | DWR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FFFC1 | 1310 | 0.34534 | 0.70487 | 1.09187 | 1.08732 | 1.08853 | 1.08626 | 1.08533 |
| RYEC1 | 1328 | 0.53398 | 0.56983 | 1.60690 | 1.60335 | 1.60406 | 1.60256 | 1.60386 |
| Old R at Bacon Island | 306 | 19.72176 | 23.54488 | 175.42119 | 175.42119 | 175.42119 | 175.42119 | 175.42119 |
| Middle R at Middle River | 309 | 37.95629 | 44.12831 | 114.59605 | 114.59605 | 114.59605 | 114.59605 | 114.59605 |
| San Joaquin R at Prisoners Point | 332 | 48.92600 | 47.82338 | 87.31054 | 87.31054 | 87.31054 | 87.31054 | 87.31054 |
| Sacramento R at Port Chicago | 796 | 4263.38886 | 4456.45051 | 2320.58243 | 2320.58333 | 2320.58314 | 2320.58352 | 2320.58357 |
| Sacramento R at Collinsville | 1307 | 2308.16421 | 2024.04855 | 2004.41932 | 2004.41960 | 2004.41954 | 2004.41965 | 2004.41969 |
| Sacramento R at Emmaton | 1189 | 688.08139 | 899.24298 | 918.45412 | 918.45412 | 918.45412 | 918.45413 | 918.45413 |
| San Joaquin R at Antioch | 964 | 1351.68798 | 1666.18693 | 1309.08021 | 1309.08037 | 1309.08034 | 1309.08041 | 1309.08042 |
| San Joaquin R at Jersey Point | 1328 | 647.30580 | 491.84829 | 401.96638 | 401.96638 | 401.96638 | 401.96638 | 401.96638 |

#### Error by time ahead

| Site | Hours | Readings | Hold | Mean | Original | Trial |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| FFFC1 | 0-48 | 192 | 0.29554 | 0.54208 | 1.28834 | 1.29295 |
| FFFC1 | 48-120 | 288 | 0.26412 | 0.76511 | 1.19734 | 1.20365 |
| FFFC1 | 120-240 | 470 | 0.37334 | 0.74499 | 0.89213 | 0.88334 |
| FFFC1 | 240-336 | 360 | 0.38680 | 0.67698 | 1.12561 | 1.11031 |
| FFFC1 | 312-336 | 80 | 0.40957 | 0.72218 | 1.06297 | 1.04675 |
| RYEC1 | 0-48 | 192 | 0.38331 | 0.37107 | 2.58730 | 2.58628 |
| RYEC1 | 48-120 | 288 | 0.41870 | 0.45280 | 1.44162 | 1.43657 |
| RYEC1 | 120-240 | 480 | 0.63031 | 0.67168 | 1.30073 | 1.29367 |
| RYEC1 | 240-336 | 368 | 0.54489 | 0.59247 | 1.41146 | 1.41037 |
| RYEC1 | 312-336 | 80 | 0.43474 | 0.44565 | 1.62256 | 1.62251 |

The trial is the banks column above. The last row is part of the preceding band.
