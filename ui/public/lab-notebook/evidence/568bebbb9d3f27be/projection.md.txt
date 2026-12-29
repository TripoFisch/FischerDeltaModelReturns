# Can the same current method work at another pier?

It worked at **Martinez**. The gain remained when we expanded the [along-channel check](pier.md) to east and north together. It failed at both tested depths at **Southampton Shoal**. The best earlier predictor there used about a month of recent local current measurements. Three days of recent current combined with the new solver trace could not match it.

## What was compared?

The [Martinez plan](strait-vector-plan.md) uses the velocity at the east end of the strait and the [shoal plan](strait-shoal-plan.md) uses velocity at the northern end of Central Bay. Both are from the same 15-minute simulation on the earlier parallel-bank geometry without pressure forcing. We verified agreement with the earlier calculation at every shared time, including the 80 hours before launch retained for analysis. The [UTM distance checks](shoal-audit.json) found no dry land on either straight segment from gauge to section. The distances are 1,146 m at Martinez and 433 m at the shoal. Both meters have different spatial support from the modeled channel average. See [the survey](survey.md) and [meter locations](shore.md).

Each version predicts both components at the instrument’s actual time. The hydrograph and its time derivative are interpolated to the meter minute. Each local fit sees the preceding 72 hours, with at least 58 valid measurements ending one hour before launch. The delayed test ends five hours before launch. Require 70% of each scored period for every model and the instrument. The scalar component recovered by projecting the predicted vector on the 60° Martinez axis matched the [earlier scalar forecasts](pier.md) within 10⁻¹¹ m/s.

The unit is **cm/s of vector RMSE**. Square both component errors, add them, average over paired readings and take the square root. Wrong direction percentages use the station’s designated flood axis and an observed component exceeding 10 cm/s in magnitude. Cases with no common records remain missing. December covers 48 hours and all other rows cover 14 days.

* **NOAA** is the published harmonic current. The [vertical comparison](currents.md) is supported at both shoal bins in 2024. The Martinez side-looking beam gives no depth match, so its NOAA number is only context.
* **Mixed** is the existing 35-day meter method. **Gain** fits an intercept and gain to the section velocity. **Rate** adds its time derivative. **Sides** lets ebb and flood gains differ. **Area** adds velocity times modeled level to the rate fit. **Lag 5** uses the rate fit with the earlier cutoff.
* The last two columns show how often the mixed and rate methods got the direction wrong, as percentages.

| Season and bin | Starts | Pairs | NOAA | Mixed | Gain | Rate | Sides | Area | Lag 5 | Mixed % | Rate % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023 Martinez 16 | 4 | 1343 | 20.21 | 13.77 | 22.46 | 12.05 | 12.09 | 12.04 | 12.10 | 0.89 | 0.65 |
| 2023 Shoal 4 | 0 | 0 | — | — | — | — | — | — | — | — | — |
| 2023 Shoal 2 | 0 | 0 | — | — | — | — | — | — | — | — | — |
| 2024 Martinez 16 | 9 | 2938 | 14.62 | 14.17 | 21.23 | 13.05 | 13.19 | 12.97 | 12.99 | 1.59 | 1.41 |
| 2024 Shoal 4 | 11 | 3676 | 16.08 | 11.97 | 17.69 | 16.90 | 16.34 | 15.77 | 16.85 | 1.21 | 2.75 |
| 2024 Shoal 2 | 11 | 3676 | 15.91 | 11.84 | 17.42 | 16.60 | 16.72 | 16.27 | 16.52 | 0.80 | 1.20 |
| Dec Martinez 16 | 10 | 480 | 15.74 | 15.08 | 23.43 | 14.12 | 13.79 | 14.11 | 14.32 | 1.81 | 1.35 |
| Dec Shoal 4 | 9 | 354 | 15.61 | 11.74 | 18.87 | 17.34 | 16.10 | 14.97 | 16.90 | 1.88 | 3.13 |
| Dec Shoal 2 | 9 | 354 | 15.09 | 12.20 | 19.41 | 17.98 | 17.57 | 16.41 | 17.40 | 1.23 | 2.77 |

At Martinez the rate fit improves 14-day error by 12.51% and 7.90% on four and nine starts. Week two improves by 8.38% and 8.90%. Every deletion of one launch leaves a gain of at least 0.78 cm/s. The separate five-hour fits also pass. Only one start beyond each year’s common calendar is available to the short-history method.

At the shoal both bins had eleven 14-day and nine short matched starts in 2024. The earlier 35-day method beats the published harmonic by 4.11 and 4.07 cm/s over 14 days. The rate method loses to that harmonic by 0.82 and 0.69 cm/s. Neither separate ebb and flood fits nor the changing-area term catches the earlier method. The two depths share a mooring. They are not independent evidence from two sites. In 2023 neither bin has sufficient observations for this test.

[2023 numerical results](shoal-2023.json) · [2024 numerical results](shoal-2024.json) · [Short December tests](shoal-archive.json) · [Solver trace](shoal.py) · [Prediction and comparisons](projection.py)

## Does a reconstructed level pair give a similar shortcut?

The [other approach](strait-gauge-current-plan.md) fits three days of currents against reconstructed astronomical tides at the same two local gauges as the [longer predictor](currents.md). No new hydraulic route enters Oakland. The mean-wave test uses the average level and its derivative. The two-wave test gives both levels and both derivatives independent weights. A nonlinear version adds squared head difference and a surface level times filling-rate term.

The following calendar uses the original meter starts every three days. It differs from the 25 seasonal weather starts above. All numbers are 14-day vector RMSE in cm/s except start and observation counts. The simultaneous 72-hour and 35-day requirements can drop a start from the earlier results. Published comparisons are nominal wherever year, depth or beam evidence is absent.

| Season and bin | Starts | Pairs | NOAA | Mixed | Mean wave | Two waves | Nonlinear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2023 Martinez 16 | 14 | 4700 | 20.06 | 13.79 | 22.58 | 21.70 | 23.54 |
| 2023 Shoal 4 | 0 | 0 | — | — | — | — | — |
| 2023 Shoal 2 | 0 | 0 | — | — | — | — | — |
| 2023 Oakland Outer 4 | 0 | 0 | — | — | — | — | — |
| 2023 Oakland Outer 2 | 0 | 0 | — | — | — | — | — |
| 2023 Oakland Inner 4 | 14 | 4683 | 13.65 | 10.32 | 13.43 | 12.30 | 12.68 |
| 2023 Oakland Inner 2 | 14 | 4683 | 14.83 | 11.58 | 15.48 | 13.65 | 14.42 |
| 2024 Martinez 16 | 53 | 17639 | 14.64 | 14.33 | 24.43 | 22.65 | 26.04 |
| 2024 Shoal 4 | 74 | 24416 | 15.80 | 11.80 | 19.00 | 15.27 | 15.67 |
| 2024 Shoal 2 | 74 | 24416 | 15.63 | 11.83 | 21.40 | 16.53 | 16.50 |
| 2024 Oakland Outer 4 | 28 | 8986 | 13.20 | 12.48 | 16.13 | 16.57 | 15.81 |
| 2024 Oakland Outer 2 | 28 | 8986 | 14.89 | 13.96 | 16.39 | 17.05 | 16.83 |
| 2024 Oakland Inner 4 | 75 | 24106 | 16.40 | 14.68 | 17.97 | 16.91 | 17.63 |
| 2024 Oakland Inner 2 | 75 | 24106 | 16.91 | 14.09 | 17.56 | 15.28 | 15.50 |

On the eligible bins, average 2023 error was 11.90 cm/s for the mixed model and 15.88 cm/s for two waves. The 2024 figures were 13.31 and 17.18 cm/s. With a 15-day spacing they become 13.34 and 16.77 cm/s. The earlier year lacks four spaced starts. On the five compatible 2024 depth panels the two-wave model gave 16.21 cm/s, the published current 15.93 and the mixed model 13.27. The two-wave fit loses against the longer model at every eligible bin. The mean and nonlinear alternatives also miss the overall target. A local fit against only three days of reconstructed waves is insufficient here.

[Earlier full calendar](waves-2023.json) · [Later full calendar](waves-2024.json) · [Reproduction](supplement.md)

**Decision.** Keep the earlier 35-day predictor as the multistation reference. Retain the three-day channel and rate result at Martinez for an independent test. A useful explanation would have to account for the different response at the shoal, including variation with depth. Neither method changes modeled discharge or transports salt.
