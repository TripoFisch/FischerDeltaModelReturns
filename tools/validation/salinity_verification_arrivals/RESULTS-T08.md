# Immutable initial result: captures through 08:05 UTC

The 24-hour repeat baseline now has lower MAE than all three physical branches on the supplemental common support, both overall and within western/interior panels. Initialization's small advantage in the earlier T05 cohort does not persist when later observations are included. The forecasts did not change.

| Scheduled vintage | Actual receipt UTC | Elapsed target times | Accepted observations / supplemental pairs | Original baseline pairs |
|---|---|---:|---:|---:|
| T05 reference | 05:05 | 8 | 39 | 6 |
| T06 | 06:05 | 12 | 63 | 8 |
| T07 | 07:05 | 16 | 95 | 11 |
| T08 | 08:05 | 20 | 123 | 15 |

At T08 the supplemental cohort has 52 western and 71 interior pairs. All originate between 03:15 and 07:45 UTC; target availability varies by station. Of 160 elapsed station/time opportunities, 123 are accepted. The original baseline cohort contains only 15 ANH pairs and has no western support, so its aggregate is a different comparison.

| T08 supplemental MAE, µS/cm | All, 123 pairs | Western, 52 pairs | Interior, 71 pairs |
|---|---:|---:|---:|
| Free | 319.73 | 558.10 | 145.15 |
| Once initialized | 341.74 | 590.34 | 159.66 |
| Native cadence | 319.80 | 558.28 | 145.15 |
| Persistence | 1,195.85 | 2,395.62 | 317.14 |
| Previous 24-hour repeat | 244.79 | 499.62 | 58.15 |
| Preceding 25-hour mean | 1,170.24 | 2,319.20 | 328.74 |

Initialization increases overall MAE by 22.01 µS/cm relative to free. Native cadence increases it by 0.0753 µS/cm; no improvement is established here. Free is better than persistence and the 25-hour mean, but worse than the 24-hour repeat by 74.94 µS/cm. On the original ANH-only cohort, repeat is also best at 185.80 µS/cm versus free/native 322.72 and initialized 445.07.

All 39 supplemental T05 pairs remain on the T08 common mask with unchanged accepted observations. The 84 additions comprise 17 delayed readings for already-elapsed targets and 67 newly elapsed readings, all from previously represented stations. There are no support losses or accepted-value revisions in any of the five initial comparisons. Thus each cumulative MAE change is entirely the support-expansion term in the predeclared ordered decomposition; the fixed T05 cohort's metrics remain unchanged. This does not mean the newly observed errors are unimportant: they reverse the earlier initialization ranking.

| T08 station | Supplemental pairs | Original pairs |
|---|---:|---:|
| OBI | 19 | 0 |
| MDM | 17 | 0 |
| PPT | 0 | 0 |
| PCT | 16 | 0 |
| CSE | 19 | 0 |
| EMM | 17 | 0 |
| ANH | 18 | 15 |
| JER | 17 | 0 |

PPT has no accepted observations. CSE remains Collinsville; no substitute station was used. All 198 panels per baseline version remain in each capture, including empty later leads. No daily mean meets the 48-pair station-day rule, and storms remain unclassified. There are 1,248 unelapsed forecast target times, plus the previously disclosed missing final 19 hours of the full 14-day horizon. T08 retains 81 original-baseline and 300 supplemental-baseline overlapping harm records; counts overlap across groups and leads and are not independent events.

The raw snapshots were copied read-only at 08:22:20–21 UTC. The input/source freeze preceded analysis at 08:23:36 UTC. The independent compute audits ran 08:24:27–28 UTC: three full capture audits and five pair audits passed 117,650 scalar checks, with maximum metric discrepancy 2.91×10⁻¹¹. The transient unit completed successfully using 699 ms CPU and 22.8 MB peak memory, zero swap; its wall runtime was 720 ms. Exact source/input hashes and the unit journal are retained. No browser, model accuracy beyond these supports, or broad forecast-skill claim is made.

T09–T11 remain pending under the predeclared protocol. Their later results must be added separately; this initial result and all its input/output bytes remain unchanged.
