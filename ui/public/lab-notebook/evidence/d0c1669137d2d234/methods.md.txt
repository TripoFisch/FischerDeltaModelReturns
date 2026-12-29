# How we tested the river

## Sources and clocks

The [California Nevada River Forecast Center](https://www.cnrfc.noaa.gov/csv/) publishes the dated FeatherYuba deterministic and hourly ensemble files. We used only GRIC1 QINE for Gridley and ORDC1 QINE for reservoir inflow. Each thousand cubic feet per second equals 28.316846592 m³/s. The deterministic decoder was checked against the Sturgeon parser. An archive had to carry a matching nominal issue and a modification timestamp later than that issue and no later than launch. An archive timestamp is a useful guard, not an exact historical distribution log.

* The 2023 FeatherYuba bulletins at the four chosen cycles had no Gridley forecast column. The same four LowerSacramento deterministic bulletins did not remedy that gap. These cycles cannot select a winner for any forecast correction. The seven-day offset decay and six-hour change gate were fixed alternatives registered after discovery of this gap.
* All four 2024 and all four winter bulletins supported both products. Two summer 2026 deterministic files were too late under the archive-clock test. All eight summer 2024 and 2026 ensembles were eligible. We used no substitute issue.
* The [California Data Exchange Center](https://cdec.water.ca.gov/) supplied JSON measurements. Hourly Thermalito total release THA 85 and Oroville storage ORO 15 use hourly records. GRL 20 and FSB 20 give discharge and GRL 1 gives stage on event records. The original JSON contains both measurement timestamps and flags. The prior summer storage archive requested SHA and ORO together and this study explicitly filters for ORO.
* We interpret JSON timestamps as fixed UTC−8, and repeat selected checks in California civil time. The main calculation requires both recorded times to be at least one hour old, with two hours as a sensitivity. Only measured whole hours enter scoring. Missing verification stays missing. Each branch uses its own ten-day lookback. A timestamp check cannot reconstruct later revisions or reporting delays.

The 08 UTC launch follows the previous 12 UTC nominal bulletin by 20 hours. An application forecast of hours 1–336 therefore evaluates agency hours 21–356. The separate nominal-time comparison stops the independent inputs an hour before 12 UTC, keeps the same future targets, and isolates agency hours 21–336 from 337–356. We cannot compare the first 20 agency hours in this design. The deterministic archive supplies only the first 220 hours after our launch. The later flat continuation in the separate carry experiment has no agency skill claim. The year and month choices are fixed in [design.md](design.md) and [before.json](before.json).

## What counted

We compared hourly discharge errors on common observations, including mean absolute error, root mean square error, signed bias, the 90th percentile of absolute errors, individual and equally weighted starts, and omission of each start. Positive bias means too much predicted flow. An important change must reach 10 m³/s and 8% of the larger of the two levels. A wrong-direction call counts as both a miss and a false call. Forecast events count affected hours relative to the starting gauge. They do not count independent operations.

Use the common arrays in products, or the separate nominal-time arrays, for model comparisons. The variants arrays give each method its own support. For example, summer 2026 shows 12.68 m³/s for the recent release offset on 844 hours. The complete 1,142-hour reference includes a major outage and is not a fair comparison. The June 9 reading was 160 hours old. A method with insufficient recent data cannot claim the absent hours.

| Winter lead after launch | Pairs | Agency mean | One-day transition | Hold GRL | Latest release |
|---|---:|---:|---:|---:|---:|
| Day 1 | 96 | 4.55 | 3.72 | 36.30 | 38.92 |
| Days 2–7 | 575 | 47.48 | 47.48 | 57.04 | 60.87 |
| Week 2 | 668 | 105.42 | 105.42 | 69.90 | 73.88 |
| Day 14 alone | 96 | 118.59 | 118.59 | 87.75 | 92.58 |

These are hourly root mean square errors in m³/s. In winter the one-day transition missed 924 of 1,047 changed hours and gave 200 false calls. Holding the gauge missed every change and gave no false calls. Holding the previous day's available mean achieved 60.83 m³/s overall but missed 773 changed hours and gave 61 false calls. It is a control, not a new independent forecast service.

## Mechanisms and limitations

**Release travel.** Measured changes must first pass the upstream gauge. Our rolling short-lead tests launch one hour after a known sample. A lead of three hours checks the river four hours after that sample. A three-hour travel assumption and a three-hour forecast lead mean different things. The 2021–22 nonnegative lag fit separated low and high releases at 84.67 m³/s. The combined 2023 hours selected this split, but at the 14 winter pulse starts it gave 34.44 m³/s against 17.73 for a fixed three-hour lag. The first tests use a common endpoint for all leads. The additional endpoints files restore eligible starts at each lead. They preserve the original fit. The pulse thresholds, missing anchors, linked operations and sensitivity to leaving each group out matter more than the number of hourly rows.

**Channel physics.** The alternative wave model solves conservation of area over 11.336 km with upstream discharge held after cutoff and a historical relation A = 87.16 Q^0.27235 in SI units. We used 104 Gridley measurements from 1987–98. The conservative test has 12 finite volumes, repeated with 6 and 24 and with areas shifted 15% each way. Its mass check applies to the simulated reach only. Restoring a local measured difference afterwards is a separate statistical correction. The historical area fit cannot identify today's geometry, gate commands, tributaries or backwater. In a separate experiment Sturgeon's actual river routing code runs at 900 seconds with three controlled boundary signals. Its cell 11 is nearest the original chainage and cell 12 is nearer the map projection. Reassigning the plotted element cannot fix an incorrect boundary.

**Storage.** [DWR's survey account](https://water.ca.gov/News/Blog/2024/Jun-24/Climate-Readiness---Using-Advanced-Lasers-and-Sonar-to-Determine-if-Lake-Oroville-Has-Lost-Capacity) and [June 28 update](https://water.ca.gov/News/Blog/2024/Jun-24/Oroville-Update-6-28-2024) describe the July 1 change from 3,537,577 to 3,424,753 acre-feet. Around the change, a one-hour volume difference of −136.26 million m³ implies −37,849 m³/s. We retain the data and suppress the differenced proxy across the ambiguous boundary. We also check both capacities retrospectively and use a series-only step detector. Gross capacity does not tell us the permitted operating level. Water need not leave the reservoir whenever a forward calculation approaches that capacity.

**Uncertainty.** Daily averages require 24 measured hours and complete members. The central 80% range runs from the 10th to the 90th percentile. Its score adds ten times the distance outside the band to its width. Lower is better. The change-probability score is squared probability error. The analogue method uses 75 earlier three-day-spaced starts, many with overlapping windows. It uses no test targets. Its twelve closest weeks can repeat between launches. All training weeks are in the warm season. The February and March test is deliberately outside that season. Winter interval score improved from 569.03 to 246.37 m³/s and probability score from 0.500 to 0.084. Mean width grew from 1.09 to 214.28 m³/s. In 2024 the interval score worsened from 117.07 to 121.04. Measurement tolerance cases test sensitivity without asserting a known sensor error.

## Finding results

* Source URLs, retrieval clocks, labels and availability are in issued, water, alternate, clock and gauge. Signal and history examine station consistency, age and cutoff enforcement.
* The 2023 selections are in choices and lag-selection. Pulse, packet, wave and endpoints cover the shorter tests. Kernels, response-checks and wave-controls retain the fitted or synthetic diagnostics.
* Independent, products, stress, quiet and transition cover the forecast trials. Geometry and storage test physical explanations. Spread, spread-training and analogues describe the uncertainty experiments.
* Result suffixes are 2023, 2024 and 2026 for summer, and winter for the separately acquired 2026 panel. Unsupported scores are empty or carry zero pairs. Keep all negative and incomplete results when interpreting these experiments.
