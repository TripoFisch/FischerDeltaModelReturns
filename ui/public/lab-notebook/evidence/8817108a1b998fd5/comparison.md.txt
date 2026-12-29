# How closely did the calculated tide follow measurements?

## Water levels

We reconstructed starts every three days from 2 April through 17 October 2023 and 2 April through 13 December 2024 at 09 UTC. We also used 14 non-overlapping 2021 windows from the earlier shelf experiment. The [2021](levels-2021.json), [2023](levels-2023.json) and [2024](levels-2024.json) files identify all dates. These are previously examined data. Input timestamps precede each nominal launch, but later corrections to historical records can remain. No first-publication time is assumed.

The tide at San Francisco was fit before the test years to 362 days in 2022, or 2020 for the 2021 replay. The forced station and Point Reyes are excluded from every interior score. Each generated curve receives its own local mean error correction over the previous 72 hours. The unadjusted NOAA harmonic product is a published prediction used for reference. It has no matched issuance timestamp. It is distinct from the issued SFBOFS model assessments in the [shelf study](../bay_shelf_20261229/comparison.md). No pressure correction from that study enters this experiment.

Require 85% valid local levels in 59 days, at least 20 in 25 hours and 58 in the previous 72 hours, ending an hour before launch. Repeat with a five-hour delay. Accepted levels were at most two and six hours old respectively. We also repeated the scoring with all finite target readings, the same simultaneous measured hours at all sites, only the strict station positions, only Martinez and Port Chicago, and non-overlapping starts. See [input ages](ages.json).

For each evaluation horizon require 90% matched target hours for a launch and at least four launches per station. Pool squared differences over paired readings at each station, take the square root, then average those station errors with equal weight. Overlapping starts can share measured hours. The launch deletion and disjoint-date checks do not give 157 independent storms or a confidence interval. The five bands are hours 1–48, hours 49–168, days 8–14, the last 24 hours and the whole 336 hours. In the tables, a lower number is better.

| Level method, whole-window error in cm | 2023 | 2024 | 2021 |
| --- | ---: | ---: | ---: |
| Hold most recent reading | 85.05 | 86.10 | 82.03 |
| Published tide | 14.67 | 8.23 | 8.55 |
| Local reference with 15 components | 8.90 | 9.56 | 9.04 |
| Local annual fit with 56 components | **7.35** | **7.23** | **7.22** |
| Same San Francisco tide everywhere | 33.47 | 33.67 | 34.45 |
| Connected, rotating, 600 m | 16.99 | 17.08 | 18.66 |
| No rotation | 17.52 | 17.60 | 19.18 |
| Opposite rotation | 17.90 | 17.98 | 19.53 |
| Half reference speed for stress | 24.36 | 24.38 | 26.16 |
| Twice reference speed for stress | 11.79 | 11.90 | 12.59 |
| Sealed eastern end | 32.46 | 32.45 | 34.32 |
| Reflecting 24 km continuation | 29.65 | 29.73 | 31.31 |
| Restrict survey to mapped water | 17.24 | 17.32 | 18.91 |
| Single interior patch per square | 16.95 | 17.04 | 18.62 |
| Shorter domain and wider eastern opening | 15.69 | 15.78 | 17.30 |
| Connected, rotating, 300 m | 17.28 | 17.37 | 18.98 |
| Move entrance inland 1,800 m, retain one mouth | 17.07 | 17.16 | 18.75 |
| Move entrance inland 1,200 m | 17.01 | 17.10 | 18.68 |

The 2024 averages conceal opposite responses. Doubling the reference speed cuts northern errors by about half but raises Redwood City's by almost a third. The strongest adverse change across all bands is 34.1% during the first two days there.

| 2024 interior site | Paired hours | Local annual fit | Published | Connected grid | Double stress | Shorter box |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Alameda | 28,888 | 6.67 | 6.66 | 9.52 | 7.43 | 9.53 |
| Richmond | 20,217 | 6.37 | 7.49 | 8.83 | 7.28 | 8.92 |
| Redwood City | 28,729 | 7.16 | 8.49 | 13.06 | 17.17 | 13.09 |
| Martinez | 28,892 | 7.96 | 9.48 | 25.01 | 12.84 | 22.30 |
| Port Chicago | 25,121 | 7.98 | 9.05 | 28.96 | 14.80 | 25.07 |

The annual fit at the five sites scored 6.40 cm in hours 1–48, 7.36 cm during week two and 7.90 cm on day 14 in 2024. The primary physical run scored 16.55, 17.01 and 17.10 cm respectively. Its 14-day error was 18.96 cm after omitting Alameda. Keeping only the short domain passed the predeclared comparisons against the **other physical control** across years. Its greater eastern aperture also includes a shallow northern side bay and it clips connected water. Neither a smaller physical-control error nor a closer boundary is grounds to truncate the modeled estuary. No calculation met the regional standard over the local annual gauge fit.

## Current meters

For these point observations use the original sample minute in each forecast hour, with the inlet harmonic evaluated at that exact UTC time. The [instrument and depth notes](../bay_strait_20261229/currents.md) identify individual bins. The historical calendars cover 14 starts from 6 September to 17 October 2023 and 75 starts from 7 May to 15 December 2024, each three days apart. A positive flow follows the documented local flood direction.

The primary comparator estimates current from 35 days of preceding meter history plus astronomical drivers. Require at least 60% of that period and 36 recent hourly readings, unchanged from the preceding work. The new projections require at least 58 of 72 prior readings and a regression with full rank and condition number below one million. The candidate variables are flood-axis velocity, that component plus its one-hour centered rate, both velocity components, both components and both rates, local modeled stage and its rate, and nearby annual gauge fits and their rates. These centered rates use predicted tides. No future observations enter them. The intercept and regression coefficients act on meter predictions alone.

For each meter and bin, require at least 70% of that horizon with all compared series present and four accepted starts. Vector error is the square root of the average squared east and north error summed at each instant. Count a wrong sign only when measured speed along the flood axis exceeds 10 cm/s in magnitude. Test the uncorrected solutions wherever only a target record exists, the shorter history where available, and separately the full baseline panel, matched published tide and compatible depth. Delay cutoffs by four extra hours and take every fifth nominal start for a disjoint check where supported.

| 2024 site and bin | Starts | Mixed 35 days | Raw physics | Velocity and rates | Published | Published depth support |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Martinez 16 | 53 | 14.33 | 36.28 | 20.19 | 14.64 | No |
| Southampton 4 | 74 | 11.80 | 23.56 | 13.53 | 15.80 | Yes |
| Oakland Outer 4 | 28 | 12.48 | 19.66 | 16.19 | 13.20 | No |
| Oakland Inner 4 | 75 | 14.68 | 26.92 | 19.06 | 16.40 | Yes |

All current entries are cm/s. The nominal published comparison at Martinez and Oakland Outer bin 4 has a depth mismatch, so a competitive interpretation there is unsupported. See [the complete launch summary](vector.txt) for bin 2 and 2023. In 2023 only Martinez and the two Inner Harbor bins supported the historical current comparison. No 2023 bin qualified under the matched-depth test. In 2024 bin 2 qualified at the three ports where it was tested.

At Martinez the uncorrected 2024 run got the flood or ebb direction wrong on 13.04% of active hours. Using velocities and their rates reduced this to 2.76%. The mixed baseline stayed ahead at 1.51%. One projected launch used a most recent observation 12 hours old, a consequence of allowing gaps in 72 hours. The earlier cutoff comparison still favored the mixed baseline by 14.36 to 20.13 cm/s.

The [monthly table](by-month.csv) groups by UTC launch month and inherits all primary paired hours. [The coverage report](months.json) marks 48 usable month and bin groups and 22 without enough complete starts. None of the new projections or direct runs met even the primary monthly thresholds for a 1% reduction over the full window and second week, no increase in the first 48 hours or day 14 and no excess wrong-direction count. The delayed and spaced checks remain on the annual panels. No new meter predictor or channel flux was selected.
