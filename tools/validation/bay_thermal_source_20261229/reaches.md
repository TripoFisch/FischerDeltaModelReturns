# Where did the forecast improve?

The units are °C and m³/s, respectively. RMSE is the square root of mean squared error. The bias is the average prediction minus the measurement. The point checks include mean absolute error, the second week, day fourteen, the 90th percentile absolute error and individual gauges. Dates overlap. The sensitivity checks repeat the point tests after withholding the final launch hour, interpreting daylight time differently, and perturbing the starting observations.

Year | Calendar and reach | Days | Held RMSE | Daily mean RMSE | Seasonal RMSE | Trial RMSE | Trial bias | Point checks | Stress checks | Offsets better than hold
---|---|---:|---:|---:|---:|---:|---:|---|---:|---:
2024 | spring-sac-temp | 1540 | 0.830 | 0.715 | 1.297 | 0.684 | +0.275 | miss | 1/4 | 14/14
2024 | spring-feather-temp | 924 | 1.351 | 1.328 | 1.030 | 1.186 | -0.417 | miss | 0/4 | 12/14
2024 | spring-sac-flow | 616 | 23.085 | 25.858 | 43.444 | 26.218 | -10.970 | miss | 0/4 | 1/14
2024 | spring-feather-flow | 616 | 20.865 | 21.531 | 15.189 | 14.920 | -9.740 | miss | 1/4 | 13/14
2024 | summer-sac-temp | 9564 | 0.531 | 0.380 | 1.255 | 0.363 | +0.092 | miss | 1/4 | 14/14
2024 | summer-feather-temp | 5767 | 0.944 | 0.962 | 0.777 | 0.752 | +0.135 | pass | 3/4 | 14/14
2024 | summer-sac-flow | 3870 | 85.505 | 85.438 | 94.117 | 85.526 | -6.984 | miss | 1/4 | 6/14
2024 | summer-feather-flow | 3858 | 34.603 | 35.823 | 35.459 | 34.764 | -3.853 | miss | 0/4 | 8/14
2026 | spring-sac-temp | 1505 | 0.765 | 0.621 | 1.229 | 0.545 | -0.139 | miss | 0/4 | 14/14
2026 | spring-feather-temp | 710 | 1.248 | 1.144 | 0.886 | 0.917 | -0.166 | miss | 0/4 | 12/14
2026 | spring-sac-flow | 586 | 10.379 | 10.020 | 51.986 | 14.254 | -10.201 | miss | 0/4 | 2/14
2026 | spring-feather-flow | 409 | 28.542 | 29.280 | 24.267 | 24.951 | -17.482 | miss | 0/4 | 13/14
2026 | summer-sac-temp | 9133 | 0.622 | 0.514 | 0.830 | 0.440 | +0.046 | pass | 2/4 | 14/14
2026 | summer-feather-temp | 5834 | 1.089 | 1.113 | 0.945 | 0.911 | +0.126 | pass | 4/4 | 14/14
2026 | summer-sac-flow | 3948 | 25.619 | 25.373 | 36.727 | 20.617 | +2.997 | pass | 3/4 | 14/14
2026 | summer-feather-flow | 3976 | 30.057 | 31.326 | 30.815 | 30.226 | -2.477 | miss | 0/4 | 7/14

Each offset uses every fourteenth start beginning on a different day. It avoids repeated target days within that sequence. The offset tests share many targets with one another. The spring sequence is very short.

## How close were we on day 14?

Year | Calendar and reach | Gauge | Pairs | Hold | Last day | Seasonal | Locked method
---|---|---|---:|---:|---:|---:|---:
2024 | spring-sac-temp | KWK25 | 22 | 0.343 | 0.290 | 0.540 | 0.378
2024 | spring-sac-temp | CCR25 | 22 | 0.444 | 0.358 | 1.258 | 0.395
2024 | spring-sac-temp | BSF25 | 22 | 0.692 | 0.694 | 2.090 | 0.683
2024 | spring-sac-temp | BND25 | 22 | 1.548 | 1.046 | 2.303 | 0.987
2024 | spring-sac-temp | RDB25 | 22 | 1.074 | 1.290 | 2.115 | 1.231
2024 | spring-feather-temp | FTA25 | 22 | 1.404 | 1.456 | 1.005 | 1.200
2024 | spring-feather-temp | FOW25 | 22 | 1.509 | 1.447 | 0.933 | 1.172
2024 | spring-feather-temp | GRL25 | 22 | 1.428 | 1.501 | 0.887 | 1.207
2024 | spring-sac-flow | KWK20 | 22 | 49.282 | 48.075 | 50.202 | 50.202
2024 | spring-sac-flow | BND20 | 22 | 38.293 | 43.202 | 93.349 | 47.515
2024 | spring-feather-flow | THA85 | 22 | 30.891 | 31.762 | 23.988 | 23.988
2024 | spring-feather-flow | GRL20 | 22 | 29.297 | 30.721 | 19.761 | 18.565
2024 | summer-sac-temp | KWK25 | 142 | 0.220 | 0.239 | 1.007 | 0.268
2024 | summer-sac-temp | CCR25 | 142 | 0.582 | 0.294 | 1.527 | 0.299
2024 | summer-sac-temp | BSF25 | 137 | 0.700 | 0.511 | 1.998 | 0.468
2024 | summer-sac-temp | BND25 | 115 | 0.821 | 0.525 | 2.076 | 0.512
2024 | summer-sac-temp | RDB25 | 142 | 0.638 | 0.779 | 1.762 | 0.737
2024 | summer-feather-temp | FTA25 | 142 | 1.192 | 1.220 | 0.791 | 0.810
2024 | summer-feather-temp | FOW25 | 142 | 1.185 | 1.225 | 0.848 | 0.798
2024 | summer-feather-temp | GRL25 | 121 | 1.233 | 1.233 | 1.009 | 0.862
2024 | summer-sac-flow | KWK20 | 134 | 32.216 | 33.086 | 20.144 | 20.144
2024 | summer-sac-flow | BND20 | 142 | 132.298 | 131.963 | 155.166 | 133.639
2024 | summer-feather-flow | THA85 | 142 | 50.498 | 50.739 | 48.833 | 48.833
2024 | summer-feather-flow | GRL20 | 133 | 50.370 | 52.052 | 51.368 | 49.154
2026 | spring-sac-temp | KWK25 | 21 | 0.311 | 0.275 | 0.178 | 0.227
2026 | spring-sac-temp | CCR25 | 21 | 0.804 | 0.467 | 0.892 | 0.387
2026 | spring-sac-temp | BSF25 | 21 | 0.712 | 0.662 | 1.934 | 0.602
2026 | spring-sac-temp | BND25 | 21 | 1.069 | 0.878 | 2.265 | 0.806
2026 | spring-sac-temp | RDB25 | 21 | 1.139 | 1.089 | 2.011 | 1.022
2026 | spring-feather-temp | FTA25 | 21 | 1.611 | 1.595 | 1.168 | 1.198
2026 | spring-feather-temp | FOW25 | 21 | 1.741 | 1.564 | 1.140 | 1.168
2026 | spring-feather-temp | GRL25 | 10 | 2.047 | 1.991 | 1.429 | 1.534
2026 | spring-sac-flow | KWK20 | 20 | 17.371 | 16.945 | 24.399 | 24.399
2026 | spring-sac-flow | BND20 | 20 | 15.220 | 14.411 | 108.398 | 23.294
2026 | spring-feather-flow | THA85 | 21 | 39.712 | 40.668 | 31.516 | 31.516
2026 | spring-feather-flow | GRL20 | 10 | 58.776 | 58.743 | 46.689 | 46.113
2026 | summer-sac-temp | KWK25 | 142 | 0.434 | 0.455 | 0.404 | 0.367
2026 | summer-sac-temp | CCR25 | 142 | 0.800 | 0.482 | 0.697 | 0.376
2026 | summer-sac-temp | BSF25 | 142 | 0.662 | 0.572 | 1.155 | 0.451
2026 | summer-sac-temp | BND25 | 82 | 0.821 | 0.658 | 1.683 | 0.503
2026 | summer-sac-temp | RDB25 | 140 | 0.806 | 0.828 | 1.349 | 0.730
2026 | summer-feather-temp | FTA25 | 142 | 1.296 | 1.318 | 0.980 | 0.969
2026 | summer-feather-temp | FOW25 | 142 | 1.262 | 1.296 | 1.028 | 0.941
2026 | summer-feather-temp | GRL25 | 132 | 1.356 | 1.353 | 1.190 | 0.974
2026 | summer-sac-flow | KWK20 | 140 | 39.135 | 39.182 | 29.418 | 29.418
2026 | summer-sac-flow | BND20 | 142 | 39.106 | 39.160 | 66.320 | 31.421
2026 | summer-feather-flow | THA85 | 142 | 45.665 | 46.674 | 44.349 | 44.349
2026 | summer-feather-flow | GRL20 | 142 | 46.099 | 47.235 | 46.200 | 44.464

[2024 paired errors](scores-2024.json) · [2026 paired errors](scores-2026.json) · [2024 offsets and complete observations](stability-2024.json) · [2026 offsets and complete observations](stability-2026.json)
