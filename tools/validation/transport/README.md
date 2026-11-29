# Salinity on our own transport block (#124)

`fdmr_plugins.transport` carries EC on a tidefile's flows (HYDRO's or our solver's) with QUAL's own inputs (`fdmr_plugins.dsm2.qual_driver`), beside DWR's QUAL, to be judged on the checks QUAL is judged on. QUAL is retired from the live cycle only if ours is no worse.

- `baseline_124.py`: QUAL's scores before any change.
- `transport_124.py`: QUAL and ours against the measured; experiments (run with `fdmr_runner.experiment --transport`) and live.

Measures from `fdmr_plugins.measures` (#103): bias is model less measured; KGE the Kling-Gupta efficiency (ref:gupta2009). EC in µS/cm.

## The baseline: QUAL as it runs today (29 November 2026)

### The experiments, as built, over the judged days (daily means)

From the experiments' last runs (`/srv/fdmr-data/scratch/experiments`), as published on experiments.html.

| Experiment | Station | Days | Measured | QUAL | Bias | RMSE | MAE | r | KGE |
|---|---|---|---|---|---|---|---|---|---|
| false-river-barrier-2021 | BET | 275 | 776 | 665 | -111 | 192 | 144 | 0.65 | 0.62 |
| false-river-barrier-2021 | BAC | 208 | 592 | 576 | -17 | 80 | 66 | 0.73 | 0.63 |
| false-river-barrier-2021 | FAL | 275 | 1029 | 1123 | 94 | 275 | 227 | 0.81 | 0.68 |
| false-river-barrier-2021 | FRK | 258 | 672 | 587 | -85 | 157 | 118 | 0.67 | 0.63 |
| false-river-barrier-2021 | HOL | 271 | 628 | 546 | -82 | 125 | 102 | 0.73 | 0.70 |
| false-river-barrier-2021 | OSJ | 230 | 552 | 505 | -47 | 94 | 68 | 0.83 | 0.79 |
| false-river-barrier-2021 | DSJ | 275 | 1381 | 1485 | 104 | 331 | 283 | 0.87 | 0.84 |
| false-river-barrier-2021 | FCT | 231 | 786 | 785 | -2 | 223 | 157 | 0.72 | 0.67 |
| false-river-barrier-2021 | TWI | 258 | 1097 | 1114 | 17 | 257 | 186 | 0.86 | 0.86 |
| false-river-barrier-2021 | MDM | 275 | 515 | 473 | -42 | 65 | 56 | 0.67 | 0.66 |
| suisun-gates-2018 | MSL | 181 | 6444 | 6045 | -399 | 775 | 608 | 0.95 | 0.86 |
| suisun-gates-2018 | NSL | 183 | 7606 | 6847 | -759 | 1080 | 895 | 0.94 | 0.85 |
| suisun-gates-2018 | BDL | 150 | 8687 | 8576 | -111 | 1086 | 899 | 0.91 | 0.80 |
| suisun-gates-2018 | HUN | 159 | 13183 | 12879 | -304 | 712 | 571 | 0.97 | 0.92 |
| suisun-gates-2018 | VOL | 183 | 11032 | 8402 | -2630 | 2761 | 2630 | 0.95 | 0.74 |
| suisun-gates-2018 | GOD | 181 | 15233 | 12852 | -2381 | 2580 | 2381 | 0.93 | 0.83 |
| suisun-gates-2018 | GZL | 183 | 16235 | 15710 | -525 | 891 | 710 | 0.98 | 0.94 |
| suisun-gates-2018 | HON | 181 | 12260 | 11485 | -775 | 1104 | 914 | 0.97 | 0.90 |
| suisun-gates-2018 | RYC | 182 | 15033 | 13638 | -1395 | 1602 | 1412 | 0.97 | 0.88 |
| suisun-gates-2018 | MAL | 183 | 9722 | 9768 | 46 | 747 | 590 | 0.98 | 0.87 |
| suisun-gates-2018 | CSE | 183 | 5648 | 5996 | 348 | 781 | 669 | 0.98 | 0.81 |
| suisun-gates-2018 | SSI | 183 | 1882 | 2292 | 410 | 681 | 616 | 0.96 | 0.68 |
| suisun-gates-2018 | RVB | 183 | 181 | 220 | 38 | 56 | 42 | 0.87 | 0.65 |
| false-river-barrier-2015 | BET | 365 | 865 | 685 | -180 | 221 | 181 | 0.91 | 0.74 |
| false-river-barrier-2015 | BAC | 350 | 668 | 571 | -97 | 154 | 131 | 0.85 | 0.72 |
| false-river-barrier-2015 | FAL | 365 | 1176 | 1046 | -130 | 258 | 183 | 0.91 | 0.79 |
| false-river-barrier-2015 | FRK | 209 | 896 | 711 | -185 | 276 | 248 | 0.64 | 0.01 |
| false-river-barrier-2015 | HOL | 362 | 727 | 575 | -152 | 192 | 168 | 0.86 | 0.74 |
| false-river-barrier-2015 | OSJ | 355 | 564 | 478 | -86 | 118 | 100 | 0.87 | 0.79 |
| false-river-barrier-2015 | FCT | 365 | 801 | 758 | -43 | 206 | 173 | 0.79 | 0.77 |
| false-river-barrier-2015 | TWI | 209 | 1351 | 1208 | -143 | 196 | 159 | 0.90 | 0.83 |
| false-river-barrier-2015 | BLP | 353 | 2346 | 2174 | -172 | 462 | 348 | 0.93 | 0.88 |
| suisun-gates-2023 | MSL | 183 | 2448 | 2682 | 234 | 559 | 465 | 0.96 | 0.90 |
| suisun-gates-2023 | NSL | 168 | 2290 | 2663 | 374 | 712 | 593 | 0.93 | 0.77 |
| suisun-gates-2023 | BDL | 173 | 3651 | 4016 | 366 | 925 | 791 | 0.96 | 0.81 |
| suisun-gates-2023 | HUN | 94 | 5412 | 5133 | -279 | 620 | 470 | 0.99 | 0.93 |
| suisun-gates-2023 | VOL | 164 | 5541 | 3683 | -1857 | 2066 | 1857 | 0.96 | 0.62 |
| suisun-gates-2023 | GOD | 183 | 9411 | 7240 | -2171 | 2565 | 2196 | 0.97 | 0.72 |
| suisun-gates-2023 | GZL | 183 | 9853 | 9496 | -357 | 886 | 617 | 0.99 | 0.95 |
| suisun-gates-2023 | HON | 183 | 6683 | 6410 | -273 | 1011 | 769 | 0.97 | 0.92 |
| suisun-gates-2023 | RYC | 183 | 9119 | 8013 | -1105 | 1478 | 1121 | 0.98 | 0.84 |
| suisun-gates-2023 | MAL | 183 | 4955 | 5352 | 397 | 784 | 639 | 0.98 | 0.92 |
| suisun-gates-2023 | CSE | 183 | 2498 | 2944 | 446 | 690 | 536 | 0.97 | 0.82 |
| suisun-gates-2023 | SSI | 183 | 675 | 996 | 321 | 386 | 331 | 0.97 | 0.52 |
| suisun-gates-2023 | RVB | 183 | 136 | 142 | 6 | 45 | 23 | 0.89 | -0.85 |

### The live EC checks

Run 20261129T1825Z: QUAL every 15 minutes against the gauges, from 7 days after the run's start to the cycle's time.

| Station | Values | Measured | QUAL | Bias | RMSE | MAE | r | KGE |
|---|---|---|---|---|---|---|---|---|
| Sacramento R at Port Chicago (RSAC064) | 10888 | 16280 | 14476 | -1804 | 2388 | 1985 | 0.96 | 0.79 |
| Sacramento R at Collinsville (RSAC081) | 10884 | 4793 | 5485 | 692 | 1383 | 1142 | 0.91 | 0.82 |
| Sacramento R at Emmaton (RSAC092) | 10885 | 973 | 1553 | 580 | 955 | 693 | 0.78 | 0.28 |
| San Joaquin R at Antioch (RSAN007) | 10884 | 2707 | 3759 | 1052 | 1380 | 1143 | 0.90 | 0.58 |
| San Joaquin R at Jersey Point (RSAN018) | 10885 | 843 | 1050 | 206 | 420 | 306 | 0.85 | 0.56 |

### What the ledger says (#103)

The Delta's salinity forecast loses to persistence (skill −1.6 to −1.8 at days 1 to 3, live). Its only salinity points are the two Rush Ranch sloughs in Suisun Marsh (NDBC FFFC1, RYEC1), where the model is a steady 2.3 to 2.5 psu too fresh; USGS's First Mallard Branch conductance agrees (+2,138 µS/cm). It is #43's known misfit: DWR's marsh drains return water at a fixed 0.9 to 1.6 mS/cm. Beating persistence there is part of #124's bar.
