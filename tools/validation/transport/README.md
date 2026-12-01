# Salinity on our own transport block (#124)

`fdmr_plugins.transport` carries EC on a tidefile's flows (HYDRO's or our solver's) with QUAL's own inputs (`fdmr_plugins.dsm2.qual_driver`), beside DWR's QUAL, to be judged on the checks QUAL is judged on. QUAL is retired from the live cycle only if ours is no worse.

- `baseline_124.py`: QUAL's scores before any change.
- `transport_124.py`: QUAL and ours against the measured; experiments (run with `fdmr_runner.experiment --transport`) and live.

Measures from `fdmr_plugins.measures` (#103): bias is model less measured; KGE the Kling-Gupta efficiency (ref:gupta2009). EC in µS/cm.

## The baseline: QUAL as it runs today (29 November 2026)

### The experiments, as built, over the judged days (daily means)

From the experiments' last runs (`/srv/fdmr-data/scratch/experiments`), as published on experiments.html (since 3.0 on the review page, `validation/`, #154).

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

## Our block against QUAL: the four experiments (29 November 2026)

Runner, branch `claude/dsm2-driver-86dba1` (the block at 500 m cells), into scratch folders of their own:
`python -m fdmr_runner.experiment ../regions/sf-bay-delta WORK OUT --rerun --transport prescribed,salt-balance`, then
`transport_124.py --work WORK`. The same HYDRO flows and QUAL inputs; the mass the block cannot account for is under
1e-9 of what passed through in every run. Daily means over the judged days, as built; µS/cm. "Ours" is the
`prescribed` land law (DWR's drain series, as QUAL takes them).

**Verdict (the experiments' 5% rule on the mean absolute difference): worse at 30 of 45, better at 11, the same at 4
(salt balance: 31, 11, 3). QUAL stays live.**

| Experiment | Station | Days | QUAL bias | QUAL MAE | QUAL KGE | Ours bias | Ours MAE | Ours KGE | Ours | Salt balance MAE | Salt balance |
|---|---|---|---|---|---|---|---|---|---|---|---|
| false-river-barrier-2021 | BET | 275 | -111 | 144 | 0.62 | 284 | 335 | 0.18 | worse | 322 | worse |
| false-river-barrier-2021 | BAC | 208 | -17 | 66 | 0.63 | 320 | 321 | -0.30 | worse | 300 | worse |
| false-river-barrier-2021 | FAL | 275 | 94 | 227 | 0.68 | 720 | 739 | -0.19 | worse | 736 | worse |
| false-river-barrier-2021 | FRK | 258 | -85 | 118 | 0.63 | 269 | 305 | 0.22 | worse | 292 | worse |
| false-river-barrier-2021 | HOL | 271 | -82 | 102 | 0.70 | 233 | 249 | 0.07 | worse | 235 | worse |
| false-river-barrier-2021 | OSJ | 230 | -47 | 68 | 0.79 | 265 | 270 | 0.06 | worse | 255 | worse |
| false-river-barrier-2021 | DSJ | 275 | 104 | 283 | 0.84 | 830 | 851 | 0.17 | worse | 873 | worse |
| false-river-barrier-2021 | FCT | 231 | -2 | 157 | 0.67 | 486 | 507 | 0.23 | worse | 494 | worse |
| false-river-barrier-2021 | TWI | 258 | 17 | 186 | 0.86 | 593 | 618 | 0.24 | worse | 613 | worse |
| false-river-barrier-2021 | MDM | 275 | -42 | 56 | 0.66 | 134 | 134 | 0.09 | worse | 83 | worse |
| suisun-gates-2018 | MSL | 181 | -399 | 608 | 0.86 | 49 | 538 | 0.90 | better | 539 | better |
| suisun-gates-2018 | NSL | 183 | -759 | 895 | 0.85 | -314 | 719 | 0.90 | better | 721 | better |
| suisun-gates-2018 | BDL | 150 | -111 | 899 | 0.80 | 449 | 929 | 0.77 | same | 959 | worse |
| suisun-gates-2018 | HUN | 159 | -304 | 571 | 0.92 | 102 | 527 | 0.92 | better | 531 | better |
| suisun-gates-2018 | VOL | 183 | -2630 | 2630 | 0.74 | -254 | 871 | 0.92 | better | 874 | better |
| suisun-gates-2018 | GOD | 181 | -2381 | 2381 | 0.83 | -1307 | 1324 | 0.90 | better | 1306 | better |
| suisun-gates-2018 | GZL | 183 | -525 | 710 | 0.94 | -332 | 604 | 0.94 | better | 603 | better |
| suisun-gates-2018 | HON | 181 | -775 | 914 | 0.90 | -571 | 796 | 0.91 | better | 796 | better |
| suisun-gates-2018 | RYC | 182 | -1395 | 1412 | 0.88 | -1297 | 1325 | 0.88 | better | 1323 | better |
| suisun-gates-2018 | MAL | 183 | 46 | 590 | 0.87 | 271 | 646 | 0.87 | worse | 646 | worse |
| suisun-gates-2018 | CSE | 183 | 348 | 669 | 0.81 | 723 | 886 | 0.79 | worse | 885 | worse |
| suisun-gates-2018 | SSI | 183 | 410 | 616 | 0.68 | 763 | 856 | 0.56 | worse | 854 | worse |
| suisun-gates-2018 | RVB | 183 | 38 | 42 | 0.65 | 109 | 110 | -0.36 | worse | 107 | worse |
| false-river-barrier-2015 | BET | 365 | -180 | 181 | 0.74 | 215 | 231 | 0.46 | worse | 220 | worse |
| false-river-barrier-2015 | BAC | 350 | -97 | 131 | 0.72 | 210 | 226 | -0.02 | worse | 204 | worse |
| false-river-barrier-2015 | FAL | 365 | -130 | 183 | 0.79 | 466 | 473 | 0.45 | worse | 465 | worse |
| false-river-barrier-2015 | FRK | 209 | -185 | 248 | 0.01 | 278 | 304 | -0.70 | worse | 289 | worse |
| false-river-barrier-2015 | HOL | 362 | -152 | 168 | 0.74 | 168 | 190 | 0.20 | worse | 177 | worse |
| false-river-barrier-2015 | OSJ | 355 | -86 | 100 | 0.79 | 187 | 192 | 0.10 | worse | 178 | worse |
| false-river-barrier-2015 | FCT | 365 | -43 | 173 | 0.77 | 412 | 424 | 0.02 | worse | 413 | worse |
| false-river-barrier-2015 | TWI | 209 | -143 | 159 | 0.83 | 562 | 562 | 0.48 | worse | 550 | worse |
| false-river-barrier-2015 | BLP | 353 | -172 | 348 | 0.88 | 835 | 840 | 0.52 | worse | 838 | worse |
| suisun-gates-2023 | MSL | 183 | 234 | 465 | 0.90 | 503 | 638 | 0.78 | worse | 627 | worse |
| suisun-gates-2023 | NSL | 168 | 374 | 593 | 0.77 | 616 | 783 | 0.64 | worse | 774 | worse |
| suisun-gates-2023 | BDL | 173 | 366 | 791 | 0.81 | 665 | 1001 | 0.72 | worse | 988 | worse |
| suisun-gates-2023 | HUN | 94 | -279 | 470 | 0.93 | -80 | 477 | 0.91 | same | 475 | same |
| suisun-gates-2023 | VOL | 164 | -1857 | 1857 | 0.62 | -345 | 769 | 0.85 | better | 794 | better |
| suisun-gates-2023 | GOD | 183 | -2171 | 2196 | 0.72 | -1465 | 1530 | 0.81 | better | 1549 | better |
| suisun-gates-2023 | GZL | 183 | -357 | 617 | 0.95 | -203 | 605 | 0.97 | same | 604 | same |
| suisun-gates-2023 | HON | 183 | -273 | 769 | 0.92 | -110 | 777 | 0.94 | same | 778 | same |
| suisun-gates-2023 | RYC | 183 | -1105 | 1121 | 0.84 | -1019 | 1050 | 0.85 | better | 1054 | better |
| suisun-gates-2023 | MAL | 183 | 397 | 639 | 0.92 | 568 | 745 | 0.88 | worse | 743 | worse |
| suisun-gates-2023 | CSE | 183 | 446 | 536 | 0.82 | 675 | 710 | 0.73 | worse | 707 | worse |
| suisun-gates-2023 | SSI | 183 | 321 | 331 | 0.52 | 489 | 498 | 0.25 | worse | 495 | worse |
| suisun-gates-2023 | RVB | 183 | 6 | 23 | -0.85 | 27 | 41 | -2.44 | worse | 40 | worse |

What the table says:
- **Ours is saltier than QUAL everywhere it is worse**, by 100 to 800 µS/cm: every interior Delta station of both
  False River years, and the Suisun stations that QUAL already reads too salty (Mallard Slough, Chipps Island's CSE,
  Sherman Island's SSI). It is better only where QUAL is far too fresh (the inner Suisun sloughs, Volanti and Goodyear,
  QUAL 1,900 to 2,600 too fresh), and better there only because it carries more salt everywhere.
- **The cause is the block's own dispersion.** Its law is QUAL's (K = λ|u|, DWR's λ per channel, none through a
  junction, no minimum: qual/route.f90), but a finite-volume scheme adds smearing of its own, about u·dx/2 where the
  limiter cuts back. At 500 m and the Delta's 0.5 m/s that is about 125 m²/s, beside DWR's λ|u| of about 55 m²/s (λ
  360 ft in most channels). QUAL moves parcels and adds none. On the first week of live run 20261129T1222Z, from QUAL's
  start, the block's EC after seven days:

  | Cells | Antioch (RSAN007) | Jersey Point (RSAN018) | Emmaton (RSAC092) | Collinsville (RSAC081) | Seconds for the week |
  |---|---|---|---|---|---|
  | 500 m | 1063 | 48 | 191 | 2244 | 0.9 |
  | 300 m | 965 | 24 | 164 | 2160 | 1.6 |
  | 200 m | 942 | 17 | 159 | 2146 | 4.1 |
  | 150 m | 936 | 15 | 158 | 2145 | 9.6 |
  | 50 m | 930 | 13 | 157 | 2146 | 182 |

  So 500 m was not converged; 200 m is within about 1% of 50 m at Antioch. **The block's cells are now 200 m by
  default** (`fdmr_plugins.transport.CELL_LENGTH`); the experiments at 200 m with all three land laws are below.
- **The salt-balance law helps a little in the south and central Delta, not enough**: its mean absolute difference is
  5 to 10% below `prescribed`'s at Bacon Island, Holland Cut, Old River at San Joaquin and Franks Tract, 38% at
  Mildred Island (2021), and within 3% elsewhere; its one changed verdict is for the worse (Beldon Landing, 2018,
  same to worse). It does not reach the Suisun sloughs'
  error.
- Recorded as misfit #156.

## Our block against QUAL: the four experiments at 200 m (29 November 2026)

Runner job runner_jobs_12, branch `claude/land-drains-128` at 8b638da (200 m cells), the same command with
`--transport prescribed,salt-balance,soil-store`. Judged days as built, the 5% rule on the mean absolute difference
against QUAL's:

| Experiment | Prescribed (better / same / worse) | Salt balance | Soil store |
|---|---|---|---|
| false-river-barrier-2015 | 7 / 2 / 0 | 3 / 6 / 0 | 0 / 4 / 5 |
| false-river-barrier-2021 | 4 / 2 / 4 | 4 / 0 / 6 | 0 / 0 / 10 |
| suisun-gates-2018 | 7 / 4 / 2 | 7 / 5 / 1 | 0 / 0 / 13 |
| suisun-gates-2023 | 2 / 6 / 5 | 2 / 8 / 3 | 2 / 7 / 4 |
| **All 45** | **20 / 14 / 11** | **16 / 19 / 10** | **2 / 11 / 32** |

- **At 200 m the `prescribed` block is no worse than QUAL at 34 of 45** (at 500 m, 15 of 45). The 11 it is worse
  at: the interior Delta of 2021 (FAL, DSJ, FCT, TWI: 17 to 27% above QUAL's MAE), and by 5 to 10% Beldon Landing
  and Rio Vista in 2018 and 2023 and Montezuma, Nurse Slough and SSI in 2023. The misfit is #156.
- **The soil store ran away**, to 10^9 to 10^14 uS/cm at some drains, and salt balance to 10^6 at a handful. The
  cause was the block's, not the laws': a node's flows from outside were netted, so at a node with a drain and a
  diversion the diversion's salt stayed in the channel (net inflow) or the drain's was dropped (net outflow), while
  the land counted what it took at the node's concentration. A law that feeds the node's salt back to the node then
  makes salt each cycle. Fixed on `claude/land-drains-128`: the block takes inflows and outflows from outside apart
  (`Water.node_outflow`, `pool_outflow`), as QUAL does
  (`test_a_drain_and_a_diversion_at_one_node_each_carry_their_own_salt`). The fix moves `prescribed` too, at every
  node with island water use, so these counts are before it; the experiments' rerun on it is #173.
- **Verdict for #124: QUAL stays live, and `prescribed` stays the block's default land law** (the soil store is worse
  at 32 of 45 here). The misfit is #156. #128 closed on the `prescribed` drain scores; salt balance and the soil
  store on the fixed block are #173.

## Our block against QUAL: the live EC checks (29 November 2026)

Run 20261129T1825Z, every 15 minutes from 7 days after the run's start (2 August 2026) to the cycle's time, against
the gauges. Our block ran on HYDRO's tidefile and on our own solver's (driver_126.py --keep), at 500 m and 150 m
cells, with each land law. "Ours" is the block on our solver's flows with the `prescribed` law; on HYDRO's flows
its MAE is within 0.5% of these everywhere. µS/cm.

| Station | QUAL bias | QUAL MAE | QUAL KGE | 500 m MAE | 500 m | 150 m bias | 150 m MAE | 150 m KGE | 150 m | 150 m soil store MAE |
|---|---|---|---|---|---|---|---|---|---|---|
| Sacramento R at Port Chicago (RSAC064) | -1804 | 1985 | 0.79 | 1966 | same | -1810 | 1989 | 0.79 | same | 1988 |
| Sacramento R at Collinsville (RSAC081) | 693 | 1142 | 0.82 | 1311 | worse | 732 | 1160 | 0.82 | same | 1160 |
| Sacramento R at Emmaton (RSAC092) | 581 | 694 | 0.28 | 948 | worse | 596 | 772 | 0.20 | worse | 772 |
| San Joaquin R at Antioch (RSAN007) | 1052 | 1143 | 0.58 | 1643 | worse | 1114 | 1187 | 0.56 | same | 1188 |
| San Joaquin R at Jersey Point (RSAN018) | 207 | 306 | 0.56 | 673 | worse | 234 | 327 | 0.51 | worse | 326 |

- **The cell length is most of the difference.** At 500 m ours is worse at four of five stations (Jersey Point's MAE
  twice QUAL's); at 150 m it is the same as QUAL at three and worse at two, Emmaton by 11% and Jersey Point by 7%.
  It is still a little saltier than QUAL everywhere except Port Chicago, and QUAL is itself too salty at the four
  stations upstream of Port Chicago.
- **The land laws do not move the main channels**: salt balance is identical to `prescribed` here (the run is shorter
  than its first six-month window, whose ratio is 1), and the soil store's MAE is within 0.2% of `prescribed`'s.
  Over the run the land units took 1.43e12 µS/cm·m³ of salt and returned 0.57e12: the dry season's salt is held
  in the root zones, as the law means it to be, for the winter's drainage to return.
- **Persistence** (#124's bar) is judged at the Rush Ranch sloughs in Suisun Marsh, which are not among these
  checks. It waits for the block to publish beside QUAL in the ledger.
