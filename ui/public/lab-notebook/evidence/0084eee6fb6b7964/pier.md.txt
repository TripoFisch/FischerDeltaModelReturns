# Why can a better tide give a worse current at the pier?

The [new sections and mapped travel distances](bed.md) brought the tide closer to both Martinez and Port Chicago. At Martinez the calculated section velocity fell farther from the meter. A three-day fit linking that meter to the **earlier** channel calculation gave a better prediction of flow along the flood axis than our previous 35-day meter predictor. The distinction matters when evaluating a change in model geometry.

## Water levels at both shores

The [registered inland study](strait-inland-plan.md) replays the full [25-start weather calendar](weather.md). Each hydraulic calculation has a 24-hour gradual introduction and 96-hour warm-up followed by 14 days at 15-minute steps. The earlier San Pablo and eastern banks are the three parallel paths in the [corridor study](corridor.md). The fixed Pacific time flow sources are unchanged. All seasonal routes ran on every date. We issued the forecast in simulation at 09 UTC, using preceding meter histories only where explicitly stated. These are developmental tests on previously seen dates.

Each row gives 14-day water-level RMSE in **centimetres** at Martinez (M), Port Chicago (P) and their arithmetic mean. The two stations must both have at least 90% simultaneous hours in each scored band. Twelve full starts qualified in 2023 and eleven in 2024. Each station is scored against local mean lower low water. Head is RMSE of the difference between the two levels on the common NAVD88 reference, positive from Martinez toward Port Chicago.

| Route | 2023 M | 2023 P | Mean | Head | 2024 M | 2024 P | Mean | Head |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Earlier parallel banks | 15.60 | 14.56 | 15.08 | 4.37 | 14.68 | 14.32 | 14.50 | 4.31 |
| West strait | 14.88 | 13.15 | 14.02 | 5.73 | 14.67 | 13.36 | 14.02 | 5.67 |
| East strait | 14.18 | 13.10 | 13.64 | 4.70 | 13.47 | 13.00 | 13.23 | 4.63 |
| Both strait profiles | 16.84 | 13.61 | 15.23 | 7.18 | 16.80 | 13.90 | 15.35 | 6.99 |
| Profiles and lengths | 12.57 | 12.40 | 12.49 | 4.06 | 12.04 | 12.43 | 12.24 | 4.01 |
| Five profiles and lengths | 11.46 | 16.17 | 13.81 | 7.32 | 10.26 | 15.45 | 12.85 | 6.98 |
| Profiles, lengths, pressure | 12.01 | 11.80 | 11.90 | 4.05 | 11.50 | 11.77 | 11.63 | 4.00 |
| Earlier banks, pressure | 15.25 | 14.14 | 14.70 | 4.36 | 14.36 | 13.85 | 14.11 | 4.31 |
| Earlier banks, full pressure | 14.87 | 13.69 | 14.28 | 4.36 | 13.97 | 13.17 | 13.57 | 4.31 |
| Earlier banks, linear weight | 15.23 | 14.11 | 14.67 | 4.36 | 14.33 | 13.79 | 14.06 | 4.31 |
| Local tidal fit | 8.33 | 8.45 | 8.39 | 2.73 | 7.07 | 7.40 | 7.23 | 2.28 |
| NOAA harmonic | 16.70 | 15.26 | 15.98 | 4.51 | 9.50 | 9.26 | 9.38 | 3.84 |

Both mapped strait sections with all six lengths improve the two-station mean and the head. Keeping only the two sections and the old lengths increases the head error sharply. The [inlet pressure test](strait-weather-route-plan.md) imposes the [seven-day weighted forecast](weather.md) **only at San Francisco**, starting at zero correction at issue and interpolating the predicted change at each step. The fully weighted and linear alternatives use the earlier banks. Adding pressure helped water level on each route. The head hardly changed. A broad coastal water-level response affects both stations similarly.

[2023 scores](pier-all-2023.json) · [2024 scores](pier-all-2024.json) · [Original 2023 dates](pier-original-2023.json) · [Original 2024 dates](pier-original-2024.json) · [Shifted 2023 dates](pier-shifted-2023.json) · [Shifted 2024 dates](pier-shifted-2024.json) · [Flows](inland-drivers.json) · [Run checks](inland-audit.json)

## Velocity without a recent current observation

The [direction test](strait-reversal-plan.md) uses cross-section discharge divided by area at the eastern end of the strait. Interpolate the solver's values to each native meter minute. The observed component in the 60° flood direction is east times sin(60°) plus north times cos(60°). Wrong direction is the percentage of opposite signs or predicted zero when measured component magnitude exceeds 10 cm/s. RMSE and signed bias use **cm/s**. Require 70% coverage per band. Five full starts qualified in 2023 and twelve in 2024.

The [momentum alternative](strait-head-current-plan.md) uses the two local reconstructed tides, each with its own earlier three-day anomaly. It accelerates the water at gravity times the gradient, opposed by quadratic Manning friction, over about 8 km with mean depth 5.63 m. Start two days before issue and integrate in one-minute steps with fourth-order Runge–Kutta. Repeating at 30 seconds changed the result by less than 0.000001 m/s. One alternative balances drag against the instantaneous gradient alone. Another adds the rate at which the intervening reach fills, taking half the stored volume from the west. Neither alternative uses a measured future slope.

| Route | 2023 RMSE | Bias | Wrong % | 2024 RMSE | Bias | Wrong % |
| --- | --- | --- | --- | --- | --- | --- |
| Earlier parallel banks | 27.35 | -10.31 | 6.24 | 29.18 | -13.00 | 5.97 |
| West strait | 29.07 | -10.72 | 8.97 | 30.44 | -13.40 | 8.26 |
| East strait | 40.41 | -8.03 | 7.15 | 42.19 | -10.03 | 6.66 |
| Profiles and lengths | 38.80 | -8.19 | 5.27 | 40.83 | -10.20 | 5.66 |
| Profiles, lengths, pressure | 38.70 | -8.19 | 5.20 | 40.80 | -10.20 | 5.63 |
| Gauge slope and inertia | 36.74 | -21.87 | 10.47 | 39.79 | -24.67 | 12.18 |
| Steady slope | 51.23 | -21.39 | 22.63 | 52.44 | -23.97 | 22.51 |
| Inertia and storage | 35.59 | -21.88 | 9.56 | 38.58 | -24.68 | 11.32 |
| NOAA nominal | 13.48 | -1.65 | 0.91 | 14.30 | -2.80 | 1.74 |

Wrong direction improved for the mapped route even as velocity error worsened. The [Martinez side-facing instrument](shore.md) samples about 65 m along its beam at bin 16. The station is about 1.15 km from the model section endpoint. The beam range does not establish vertical depth. The published current is a **nominal** comparison only. A pier velocity cannot identify total flow, and agreement in stage cannot establish the flow distribution.

[Meter availability and integration checks](pier-audit.json) · [Motion equation](head_current.py) · [Station pairing](pier.py)

## Two ways of explaining the residual level error

First change how the solver partitions momentum. The [deeper division](strait-head-wave-plan.md) uses a boundary at 4 m below the reference between the main current and each of three shallow banks instead of 1.6 m. The total cross section at a common stage is unchanged. The comparison holds both mapped Carquinez sections and six travel lengths fixed.

Then estimate **what the gauge would see**, leaving the hydraulic flow untouched. The [measurement study](strait-pier-level-plan.md) requires at least 58 unflagged observations during the preceding 72 hours, ending one hour before launch. A shared anomaly leaves head unchanged. Individual offsets change the head. A third method fits a constant, a gain and a term proportional to modeled water-level rise or fall at each gauge. Training uses only preceding observations and variation in the earlier modeled series. The code checks rank and conditioning.

| Route | 2023 mean | Head | 2024 mean | Head | December shape |
| --- | --- | --- | --- | --- | --- |
| Mapped, 1.6 m | 12.49 | 4.06 | 12.24 | 4.01 | 11.65 |
| Mapped, 4 m | 12.04 | 4.18 | 11.64 | 4.21 | 10.45 |
| 4 m and shared offset | 10.96 | 4.18 | 9.78 | 4.21 | 10.45 |
| 4 m and site offsets | 10.92 | 3.70 | 9.72 | 3.61 | 10.45 |
| 4 m with rate | 10.76 | 2.89 | 9.34 | 2.98 | 9.87 |
| 1.6 m with rate | 10.79 | 2.53 | 9.30 | 2.70 | 9.92 |
| 4 m and weather | 11.42 | 4.18 | 10.98 | 4.20 | — |
| 4 m, weather and rate | 10.24 | 2.90 | 8.98 | 2.98 | — |
| 1.6 m, weather and rate | 10.26 | 2.53 | 8.93 | 2.69 | — |
| Local tidal fit | 8.39 | 2.73 | 7.23 | 2.28 | 8.31 |
| NOAA harmonic | 15.98 | 4.51 | 9.38 | 3.84 | 8.37 |
| SFBOFS | — | — | — | — | 7.70 |

The seasonal scores are 14-day absolute RMSE and head error in cm. The last column is **48-hour shape RMSE** in cm at nine December starts meeting the 40-hour simultaneous threshold. It removes each launch's station means because the [archived SFBOFS forecast](archive.md) uses another datum. A constant change in level cannot alter that score. No weather correction was calculated for December.

The deeper division reduced water-level errors at both stations in each year, including both weeks. It **increased** head error by 3.14% and 4.96%. In 2024 the 4 m configuration raised final-day head error 5.73%. The stage and rate fit helped over raw hydraulics. Relative to the simple site offsets the 4 m version narrowly failed one 2023 station-band guard, with an increase of 5.03%. The 1.6 m version cleared both seasonal level comparisons. Both remained behind the local tide fits on overall seasonal levels and behind SFBOFS in December.

## A separate prediction at the current meter

The [point-velocity study](strait-pier-velocity-plan.md) needs 58 valid hourly samples in the preceding 72 hours at the meter. The model velocity and derivative are sampled at those times. For a second test all readings end at least five hours before the issue. The response fit includes a constant and gain, then a velocity derivative to account for phase differences. Two more terms are tested separately, absolute velocity to allow different flood and ebb gains, and velocity times water level to allow a change of active area.

The earlier [35-day mixed method](currents.md) combines astronomical currents with reconstructed level waves. For this comparison both methods predict the same scalar flood-axis component. Four seasonal starts qualified for both in 2023 and nine in 2024. All ten short December starts qualified for current. Errors are **cm/s** and direction mistakes are percentages on readings over 10 cm/s in magnitude. December covers 48 hours.

| Point estimate | 2023 error | Wrong % | 2024 error | Wrong % | December error | Wrong % |
| --- | --- | --- | --- | --- | --- | --- |
| Earlier route | 27.21 | 6.24 | 29.12 | 6.12 | 30.92 | 7.22 |
| Gain only | 21.74 | 5.84 | 20.89 | 5.42 | 23.13 | 6.32 |
| Velocity and rate | 11.38 | 0.65 | 12.47 | 1.41 | 13.62 | 1.35 |
| Separate ebb and flood | 11.46 | 0.73 | 12.64 | 1.56 | 13.24 | 1.35 |
| Changing area | 11.32 | 0.65 | 12.41 | 1.22 | 13.59 | 1.13 |
| Rate, five-hour delay | 11.43 | 0.65 | 12.42 | 1.41 | 13.82 | 1.35 |
| Mapped, 1.6 m and rate | 11.78 | 0.73 | 13.21 | 1.63 | 14.35 | 0.90 |
| Mapped, 4 m and rate | 12.43 | 0.73 | 13.52 | 1.82 | 15.11 | 0.90 |
| 35-day mixed | 13.18 | 0.89 | 13.66 | 1.59 | 14.63 | 1.81 |
| 35-day mixed, delayed | 13.27 | 0.89 | 13.72 | 1.56 | 14.80 | 1.81 |
| NOAA nominal | 13.32 | 0.89 | 14.12 | 1.85 | 15.24 | 2.03 |

| 2024 method | 1–48 h | Days 3–7 | Week two | Day 14 | All |
| --- | --- | --- | --- | --- | --- |
| 35-day mixed | 12.75 | 13.93 | 13.77 | 12.90 | 13.66 |
| Velocity and rate | 11.68 | 12.85 | 12.42 | 11.63 | 12.47 |
| 35-day delayed | 12.84 | 13.98 | 13.81 | 12.94 | 13.72 |
| Velocity and rate delayed | 11.72 | 12.77 | 12.35 | 11.56 | 12.42 |

With the earlier route, adding a derivative to the simple gain produced the largest change. It outperformed the 35-day predictor by 13.64% in 2023 and 8.73% in 2024. The average gain survived removing each start individually and delaying the inputs by four additional hours. Results were still favorable in the short December tests. The same fit on the deeper mapped route improved on raw velocity but missed the 2024 direction and final-day limits against the 35-day predictor. Without requiring the 35-day predictor, the three-day method qualified for five and ten starts. Its earlier-route scores were 11.37 and 12.52 cm/s.

The next test must include the east and north components together and a meter outside Martinez. A derivative fit can correct a local time difference without fixing its hydraulic origin. All these checks leave the model's original discharge, storage and mass balance unchanged.

[2023 measurement comparisons](operators-2023.json) · [2024 comparisons](operators-2024.json) · [December comparisons](operators-archive.json) · [Earlier observations and coefficients](operators-audit.json) · [Solver checks](response-audit.json) · [Reproduction guide](supplement.md)
