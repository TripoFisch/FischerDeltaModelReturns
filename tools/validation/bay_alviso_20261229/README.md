# South Bay ponds and two-week temperature

**Alviso Slough and the A8 feeder, 29 December 2026.** These are experiments for Sturgeon 2.1.3. They do not change the solver, production connections or public scorecard.

Three practical conclusions came from following an [aerial gap](../bay_rims_20261229/air.md) in the [compiled Bay geometry](../bay_berms_20261229/ownership.json).

* The water entering A8 has to go somewhere. Test the other connections before attaching an isolated storage pond.
* Near the bed, a daily heating cycle plus a tidal cycle and a fading starting offset improved all four two-week temperature comparisons in a later summer. Carry this local predictor into a different season.
* Using a weather forecast also helped on average, with important exceptions in warm periods. The available weather was recreated later. There is no evidence here of a live weather-assisted win or a better gate discharge model.

## Where can the water go?

The [USGS synthesis](https://doi.org/10.3133/sir20225113), figures 41, 43 and 44 and table 7, puts the two instruments on the slough side. The near-bed probes were 0.40 m above the feeder bed and 0.46 m above the main slough bed. Neither measures a difference in water level across the gates. The study describes five open bays during July 2016 and eight during July 2017. See also the [2018 refuge operating diagrams](../bay_berms_20261229/receipt-diagram.json). The A5 structure connects to Guadalupe Slough and A7 to Alviso Slough. The [field study](https://www.southbayrestoration.org/sites/default/files/documents/hobbs_nekton_comparison_sloughs.pdf#page=6) and [restoration review](https://www.southbayrestoration.org/sites/default/files/documents/nmfs_bo_south_bay_salt_ponds_phase_2_final_05242018.pdf#page=26) give approximate footprint estimates of 1,280 and 1,400 acres. For the most generous storage test we used [1,440 acres](https://www.southbayrestoration.org/milestone/1440-acres-ponds-along-alviso-slough-ponds-a8-a7-and-a5-are-connected-bay-1-gate-new-8). None of these estimates measures the area inundated at an instant.

Two early plan labels need correction. The DOI and printed title give report **2022–5113** despite a filename ending in 5013. Table 7 reports daily sample means and standard errors. The initial description as regression slopes was wrong. The [curve check](alviso-curves-plan.md) recorded those corrections before calculation.

The sign convention below uses positive numbers for water entering through the A8 feeder. The USGS table uses negative values. Multiplying the four published mean rates by their listed durations gives a scale estimate. It cannot reconstruct missing 15-minute readings.

| Listed period | Days | Mean intake, m³/s | Volume implied by mean, million m³ |
|---|---:|---:|---:|
| 10 Feb 2016 to 7 Jan 2017 | 332 | 4.31 | 123.504 |
| 7 Jan to 28 Feb 2017 | 52 | 5.79 | 26.000 |
| 1 Mar to 1 Jun 2017 | 92 | 3.84 | 30.544 |
| 1 Jun 2017 to 27 Feb 2018 | 271 | 0.96 | 22.493 |

This counts the 747 listed days and leaves out the break between B and C. The implied intake of 202.541 million m³ equals a 34.76 m rise over 1,440 acres. Even after subtracting twice every reported standard error, halving the result, allowing a 4 m rise and 10 mm/day evaporation across that whole area, the initial 332 days require 0.608 m³/s of other loss. Across all listed days the corresponding rate is 0.435 m³/s. Individual shorter periods did not force that result. A single missed 15 minutes at ten times the mean represents just 0.031% of the first period’s implied intake. A systematic rating error could matter much more.

The figure and table disagree in detail. The printed right axis and water legend imply about 234 million m³ from the first to last visible trace, and periods A, B and D exceed the [registered discrepancy allowance](alviso-curves-plan.md). On the printed suspended sediment axis the order of magnitude disagrees too. The normalized shapes resemble the opposite quantities more closely. Repeating the extraction at two scales changed the water estimates by up to 0.28% of the plotted vertical range. This does not identify a cause. We preserved both interpretations in [the budget data](budget.json), used the table alone for the stress test and did no parameter fitting. A second outlet, seepage or large systematic error all remain possible.

## What did the thermometers say?

A public [station inventory](archive.json) returned no discharge at the feeder on either 42-day request. A blank half-day in 2016 also concealed some [later water-quality measurements](outage.json). The [clock checks](clock.json) retain unique approved unqualified observations within 90 seconds of each 15-minute UTC bin. At least 80% of both the lookback and target intervals, a recent full-day control and a final reading within an hour are required. Missing bins carry no score. Gaps can result from servicing or publication as well as fouling.

The only 2016 training cases were the two slough issues. We chose the local cycle with a 48 hour relaxation there. We froze the formulas and decisions before reading the 2017 field values. Each forecast uses the **previous 14 days** of that station and runs forward **14 days** from 00 UTC. The second launch can use observations from the first interval once those times have passed. The two stations share weather and are close together. These four cases supply two start dates, not four independent weather events.

| July 2017 launch | Valid readings | Hold last | Prior day mean | Local cycles | First day air reference¹ | Fortnight air reference |
|---|---:|---:|---:|---:|---:|---:|
| Slough 15 July | 1,319 | 1.551 | 0.936 | 0.834 | 0.769 | 0.789 |
| Slough 29 July | 1,322 | 1.946 | 0.990 | 0.813 | 1.245 | 0.721 |
| Feeder 15 July | 1,320 | 1.431 | 1.078 | 0.893 | 0.805 | 0.825 |
| Feeder 29 July | 1,324 | 1.605 | 1.167 | 0.852 | 1.378 | 0.800 |
| Pooled RMSE in °C | 5,285 | 1.645 | 1.046 | 0.848 | 1.083 | 0.785 |

¹ This first weather alternative failed in development. It appears only as a contrast. RMSE takes the square root of the mean squared difference from measured temperature. The local fit includes daily and half-day solar terms, two tidal periods and the fading average residual from the final day. A 14-day constant mean scored 1.052°C. Holding the last reading is especially vulnerable here because these issues start in the local afternoon. Moving the cutoff back three bins reduced that control to 1.491°C, still well above the local fit at 0.849°C.

### Where the weather helped and where it hurt

The [NOAA GEFSv12 retrospective control forecasts](https://noaa-gefs-retrospective.s3.amazonaws.com/Description_of_reforecast_data.pdf) were made later. This exercise assumes each complete modeled trajectory is known at its historical starting time. We do not know what had actually been published at the time for these water or weather inputs. No observed future weather or water enters a forecast. We compare a local statistical prediction with two reduced thermal responses, not with a competitor’s issued water forecast.

The first response measured forecast air changes relative to the first forecast day. When starting water is already warm, that can apply a cooling trend on top of a water offset that is already fading. The [revised reference](alviso-airreference-plan.md) centers the trailing air temperature on the forecast fortnight. The chosen response relaxes over 24 hours with a gain of 0.25°C per modeled °C. It improved all four complete issues and lowered pooled error by 7.49% relative to the local fit.

| Target days | Readings | Local error in °C | Revised weather error in °C |
|---|---:|---:|---:|
| 1–3 | 1,152 | 1.084 | 1.103 |
| 4–7 | 1,506 | 0.629 | 0.485 |
| 8–14 | 2,627 | 0.840 | 0.756 |

Three problems remain.

1. Most of the mean-square gain came after the weather grid switched from 0.25° at three hours to 0.5° at six hours. Over days 1–10 the errors were 0.770 and 0.768°C. Over days 11–14 they were 1.024 and 0.826°C. Using six-hour forecasts throughout reduced the gain to 4.08%, below the 5% requirement.
2. The sum of absolute errors in degree-hours above 24°C rose from 258.5 to 264.8 across the four issues. The late hottest-decile RMSE also rose from 0.660 to 0.787°C. The 24°C threshold simply tests warm exposure. It does not identify a fish stress threshold. Error on the hottest observations alone favors a warm constant that overpredicts many cooler hours.
3. A [tide-dependent solar response](alviso-tidalheating-plan.md) improved pooled error by only 0.63%. Daily range modulation failed in development. These trials do not measure the true mixing depth.

### Conductance still misses the large swings

Only the 15 July 2017 feeder launch qualified, with 1,101 of 1,344 targets and no readings on days 13–14. The mixed periodic fit scored 4,358 µS/cm versus 5,216 holding last and 4,417 using the preceding day. It predicted a standard deviation of 905 µS/cm where the instrument saw 3,326. The tidal thermometer signal, its tendency and both together all lost to direct conductance harmonics. With a 45 minute longer reporting lag, persistence scored 4,112 while the mixed fit stayed near 4,358. Removing the two flagged observational spikes barely affected the result. One incomplete interval cannot establish transport skill.

## Evidence

[Development](development.json) and [revised development](alternate.json) record all selections. [Reserved year](transfer.json) and [revised reserved year](reserved.json) retain the failures, clocks and alternatives. The [audit](audit.json) repeated 285 primary traces after hiding every water reading from launch onward. Every value matched. It also recomputed paired error separately by site, launch, grid, lead and high-temperature periods. The [replay guide](reproduce.md) identifies the raw archives, reduced weather inputs, missing support and arithmetic checks.
