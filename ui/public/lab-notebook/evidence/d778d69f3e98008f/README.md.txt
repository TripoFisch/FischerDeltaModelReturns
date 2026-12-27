# Three estuary checks · 25 December 2026

South Amboy’s peak arrived six minutes late in the revised replay. The same calculation missed Keansburg. Benicia improved over five full fortnights, then missed the last five days of the flood. Rotterdam improved 27 of 28 comparisons with enough observations. None cleared every check. The scorecard stays at 18 green, 6 amber and 2 red.

## Release decisions

| Benchmark | Improvement | Reason to hold |
| --- | --- | --- |
| Amber · Hurricane Sandy | South Amboy peak delay fell from 30 to 6 minutes. Both later storms passed at Keansburg. | Sandy at Keansburg peaked 24 minutes early and 51 cm low. |
| Red · Bay–Delta | Both Benicia sensors and their difference improved in five full windows. | Upper sensor error rose from 1,327 to 2,845 µS/cm over the final five flood days. |
| Red · Rotterdam and Lake 658 | The Dutch branch and mixing changes improved all three depths and the difference in six of seven complete periods. | January 2025 upper error rose from 207 to 226 mg/L. Lake 658 is a separate unresolved test. |

These are historical tests. They do not establish forecast skill. The other 23 rows retain their [previous grades](../third/README.md). The [original checks](protocol.md) and [Dutch holdout dates](holdout.md) preceded the corresponding downloads. The alternatives were investigated against earlier cases. The extra Dutch windows were withheld until the two branch methods were fixed. No results from the held-out stations set the model parameters.

## Hurricane Sandy

The [Sandy Hook gauge](https://tidesandcurrents.noaa.gov/publications/NOAA_Technical_Report_NOS_COOPS_067a.pdf#page=206) stopped at 23:36 UTC on October 29, 2012 at 3.175 m. A high-water mark supplies 27.4 cm of additional rise. It does not provide the crest time. We tested a linear rise, constant deceleration and a half sine wave. Each starts from the final hour’s measured slope and the remaining rise, without shifting a station clock. Discrete sampling can fall just short of the mark. The tail reuses the earlier coastal estimate. These are sensitivity cases for a missing record.

The [South Amboy crest](https://api.waterdata.usgs.gov/ogcapi/v0/collections/peaks/items?monitoring_location_id=USGS-01406710&f=json) occurred at 00:42 UTC on October 30. The six-minute series reached 4.087 m. Each comparison uses the same 210 paired values out of 421 possible times, including both crossings 20 cm below the crest. Positive times mean late. Peak and crossing limits were 15 and 30 minutes, with a 10 cm height limit and lower paired root mean square error than the original run without wind.

| Inlet and solver step | Peak delay min | Height error cm | Rising / falling delay min | Paired error cm |
| --- | --- | --- | --- | --- |
| Previous boundary, 5 min | +30 | +0.6 | +34.4 / +33.1 | 22.53 |
| Height constraint, 5 min | +30 | -5.5 | +29.0 / +33.1 | 21.82 |
| Linear, 5 min | -6 | -14.7 | +14.4 / -20.1 | 19.28 |
| Constant deceleration, 5 min | +30 | -7.1 | +21.7 / +23.0 | 20.11 |
| Half wave, 5 min | +6 | -9.2 | +19.0 / +6.6 | 19.20 |
| Previous boundary, 1 min | +30 | +1.2 | +36.8 / +32.8 | 22.68 |
| Half wave, 1 min | +6 | -8.0 | +19.4 / +4.7 | 19.34 |

The earlier no-wind reference was 25.15 cm. The solver reproduced every imposed stage at the prescribed step. One-minute integration left the original peak 30 minutes late. The half wave moved the entrance peak from 00:30 to 00:20 and removed the second high point. The resulting South Amboy peak was 3.995 m at 00:48, 9.2 cm low. Changing the shape of the recession can move the maximum back outside tolerance.

At Keansburg the continuous record has a gap at the crest. The [USGS peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) is 13.8 ft, or 4.206 m at 00:54 UTC. The half wave produced 3.701 m at 00:30. The earlier error was 46 cm low and six minutes early. A separate shoreline projection and [speed-dependent drag](https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.6/theoretical-basis-for-one-dimensional-and-two-dimensional-hydrodynamic-calculations/2d-unsteady-flow-hydrodynamics/hydraulic-equations/wind-surface-stress) still missed by at least 39 cm. The complete December 2022 and January 2024 storms passed the original wind checks, with peak time errors of zero and 12 minutes. No missing Keansburg curve was reconstructed for scoring.

## Benicia

We used the full initial water volume, unchanged ocean salt donor and four days of warm-up for each coupled Bay replay. The original flood and autumn controls reproduced the previous scores. All new full-domain variants use the connected surveyed sections from cells 18 to 28, [USGS sensor heights](https://waterdata.usgs.gov/monitoring-location/USGS-11455780) of 71 and 19 ft above the bed and fixed elevations. The conversion uses the [station bed depth](https://pubs.usgs.gov/fs/2022/3087/fs20223087.pdf#page=2) and the [Martinez datum](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9415102/datums.json?units=metric). The reference retains its original relative sampling heights.

The remap integrates salt over the actual overlap of old and new layers. A layer that shrinks passes its salt to the layers occupying its former area. The mixed trial adds tidal exchange limited by stable stratification. The table compares that trial to the original control. Each entry is paired conductivity RMSE in µS/cm. The last column measures the simultaneous lower minus upper reading. Fewer pairs can be available there than at either sensor.

| Period | Paired profiles | Upper | Lower | Difference |
| --- | --- | --- | --- | --- |
| Feb 2024 flood | 1,344 | 7,375 → 6,448 | 12,838 → 10,307 | 13,928 → 6,657 |
| Nov–Dec 2026 | 1,339 | 11,214 → 3,018 | 10,701 → 6,150 | 6,731 → 4,808 |
| Jan 2025 | 1,344 | 18,068 → 7,437 | 14,497 → 11,613 | 10,278 → 6,053 |
| Jul 2025 | 1,276 | 8,583 → 3,120 | 7,941 → 6,330 | 8,382 → 5,838 |
| Apr 2025 | 1,342 | 11,998 → 7,742 | 27,484 → 15,263 | 24,939 → 9,040 |
| Flood, final five days | 480 | 1,327 → 2,845 | 19,468 → 11,398 | 19,640 → 8,843 |

The end of the flood matters because a good fortnight can conceal salt left behind as the river freshens. The simple remap reduced late upper error to 1,049 µS/cm. It increased deep winter and summer error. The following checks use every independent period and the late flood subset. Counts include three comparisons per period. Cases share observations and are not independent statistical trials.

| Full Bay variant | Improved or held out of 18 | Regressions |
| --- | --- | --- |
| Survey and fixed sensors only | 5 | Feb 2024 flood upper, lower · Flood, final five days upper · Nov–Dec 2026 upper, lower, gradient · Jan 2025 upper, lower, gradient · Jul 2025 upper, lower, gradient · Apr 2025 upper |
| Conservative remap | 16 | Jan 2025 lower · Jul 2025 lower |
| Remap plus tidal exchange | 17 | Flood, final five days upper |
| Remap plus convective adjustment | 16 | Jan 2025 lower · Jul 2025 lower |
| Deep channel mixing | 17 | Flood, final five days upper |
| Critical Richardson limit | 16 | Jan 2025 lower · Jul 2025 lower |
| Added mixing on flood tide | 16 | Jan 2025 lower · Jul 2025 lower |
| Mix before remapping | 17 | Flood, final five days upper |
| Mix just the bottom pair before remapping | 16 | Jan 2025 lower · Jul 2025 lower |

The mixed trial estimates speed on the seaward face and uses thickness before remapping. The final two trials compute exchange first using both incident faces, then remap. Restricting extra mixing to the bottom pair helped the late flood upper reading (1,327 to 1,119 µS/cm), but lower winter error rose from 14,497 to 14,557 and lower summer error rose from 7,941 to 8,601 µS/cm. Added mixing during flood tide retains the native bidirectional exchange. Water and salt changes due to each full-domain remap were below one part in ten billion. This checks the added operation, not a budget for the entire coupled network.

A separate strait model used measured conductivity at Crockett and Mallard Island. Its remapped flood error fell to 3,941 upper and 4,134 lower, with a difference error of 3,714 µS/cm. A week-long Crockett outage excluded spring from that experiment. Shorter gaps, including 17.5 hours in autumn, were interpolated for boundary forcing only. The full Bay runs above use neither local salt record. The local model closes its water and salt budgets but cannot substitute for free-running transport. The autumn observations remain provisional.

## Rotterdam

We connected the Nieuwe Maas to the Oude Maas at the mapped junction, using the Spijkenisse stage and shallow chloride record. We used the preceding tidal minimum at Brienenoordbrug as a freshwater proxy where available. October 2022 retained the previous river background because that record was missing. The side inflow uses one shallow reading over depth and falls back to the river proxy during gaps. This affects 608 of the 1,441 autumn boundary times. The branch-specific effect and forcing substitutions remain uncertain.

The reference uses the Krimpen level, a half cell at each boundary and the same station clock as the third review. The main sensitivity run combines incident-face mixing with 220 m²/s longitudinal dispersion, ten times the previous value. It was selected for further testing after examining the development periods. The unchanged 22 m²/s branch version also missed the lower reading in September 2022. Neither uses Lekhaven to initialise the profile or to drive an inlet.

After two warm-up days each window has up to 1,152 profiles. Numbers are paired RMSE in mg/L chloride at 2.5, 5 and 7 m below NAP. The difference is deep minus shallow. The last row is excluded from the 27 of 28 tally.

| Window | Profiles | Upper | Middle | Lower | Difference |
| --- | --- | --- | --- | --- | --- |
| October 2022 | 1,143 | 972 → 752 | 1,031 → 818 | 1,186 → 953 | 433 → 402 |
| Storm Pia, Dec 2023 | 1,152 | 40 → 36 | 45 → 37 | 55 → 40 | 27 → 10 |
| Nov–Dec 2026 | 1,151 | 815 → 667 | 943 → 774 | 1,229 → 918 | 554 → 478 |
| September 2022 | 1,152 | 1,781 → 1,438 | 1,820 → 1,494 | 2,069 → 1,773 | 1,294 → 639 |
| July 2025 | 1,152 | 2,414 → 1,474 | 2,537 → 1,566 | 2,740 → 1,876 | 1,301 → 1,033 |
| September 2024 holdout | 1,152 | 1,855 → 1,440 | 2,211 → 1,517 | 2,461 → 1,913 | 1,382 → 873 |
| January 2025 holdout | 1,152 | 207 → 226 | 303 → 294 | 396 → 334 | 352 → 146 |
| June 2022, incomplete | 1,025 | 1,284 → 1,097 | 1,435 → 1,169 | 1,769 → 1,448 | 1,079 → 657 |

The January holdout had complete observations. The mean upper concentration was 224 mg/L, compared with 99 modelled. In September 2022 the observed mean difference was 489 mg/L and the trial produced only 106. The change improves many paired errors while leaving the wedge too weak. Water-level error also improved at the two approximate Maassluis and Vlaardingen sections in all three original periods. During Storm Pia, those errors fell from 20.0 and 21.4 cm to 15.8 and 10.4 cm. The summed water and salt budgets, including the dock, closed within one part in a billion.

In June 2022 only 1,025 out of 1,152 profiles matched (89.0%). July 24, August 12 and September 4 starts lacked sufficient usable chloride at Hoek van Holland. Those three periods have no reported model score. The September 16 start has all 1,152 profiles. The July 2025 check used same-phase tidal neighbours for up to 49 missing inlet values per depth. The scorecard retains the unresolved whitefish test from Lake 658 unchanged.

## Reproduce the review

- The [result files](evidence/) include unsuccessful runs. The [gate results](evidence/gates.json) check paired counts, means, timings, vertical differences and budget limits. The original control and later alternatives remain separate. Trial names in the Bay table correspond in order to profile, remap, mixed, overturn, channel, critical, strain, consistent and bed. The layered solver’s flag count includes shear and density instability that activate its mixing closure. It is not the number of failed time steps.
- Use the four input archives in [inputs.json](inputs.json), extracted to the same checks-data directory. The added files contain [USGS](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous), [NOAA](https://api.tidesandcurrents.noaa.gov/api/prod/), [CDEC](https://cdec.water.ca.gov/) and [Rijkswaterstaat](https://waterinfo.rws.nl/) snapshots. The collectors are collect.py, more.py and supplement.py. New downloads may differ as provisional data change.
- Use the project Python environment, native fdmr_py and the survey dependencies from the third review. Set FDMR_EVIDENCE_ROOT to the absolute checks-data path and FDMR_RESULTS to a new absolute output folder. From this directory run python run_fourth.py. Use FDMR_JOBS to control parallel workers. The optional groups are sandy, bay, nested, rotterdam and sensitivity.
- Run python -m unittest test_checks and python verify.py. Unset FDMR_RESULTS to verify committed results. To reproduce the decision independently from a fresh run, compare its gates.json with the committed one. All three models remain research variants. The live forecast keeps its existing time series and boundaries.
