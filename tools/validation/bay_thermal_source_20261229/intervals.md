# How dependable were the uncertainty estimates?

A nominal 80% band uses comparable errors whose target dates ended strictly before issue. Live delivery of the water readings is unknown. Wider bands can cover more temperatures by construction. The interval score therefore adds ten times the distance outside the limits to the full width. Lower scores are better. Observations below or above a band are counted separately in the detailed files.

Year | Reach | Horizon | Eligible pairs | Point pairs | Coverage holding | Coverage using trial | Trial width | Trial score | Passed
---|---|---|---:|---:|---:|---:|---:|---:|---
2024 | summer-sac-temp | all | 7642 | 9564 | 81.58% | 76.09% | 0.757 | 1.379 | miss
2024 | summer-sac-temp | week2 | 3674 | 4756 | 80.59% | 75.78% | 0.894 | 1.669 | miss
2024 | summer-sac-temp | day14 | 510 | 678 | 78.63% | 73.53% | 1.028 | 1.977 | miss
2024 | summer-feather-temp | all | 4612 | 5767 | 78.34% | 76.86% | 1.968 | 3.072 | pass
2024 | summer-feather-temp | week2 | 2205 | 2856 | 77.32% | 76.73% | 2.308 | 3.522 | pass
2024 | summer-feather-temp | day14 | 303 | 405 | 76.24% | 76.57% | 2.398 | 3.611 | pass
2024 | summer-sac-flow | all | 2820 | 3870 | 67.80% | 74.36% | 32.040 | 173.300 | miss
2024 | summer-sac-flow | week2 | 1358 | 1932 | 63.62% | 72.46% | 43.110 | 242.631 | miss
2024 | summer-sac-flow | day14 | 188 | 276 | 62.23% | 66.49% | 53.318 | 266.679 | miss
2024 | summer-feather-flow | all | 2808 | 3858 | 67.06% | 69.73% | 69.329 | 149.899 | miss
2024 | summer-feather-flow | week2 | 1351 | 1925 | 57.29% | 65.73% | 102.719 | 205.580 | miss
2024 | summer-feather-flow | day14 | 187 | 275 | 54.55% | 64.17% | 122.938 | 235.429 | miss
2026 | summer-sac-temp | all | 6823 | 9133 | 73.90% | 75.35% | 0.855 | 1.720 | pass
2026 | summer-sac-temp | week2 | 3249 | 4551 | 72.33% | 73.22% | 1.005 | 1.971 | miss
2026 | summer-sac-temp | day14 | 444 | 648 | 70.72% | 72.75% | 1.112 | 2.081 | miss
2026 | summer-feather-temp | all | 4679 | 5834 | 79.27% | 81.32% | 2.151 | 3.704 | pass
2026 | summer-feather-temp | week2 | 2261 | 2912 | 74.70% | 78.99% | 2.463 | 4.469 | pass
2026 | summer-feather-temp | day14 | 314 | 416 | 69.11% | 75.48% | 2.310 | 4.290 | pass
2026 | summer-sac-flow | all | 2898 | 3948 | 75.22% | 75.50% | 50.826 | 87.038 | pass
2026 | summer-sac-flow | week2 | 1400 | 1974 | 74.21% | 73.71% | 71.875 | 118.467 | miss
2026 | summer-sac-flow | day14 | 194 | 282 | 75.26% | 79.38% | 93.192 | 137.293 | pass
2026 | summer-feather-flow | all | 2926 | 3976 | 66.44% | 77.51% | 65.625 | 131.306 | miss
2026 | summer-feather-flow | week2 | 1414 | 1988 | 62.66% | 74.89% | 92.434 | 183.016 | miss
2026 | summer-feather-flow | day14 | 196 | 284 | 58.67% | 69.90% | 112.004 | 212.990 | miss

Spring did not provide the prior errors needed for a day-14 band. Unsupported cases are absent from the coverage numerator and denominator. [2024 details](range-2024.json) · [2026 details](range-2026.json)

## Days outside a project temperature range

Each cell after the observed days shows the hold and then the locked thermal prediction. The final column shows the mean absolute error in the number of days outside the window per complete week. The white window is 9 to 24°C and the green window 11.9 to 21.9°C. Both include their endpoints. The suffix 1 or 2 identifies the forecast week. Neither range identifies where fish were present.

Year | Reach | Window and week | Observed outside / days | Missed days | False alarms | Weekly count error
---|---|---|---:|---:|---:|---:
2024 | spring-sac-temp | white-1 | 0 / 770 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2024 | spring-sac-temp | white-2 | 0 / 770 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2024 | spring-sac-temp | green-1 | 291 / 770 | 0 / 27 | 17 / 15 | 0.155 / 0.364
2024 | spring-sac-temp | green-2 | 299 / 770 | 0 / 25 | 9 / 2 | 0.082 / 0.245
2024 | spring-feather-temp | white-1 | 0 / 462 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2024 | spring-feather-temp | white-2 | 0 / 462 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2024 | spring-feather-temp | green-1 | 0 / 462 | 0 / 0 | 7 / 0 | 0.106 / 0.000
2024 | spring-feather-temp | green-2 | 0 / 462 | 0 / 0 | 7 / 0 | 0.106 / 0.000
2024 | summer-sac-temp | white-1 | 0 / 4808 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2024 | summer-sac-temp | white-2 | 0 / 4756 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2024 | summer-sac-temp | green-1 | 2306 / 4808 | 95 / 186 | 334 / 96 | 0.606 / 0.375
2024 | summer-sac-temp | green-2 | 2404 / 4756 | 208 / 322 | 306 / 80 | 0.719 / 0.523
2024 | summer-feather-temp | white-1 | 0 / 2911 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2024 | summer-feather-temp | white-2 | 0 / 2856 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2024 | summer-feather-temp | green-1 | 203 / 2911 | 52 / 14 | 19 / 35 | 0.159 / 0.078
2024 | summer-feather-temp | green-2 | 301 / 2856 | 160 / 38 | 0 / 26 | 0.358 / 0.088
2026 | spring-sac-temp | white-1 | 0 / 770 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | spring-sac-temp | white-2 | 0 / 735 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | spring-sac-temp | green-1 | 287 / 770 | 11 / 29 | 67 / 42 | 0.709 / 0.627
2026 | spring-sac-temp | green-2 | 259 / 735 | 3 / 28 | 73 / 53 | 0.933 / 0.693
2026 | spring-feather-temp | white-1 | 0 / 371 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | spring-feather-temp | white-2 | 0 / 339 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | spring-feather-temp | green-1 | 0 / 371 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | spring-feather-temp | green-2 | 0 / 339 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | summer-sac-temp | white-1 | 0 / 4582 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | summer-sac-temp | white-2 | 0 / 4551 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | summer-sac-temp | green-1 | 655 / 4582 | 24 / 109 | 328 / 75 | 0.547 / 0.274
2026 | summer-sac-temp | green-2 | 589 / 4551 | 35 / 172 | 405 / 130 | 0.689 / 0.438
2026 | summer-feather-temp | white-1 | 0 / 2922 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | summer-feather-temp | white-2 | 0 / 2912 | 0 / 0 | 0 / 0 | 0.000 / 0.000
2026 | summer-feather-temp | green-1 | 105 / 2922 | 77 / 65 | 0 / 1 | 0.186 / 0.159
2026 | summer-feather-temp | green-2 | 250 / 2912 | 223 / 43 | 1 / 58 | 0.546 / 0.246

The full files separate directions of error, all three controls and sensitivity beyond 0.5°C from either threshold. [2024 temperatures](exposure-2024.json) · [2026 temperatures](exposure-2026.json)
