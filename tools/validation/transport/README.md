# Salinity on our own transport block (#124)

`fdmr_plugins.transport` carries EC on a tidefile's flows (HYDRO's or our solver's) with QUAL's own inputs (`fdmr_plugins.dsm2.qual_driver`), beside DWR's QUAL, to be judged on the checks QUAL is judged on. QUAL is retired from the live cycle only if ours is no worse.

- `baseline_124.py`: QUAL's scores before any change.
- `transport_124.py`: QUAL and ours against the measured; experiments (run with `fdmr_runner.experiment --transport`) and live.
- `scheme_156.py`: the block's schemes and cell lengths on a week of the Delta's flows, repeated (#156).
- `ours_156.py`: the block on our solver's own water on a live run, against QUAL and the gauges (#156).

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

## Why ours read saltier than QUAL (#156, 30 November 2026)

**What was left after the node-flow fix (#173).** On the experiments rerun on the fixed block (200 m cells,
`prescribed`), ours was worse than QUAL at 7 of 45 judged station-experiments, better at 18 and the same at 20. Its
mean over the judged days was above QUAL's at every station but Ryer Island, by the same share across the interior
Delta and much less in Suisun:

| Where | Stations (as built) | Ours less QUAL, mean over the judged days |
|---|---|---|
| Interior Delta, 2015 and 2021 | BET, BAC, FAL, FRK, HOL, OSJ, DSJ, FCT, TWI, BLP | +5.2 to +7.7% (Mildred Island +3.8%) |
| Rio Vista | RVB, 2018 and 2023 | +2.0 to +3.7% |
| Sherman Island | SSI, 2018 and 2023 | +1.8 to +2.2% |
| Suisun Marsh and Bay | MSL, NSL, BDL, HUN, GZL, HON, RYC, MAL, CSE | -0.2 to +1.2% |
| Inner Suisun sloughs | VOL, GOD | +1.3 to +9.5% (QUAL 1,900 to 2,600 too fresh) |

One share across the interior, growing away from the sea, points at how salt crosses the network more than at a
source.

**Ruled out:**
- **Inflows without a concentration.** Every one of the run's 1,034 external flows that brings water has a
  concentration in QUAL's study (NODE_CONCENTRATION, RESERVOIR_CONCENTRATION), under the same name in HYDRO's
  tidefile. Only DEUEL and the Martinez boundary are not external flows: Deuel brings none, and Martinez is the level
  boundary, which the block reads as one.
- **Junction mixing.** QUAL mixes what flows into a node by flow and sends that mix into every channel, pool and
  withdrawal leaving it (qual.f90, the junction loop). So does the block.
- **The dispersion law.** QUAL's (qual_core/route.f90): between parcels an exchange of |DQQ Q| / ((dx_{k-1} + dx_k) /
  2), DQQ the channel table's DISPERSION (ft), with no minimum (DQV is 0) and none at a channel's ends. The block's is
  the same, but for one thing: QUAL takes Q as the mean of the channel's two end flows all along it (QPARCEL), the
  block the flow at each face. Taking QUAL's moved every station by 0.2% or less (ten weeks below), so the block keeps
  its own.
- **The volume reset.** Each step QUAL sets its channels' water to HYDRO's, keeping its parcels' concentrations, and
  so makes or loses salt wherever HYDRO's water and flows disagree; the block keeps its salt instead. On the live
  run's first week they agree to a median 1e-6 of a step's flow (99th percentile 1e-4), so neither matters.
- **The Martinez boundary.** Port Chicago and the Suisun stations, nearest it, are within 1.2% of QUAL.
- **Pools (Franks Tract).** Both treat a pool as well mixed; Franks Tract's excess (FRK +6.5% and +7.0%) is the
  interior's.
- **The time weighting of external flows (#138).** Ours and QUAL read the same tidefile records, so it cannot make
  them differ. On our solver's own water (below) the flows are weighted once.

**Found: the block smeared salt at every junction.** As #124 built it, its advection was limited within each channel
only and fell back to upwind at a channel's ends: on the face out of the channel into the node, and on the face next to
the end inside it. Upwind adds a dispersion of its own, u dx (1 - C) / 2: about 50 m²/s at 200 m and 0.5 m/s, beside
DWR's λ|u| of about 55 m²/s (λ 360 ft). The Delta's channels are short (median 1.8 km, a quarter under 1.2 km: nine
and six cells at 200 m), so those faces are a large share of all of them. QUAL moves parcels whole through a junction.

**The fix: limited through the junctions** (`tvd-van-leer`, the block's scheme now). Where a channel's end is all the
water a node takes in, what leaves it is limited toward the water the node passes on (the cells of the channels it
flows into, by flow), as an interior face is limited toward its downstream cell. Next to a channel's end, the cell one
further upwind is the water arriving at the node (its feeding cells and inflows, by flow). So a junction that only
passes water on is a point on the channel. Where waters meet at a node, what leaves each channel is still its own
water, and is its end cell's: limited toward the mix downstream, a first try read 1.8 to 2.4% fresher at 200 m in the
interior than the block converges to. No dispersion is added at a junction and none of DWR's is taken away. The old
scheme is kept as `tvd-van-leer-inner`, for comparison.

**A pulse through channels end to end** (`test_a_pulse_crosses_a_junction_as_if_it_were_not_there`; 40 km of channel,
200 m cells, 0.28 m/s with or without a 0.6 m/s tide, no dispersion, so the scheme's own spreading alone):

| Scheme | Ten 4 km channels against one 40 km channel | Forty 1 km channels |
|---|---|---|
| `tvd-van-leer` (limited through the junctions) | identical | identical |
| `tvd-van-leer-inner` (as built for #124) | peak 15% lower, 23% wider (with the tide: 18%, 26%) | peak 40% lower, 84% wider |
| upwind | peak 57% lower, 2.6 times wider | the same |

**On the Delta's own flows** (`scheme_156.py`: the first week of live run 20261129T1222Z's HYDRO tidefile repeated
for ten weeks, the sources held fixed: Martinez 20,000 µS/cm, Sacramento 150, Vernalis 700, every drain 600, the rest
300; not the Delta's real sources, so the block is compared with itself). The last week's mean, µS/cm:

| Station | Old 500 m | Old 200 m | Old 150 m | Old 100 m | Old 50 m | New 500 m | New 200 m | New 150 m | New 100 m |
|---|---|---|---|---|---|---|---|---|---|
| RSAC064 Port Chicago | 15786 | 15795 | 15798 | 15801 | 15803 | 15764 | 15794 | 15798 | 15802 |
| RSAC081 Collinsville | 7348 | 7104 | 7093 | 7086 | 7083 | 7143 | 7077 | 7080 | 7081 |
| RSAC092 Emmaton | 2022 | 1800 | 1788 | 1780 | 1778 | 1850 | 1776 | 1776 | 1776 |
| RSAN007 Antioch | 6751 | 6394 | 6372 | 6355 | 6348 | 6528 | 6358 | 6352 | 6348 |
| RSAN018 Jersey Point | 3237 | 2897 | 2875 | 2859 | 2851 | 3013 | 2862 | 2856 | 2851 |
| RVB Rio Vista | 299 | 259 | 257 | 255 | 254 | 272 | 256 | 255 | 254 |
| SSI Sherman Island | 2797 | 2532 | 2518 | 2508 | 2505 | 2590 | 2504 | 2503 | 2503 |
| BLP Blind Point | 4445 | 4095 | 4074 | 4058 | 4050 | 4236 | 4064 | 4057 | 4051 |
| TWI Twitchell | 1616 | 1333 | 1312 | 1298 | 1291 | 1410 | 1299 | 1293 | 1290 |
| DSJ Dutch Slough | 3230 | 2836 | 2809 | 2790 | 2780 | 2986 | 2797 | 2787 | 2781 |
| FAL False River | 2682 | 2333 | 2310 | 2293 | 2284 | 2440 | 2295 | 2288 | 2284 |
| FCT Fisherman's Cut | 1930 | 1585 | 1560 | 1542 | 1533 | 1678 | 1543 | 1536 | 1532 |
| FRK Franks Tract | 1350 | 1112 | 1095 | 1083 | 1078 | 1174 | 1084 | 1080 | 1077 |
| HOL Holland Cut | 1493 | 1236 | 1218 | 1205 | 1199 | 1303 | 1206 | 1201 | 1198 |
| OSJ Old River at San Joaquin | 972 | 803 | 791 | 783 | 779 | 845 | 783 | 780 | 778 |
| BAC Old River at Bacon Island | 1467 | 1213 | 1195 | 1182 | 1176 | 1280 | 1183 | 1178 | 1175 |
| MDM Middle River at Mildred | 701 | 580 | 571 | 566 | 563 | 608 | 565 | 563 | 562 |
| BET Bethel Island | 1939 | 1618 | 1595 | 1579 | 1571 | 1699 | 1579 | 1573 | 1570 |
| Seconds for ten weeks | 11 | 49 | 90 | 272 | 1864 | 12 | 57 | 121 | 293 |

- **Both schemes converge to the same answer**: the new one at 50 m (its first try) was within 0.4% of the old one at
  50 m at every station.
- **At the default 200 m the old scheme was 2 to 3.6% too salty in the interior** (Fisherman's Cut 3.4%, Twitchell
  3.3%, Holland Cut, Bacon, Franks Tract 3.1 to 3.2%), 2% at Rio Vista, 1% at Sherman Island, nothing at Port Chicago.
  The new scheme at 200 m is within 0.8% of the 50 m answer everywhere, at 1.2 times the old one's cost. 200 m stays
  the default. #124's convergence study, on Antioch over a week from QUAL's start, had put 200 m within 1% of 50 m: at
  Antioch it is (0.7%), but the interior is slower to converge.
- **On these fixed sources the fix takes 2.4 to 2.7% off the interior at 200 m**, 1.4 to 1.6% off Dutch Slough, False
  River and Rio Vista, 1.1% off Sherman Island and nothing off Port Chicago. On the Delta's real sources it takes more:
  4 to 5% off the interior, which is most of the excess (the runner's checks, below). The fixed sources' gradients are
  not the Delta's, so this table shows how the schemes converge, not how much each is off QUAL.

**What was thought left, 3 to 5%, was not there.** From the table above, the fix looked like half of the excess, and
the rest a difference from QUAL. On the real sources the runner's checks (below) put what is left at 200 m at 0.9 to
2.5% in the interior, and at 100 m within 0.5% of QUAL at every station checked. Nothing was fitted to close it.

**Where the scheme mixes: a salinity variance budget.** The block keeps, when asked (`Transport(..., variance=True)`),
an online budget of the substance's variance (conc² m³), split three ways (Burchard and Rennau 2008,
ref:burchard2008; online, as Schlichting et al. 2023 found more reliable than offline residuals, ref:schlichting2023):
- the scheme's own mixing in each cell: what advection takes from the square of the concentration, carried with the
  same face weights, beyond what it takes from the concentration squared;
- dispersion's: what its exchanges take;
- the junctions': what a node's waters bring of the square, less the mix's square.

With what crosses the boundaries, the three close the budget to 1e-9 (`test_the_variance_budget_closes_and_tells_the_schemes_mixing_from_dispersion`,
`test_dispersion_takes_its_share_and_the_rest_is_the_schemes`); through ten channels end to end the new scheme mixes
exactly as through one, and the junctions mix nothing (`test_a_junction_that_only_passes_water_on_mixes_nothing_of_its_own`).

On the ten weeks above, over the last week (`scheme_156.py ... variance`):

| Run | The scheme's share of the cells' mixing | Its share in channels' end cells | End cells' share of all cells |
|---|---|---|---|
| Old scheme, 500 m | 40% | 78% | 45% |
| Old scheme, 200 m | 26% | 63% | 18% |
| New scheme, 200 m | 22% | 58% | 18% |
| New scheme, 100 m | 20% | 54% | 9% |

- **The scheme's mixing is at the channels' ends**, as the cause above says: half of it in a tenth of the cells at
  100 m. What is left there with the new scheme is where waters meet at a node, which mixes them at once anyway, and
  the sea at Martinez. It shrinks little with smaller cells, but the interior's salt has converged (within 0.2%), so it
  is not what sets it.
- **In the interior the scheme does not add mixing.** Its net mixing in a channel can be below 0: van Leer's limiter
  steepens a gradient where its phi is over 1, locally anti-diffusive, as TVD schemes are. At 200 m with the new
  scheme, against dispersion's, it is: Port Chicago's channel +13%, Franks Tract +29%, False River +18%, Old River at
  San Joaquin +10%, Sherman Island +2%, Rio Vista 0; Twitchell -24%, Holland Cut -51%, Blind Point -46%, Antioch and
  Dutch Slough below -100% (more steepening than dispersion's mixing). Bacon Island's, Mildred Island's and Fisherman's
  Cut's channels have too little variance to say.
- **On these fixed sources, with the new scheme, the scheme adds no mixing inside the interior's channels.** On the
  real sources the runner's checks (below) show that what is left above QUAL goes with the cell length: at 100 m it is
  gone. These fixed sources had put 200 m within 0.8% of 50 m, which on the real sources it is not (Jersey Point 1.6%
  above QUAL at 200 m, 0.4% at 100 m). The budget on the real sources (`ours_156.py --variance`) has not been run.

Where QUAL is itself too fresh (Bethel, Franks Tract, Holland Cut and Old River in 2015 and 2021), the old scheme was
better than QUAL only by being saltier. On the rerun those verdicts turned to the same (below): the fix moves ours
toward QUAL, not toward the measured.

## Our block on our solver's own water (#156, 30 November 2026)

The block now runs on our solver's water with no tidefile between them (`fdmr_plugins.transport.state`; contract in
docs/contract.md). Each record's end flows and pools' openings' flows are the step's means as the solver weights them
(theta at the step's end), each channel's and pool's water is the solver's own count, and the flows from outside are
as the solver took them. A gate's own node is one with its junction. `qual_driver.solver_grid` gives the grid from the
solver's network and DWR's inputs (each channel's dispersion, each external flow's name and place), and
`qual_driver.run` takes the water as it takes a tidefile. Kept in 32-bit floats, as a tidefile keeps them, a whole
live run's water (about 134 days) is about 0.4 GB.

- **Checked:** water of one concentration stays so to 1e-6 through channels, a gate, a pool and a pump, on a small
  network and on the DSM2 driver's small study from DWR-format inputs
  (`test_one_concentration_stays_so_on_our_solvers_water`, `test_our_transport_block_runs_on_the_drivers_own_water`).
  The salt is accounted for to 1e-7 of what came in, but for the first step: DWR's starting flows need not balance at
  a node (0.08 m³/s on the small study), and the first step's mean leans on them.
- **For the `ours` version (#172):** `qual_driver.on_shadow` runs the block on HYDRO's water up to the shadow's window
  and on our solver's in it (`qual_driver.Joined`), from QUAL's start with QUAL's own inputs, and writes the EC as
  QUAL writes its output (`write_output`: "output/channel avg concentration", "output/reservoir concentration"). The
  publish reads it as it reads QUAL's (`fields.write_days`, `qual_file`), so the `ours` reach's `ec` and `salinity` can
  be our block's in place of QUAL's on our flows, with no change to the format (docs/format.md) or the viewer
  (`test_the_blocks_output_reads_as_quals`, `test_one_water_then_another_carries_on_as_one`).
- **`ours_156.py`** checks it on a live run: our solver from DWR's inputs over the whole run, the block on its water
  and on HYDRO's, each scheme (with `--more-cell-lengths`, at other cell lengths too), against QUAL's stations, the
  gauges and QUAL's own output channel by channel (with `--variance`, the variance budget channel by channel); with
  `--shadow-days`, the shadow's way through `on_shadow`.
- **The Rhine-Meuse's chloride**, on the same block, is unchanged: its fitted dispersion length is still 3 km, and its
  held-out stations moved by 0.4% or less (tools/validation/rhine_meuse_tidal/README.md).

## The runner's checks of the fix (#156, 1 December 2026)

Branch `claude/transport-156` at 5239356, the two jobs in the #156 report: the four experiments with both schemes on
the same HYDRO flows (`fdmr_runner.experiment --transport prescribed,prescribed:tvd-van-leer-inner`, then
`transport_124.py`), and `ours_156.py` on live run 20261201T0622Z (`--more-cell-lengths 100 --shadow-days 21`).

**The experiments, as built, 200 m.** Ours' mean over the judged days against QUAL's:

| Where | Stations | Old scheme (as #124 built it) | New scheme |
|---|---|---|---|
| Interior Delta, 2015 and 2021 | BET, BAC, FAL, FRK, HOL, OSJ, DSJ, FCT, TWI, BLP | +5.2 to +7.7% | +0.9 to +2.5% |
| Mildred Island, 2021 | MDM | +3.8% | +0.8% |
| Rio Vista | RVB, 2018 and 2023 | +2.0 to +3.7% | +0.4 to +0.8% |
| Sherman Island | SSI, 2018 and 2023 | +1.8 to +2.2% | +0.4 to +0.5% |
| Suisun Marsh and Bay | MSL, NSL, BDL, HUN, GZL, HON, RYC, MAL, CSE | -0.2 to +1.2% | -0.3 to +0.4% |
| Inner Suisun sloughs | VOL, GOD | +1.3 to +9.5% | +0.7 to +5.0% |

Judged days as built, the 5% rule on the mean absolute difference against QUAL's (better / same / worse):

| Experiment | Old scheme | New scheme |
|---|---|---|
| false-river-barrier-2015 | 8 / 1 / 0 | 0 / 9 / 0 |
| false-river-barrier-2021 | 5 / 1 / 4 | 0 / 9 / 1 |
| suisun-gates-2018 | 3 / 9 / 1 | 2 / 11 / 0 |
| suisun-gates-2023 | 2 / 9 / 2 | 1 / 12 / 0 |
| **All 45** | **18 / 20 / 7** | **3 / 41 / 1** |

- **The new scheme is the same as QUAL at 41 of 45.** It is better at three, Hunter Cut (2018) and Volanti Slough (2018
  and 2023), where QUAL is 300 to 2,600 µS/cm too fresh; and worse at one, False River in 2021 (MAE 244 against QUAL's
  227), where QUAL is itself too salty and ours is 1.5% saltier still. With the no-action and no-barrier scenarios
  too, 84 of 90 are the same.
- **The old scheme's 18 "better" were saltiness**, at stations where QUAL is too fresh: the 2015 interior but False
  River; Bethel, Franks Tract, Holland Cut, Old River and Mildred Island in 2021; and Hunter Cut, Volanti and Goodyear
  Sloughs in Suisun. It was worse wherever QUAL is too salty
  or about right (False River, Dutch Slough, Fisherman's Cut and Twitchell in 2021; Rio Vista; Sherman Island 2023).
- **Mass:** each run's unaccounted salt is under 5e-10 of what came in, with either scheme.
- **Cost:** the block at 200 m took 790 to 800 s on a False River run (275 days) with the new scheme, 634 to 648 s with
  the old; 551 s and 440 s on a Suisun run. The eight runs took 3 h 49 min, HYDRO and QUAL included.

**The live run, 200 m.** Ours' mean over the run against QUAL's at QUAL's stations:

| Station | Old scheme, our solver's water | New scheme, our solver's water | New scheme, HYDRO's | New scheme, HYDRO's, 100 m |
|---|---|---|---|---|
| Sacramento R at Port Chicago (RSAC064) | -0.2% | -0.2% | 0.0% | +0.1% |
| Sacramento R at Collinsville (RSAC081) | +0.6% | +0.1% | +0.2% | +0.4% |
| Sacramento R at Emmaton (RSAC092) | +1.8% | +0.2% | +0.5% | +0.5% |
| San Joaquin R at Antioch (RSAN007) | +2.3% | +0.8% | +0.9% | +0.4% |
| San Joaquin R at Jersey Point (RSAN018) | +5.5% | +1.5% | +1.6% | +0.4% |

Against QUAL's own output, channel by channel, the mean over the run, at the 425 channels where QUAL's mean is over
200 µS/cm:

| Run | Median | 90th percentile | Channels 5% saltier | 5% fresher |
|---|---|---|---|---|
| Old scheme, our solver's water | +2.5% | +5.7% | 84 | 0 |
| New scheme, our solver's water | +0.3% | +1.7% | 13 | 1 |
| Old scheme, HYDRO's | +2.6% | +5.5% | 80 | 0 |
| New scheme, HYDRO's | +0.6% | +1.6% | 14 | 1 |
| Old scheme, HYDRO's, 100 m | +0.5% | +1.2% | 4 | 0 |
| New scheme, HYDRO's, 100 m | +0.1% | +0.4% | 1 | 1 |

- **What is left at 200 m goes with the cell length.** At 100 m the new scheme is within 0.5% of QUAL at every
  station and at 423 of 425 channels within 5%. The old scheme at 100 m is about where the new one is at 200 m.
- **200 m stays the default.** The block on the whole live run (about 134 days) took 182 s at 200 m and 1,052 s at
  100 m (61 substeps at most against 17), so in the experiments 100 m would take five to six times as long. What 200 m
  leaves, 1 to 2.5% in the interior, turns one verdict of 45 (False River, 2021).
- **Our solver's water and HYDRO's give the same salt**, within 0.4% at every station, with either scheme. The
  solver from DWR's inputs over the run took 229 s. Unaccounted salt is under 8e-10 of what came in on either water.
- **Emmaton is worse than QUAL with every run** (MAE 744 against 678 with the new scheme, 751 at 100 m), with the new
  scheme's mean within 0.5% of QUAL's: a difference in timing at the salt front (correlation with QUAL 0.987), not in the mean. It
  was so on 29 November too, and it is not this misfit.
- **The shadow's way** (`qual_driver.on_shadow`, HYDRO's water up to the last 21 days, our solver's in them), against
  QUAL's output over the window at the 505 channels where QUAL's mean is over 200 µS/cm: the new scheme median +0.3%,
  90th percentile +1.4%, 10 channels 5% saltier and 2 fresher; the old scheme +1.4%, +6.0%, 97 and 1. Unaccounted salt 2.6e5 of 1.1e15 in. The window's
  solver took 44 s and the block 184 s.
- **Memory:** the job's own count of its peak was 2.7 GB (2.4 GB for the solver's run with every step kept); the
  runner's count for the unit was 4.3 GB, under the 4.5 GB cap.
