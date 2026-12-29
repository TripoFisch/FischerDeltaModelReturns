# Weather uncertainty across seasons and events

We added and subtracted 0.3°C from water temperatures available at issue and from the corresponding baseline forecasts. The comparison readings stayed fixed. Both shifts passed all six temperature comparisons against the similarly shifted seasonal prediction. This is a stress test of a possible offset. We do not know the offset at each thermometer.

The nominal 80% ranges use only previously completed dates with that lead. The reference uses the seasonal forecast and the original interval method. The candidate applies the same rule around the weather prediction. The interval score adds the width to ten times the distance outside the range, averaged over forecasts. Smaller values are better. Probability scores compare the estimated probability of a daily temperature within one of the two indicator ranges against the measured outcome using mean squared probability error.

Group | Period | Station-days | Coverage | Width °C | Score °C | White score | Green score
---|---|---:|---:|---:|---:|---:|---:
2023-rivers | all | 9,096 | 83.38% → 83.88% | 2.4789 → 2.3711 | 3.3768 → 3.1925 | 0.0212 → 0.0200 | 0.0652 → 0.0632
2023-rivers | week2 | 4,385 | 83.58% → 84.26% | 3.0347 → 2.9942 | 3.9350 → 3.8313 | 0.0220 → 0.0218 | 0.0793 → 0.0782
2023-interior | all | 8,794 | 81.62% → 81.90% | 2.1678 → 1.9946 | 2.9324 → 2.7106 | 0.0249 → 0.0222 | 0.0456 → 0.0423
2023-interior | week2 | 4,249 | 79.88% → 80.37% | 2.7344 → 2.6009 | 3.6725 → 3.5007 | 0.0304 → 0.0289 | 0.0577 → 0.0550
2024-rivers | all | 9,069 | 80.05% → 80.66% | 2.4881 → 2.2758 | 3.6228 → 3.3281 | 0.0456 → 0.0415 | 0.0707 → 0.0646
2024-rivers | week2 | 4,393 | 75.39% → 76.17% | 2.9960 → 2.8574 | 4.6660 → 4.4097 | 0.0536 → 0.0511 | 0.0895 → 0.0866
2024-interior | all | 8,825 | 81.02% → 82.15% | 2.4294 → 2.2064 | 3.4711 → 3.1624 | 0.0268 → 0.0251 | 0.1212 → 0.1115
2024-interior | week2 | 4,262 | 77.92% → 79.09% | 3.0922 → 2.9195 | 4.6984 → 4.3708 | 0.0310 → 0.0303 | 0.1605 → 0.1536
2026-rivers | all | 8,169 | 75.88% → 77.77% | 1.9737 → 1.8776 | 3.3128 → 3.0891 | 0.0209 → 0.0197 | 0.0651 → 0.0613
2026-rivers | week2 | 3,867 | 74.01% → 75.56% | 2.4961 → 2.4597 | 4.2773 → 4.1223 | 0.0280 → 0.0274 | 0.0858 → 0.0837
2026-interior | all | 8,622 | 75.55% → 76.83% | 1.8212 → 1.7060 | 2.8792 → 2.7113 | 0.0248 → 0.0249 | 0.0825 → 0.0781
2026-interior | week2 | 4,137 | 73.94% → 74.43% | 2.2728 → 2.2334 | 3.6477 → 3.5728 | 0.0296 → 0.0309 | 0.0992 → 0.0989

## Shared shocks

The four alternatives change how much evidence a day contributes or how two histories are combined. The first two adjust the finite sample correction using the number of distinct dates, with equal weight per day or per reading. The last two use a mixture of two error distributions or the quadratic mean of the two widths. The event columns are blocks of fourteen consecutive start dates. Lower and upper misses refer to the observed temperature. A block needs at least 100 paired station-days.

Method | Aggregate checks | Probability gains | Coverage span | Worst block | Low misses | High misses | Sep 23 – Oct 6, 2024 interior
---|---:|---:|---:|---|---:|---:|---:
Weather | 11/12 | 22/24 | 74.43% – 84.26% | 45.25% | 512 | 59 | 56.16%
Equal dates | 9/12 | 22/24 | 76.43% – 85.27% | 50.24% | 471 | 48 | 58.05%
Date count | 9/12 | 22/24 | 76.21% – 85.22% | 50.14% | 472 | 48 | 57.36%
Mixture | 11/12 | 22/24 | 74.67% – 84.52% | 47.65% | 494 | 52 | 58.48%
Power | 11/12 | 22/24 | 74.86% – 84.65% | 47.84% | 492 | 52 | 58.31%

All five had their weakest eligible block inside the Delta for the July 29 to August 11, 2026 starts. The weather range missed below its lower edge 512 times and above its upper edge 59 times among 1,043 overlapping station-days. This suggests a common cooling miss. It cannot identify the cause.

**Decision** — Retain the new weather point estimate for research. No new interval met all twelve tests. Do not reuse the earlier seasonal widths as if they had been calibrated for the new estimate. Keep the biological indicators unchanged.

[Earlier intervals](ranges.md) · [Stress tests](weather-stress.json) · [Block results](weather-bands.json) · [Weather predictions](weather.md)
