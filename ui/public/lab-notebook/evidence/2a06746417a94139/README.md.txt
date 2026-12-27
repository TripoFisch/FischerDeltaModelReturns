# Sturgeon · Salt transport and storm tides · 25 December 2026

Restoring the Hartel Canal and two storm barriers reduced Rotterdam’s chloride errors. Benicia’s false second rise shrank, but so did the main one. Waves raised both Raritan Bay crests by nearly the same amount. All three stay amber.

## Decisions

| Scorecard row | Result | Decision |
| --- | --- | --- |
| Amber · Rotterdam | Deep chloride error fell 3.3% over 17 periods. Peak timing error rose 5.4 minutes. | Keep the previous replay. |
| Amber · Benicia | Final six-hour error fell 51%. Deep error across 19 periods rose 16%. | Keep the previous replay. |
| Amber · Hurricane Sandy | With directional waves, South Amboy peaked 22 cm above Keansburg. It should peak 12 cm below. | Keep the current storm model. |

The [protocol](protocol.md) fixed the tests before simulation. All 36 salt controls matched the [previous review](../eleventh/README.md) exactly. We reran the two detailed trials for all 36 periods and checked their full traces. The experiments include 265 Rotterdam and 121 Benicia period runs plus 12 storm scenarios. No development trial met every check. The four reserved windows remain unopened. The scorecard stays at 18 green, 8 amber and 0 red. Live forecasts are unchanged.

Errors are root mean square errors (RMSE) unless labeled mean absolute error (MAE). Pooled scores give each paired reading equal weight. The five-day flood subset counts only once. The [methods](methods.md) describe data sources, assumptions and the limits of each comparison.

## Rotterdam · Water and salt through the Oude Maas

The replay omitted a second marine route in the regional network. We connected 20.48 km of the [Hartel Canal](https://open.rijkswaterstaat.nl/open-overheid/onderzoeksrapporten/%40159744/macrofauna-hartelkanaal-veranderingen/) to the Oude Maas and represented the Maeslant and Hartel barrier operations during Storm Pia. We also tested stronger exchange near slack in the bottom layer. The previous model sent too much salt inland during the closure. The revised model then missed a smaller salt pulse.

| Lekhaven deep chloride | Previous | Trial |
| --- | --- | --- |
| Peak MAE · 217 tides | 1,119 mg/L | 1,085 mg/L |
| Mean peak against 2,395 measured | 1,303 mg/L | 1,331 mg/L |
| September 2014 peak MAE | 1,456 mg/L | 1,451 mg/L |
| May 2025 peak MAE | 2,318 mg/L | 2,170 mg/L |
| Timing MAE | 113.2 min | 118.6 min |
| Upper, middle and deep RMSE | 568, 655 and 749 mg/L | 558, 647 and 724 mg/L |
| Lower minus upper RMSE | 506 mg/L | 504 mg/L |

The trial beat the original in 68 of 68 comparisons and the previous replay in 42. Timing was the one failed check. During [Storm Pia](https://waterberichtgeving.rws.nl/data/579-25-sr101_stormvloedrapport_pia_met_bijlagen.pdf#page=26), deep error fell from 44.0 to 29.3 mg/L but timing MAE rose from 155 to 252 minutes. Across the other 204 peaks, timing improved slightly. Comparing only the barrier change within the revised model, the closure reduced the simulated peak on one tide from 562 to 55 mg/L against 92 observed. The next tide reached 146 mg/L at the gauge and only 54 mg/L in the trial.

The independent water levels improved from 5.19 to 4.80 cm at Botlek and 5.38 to 4.96 cm at Vlaardingen. Harmsenbrug error was 9.72 cm over 16 available periods. No continuous direct flow series at the fork was available for these checks. In May the trial carried a net 251 m³/s of water away from Spijkenisse and a net chloride equivalent of 578 kg/s toward it. In September 2014 water and salt both moved away. These are modeled eight-day averages through the section between the canal and the upstream boundary.

Next, check measured currents and chloride on both sides of the barriers during reopening. The model still underestimated 196 of 217 peaks. None of ten complete trials passed. A further 29 were screened on subsets. Lake 658 whitefish recovery remains a separate question.

## Benicia · The second rise on 14 February 2024

During the measured flush, deep flow in the replay turned inland under a surface current that was still running out. We let two sections at the western entrance to Carquinez Strait adjust their layer thickness during inward flow. The trial also kept mixing active when the middle layer was still flowing seaward. It put the primary peak at the correct time, but lost too much salt from that peak.

| Deep conductivity | Previous | Trial |
| --- | --- | --- |
| Peak against 10,500 µS/cm observed | 6,796 | 5,532 |
| Peak time UTC against 15:00 observed | 15:15 | 15:00 |
| 18:00 through 23:45 UTC · RMSE | 3,098 | 1,506 |
| 23:45 against 313 observed | 6,669 | 2,720 |
| Last five days · RMSE | 1,670 | 1,392 |
| Ebb and flood tide · RMSE | 2,060 and 1,408 | 1,434 and 1,368 |
| All 19 periods · 25,416 deep readings | 7,320 | 8,468 |

The trial won 59 of 60 original comparisons but only 8 of 60 against the previous replay. The remaining original loss was at the upper sensor in February 2026. The middle-layer change alone reduced pooled deep error to 7,047 µS/cm but moved the daily maximum to 23:45, leaving the false rebound. None of three complete trials passed. Another 45 were screened on the flood. Next, compare the modeled lower-layer current reversal with independent velocity profiles before changing exchange rates again.

## Raritan Bay · Separating surge and wave setup

We ran each wave-free and wave-driven pair with the same offshore water level. Adding waves on the 233 m grid raised the Keansburg crest 27.2 cm and South Amboy 25.3 cm. That changes their difference by only 1.9 cm. A separate run used [NOAA directional spectra](https://www.ndbc.noaa.gov/faq/measdes.shtml) to represent waves arriving from either side of the mean direction.

| Hurricane Sandy · NAVD 88 | Keansburg | South Amboy | South Amboy minus Keansburg |
| --- | --- | --- | --- |
| Published USGS peaks | 4.206 m | 4.087 m | −11.9 cm |
| Wave-free · 233 m | 3.858 m | 4.091 m | +23.3 cm |
| Same offshore level plus waves · 233 m | 4.130 m | 4.344 m | +21.4 cm |
| Two further Hook corrections · 233 m | 3.807 m | 4.051 m | +24.4 cm |
| Directional waves · 233 m | 3.888 m | 4.110 m | +22.2 cm |
| Directional waves · 372 m | 3.870 m | 4.105 m | +23.5 cm |

The table compares separate maxima. Correcting only at Sandy Hook reduced its error from 17.7 to 3.3 cm but left Keansburg 40 cm low. Sandy Hook failed before the crest, so this measures fit to a reconstructed boundary. Neither interior gauge supplied the correction. Directional waves left Keansburg 12 minutes early and South Amboy 12 minutes late on the finer grid. Neither resolution reproduced the observed order. Relative volume imbalance stayed below one part in a trillion.

Keansburg lacks 220 of 421 digital readings. The [published peak](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) remains usable. We excluded estimates from the plot. The directional trial was 24 minutes early in December 2022 and 14.5 cm high in January 2024. The two extra boundary corrections missed timing in both events. The next useful test is a finer shoreline grid around the Keansburg instrument, 896 m from the current fine-grid probe, with local water-level observations.

## Reproduction

- Run `python verify12.py` in this directory with assertions enabled to reproduce the [decisions](evidence/decisions.json) using the standard library. This checks the paired traces, scores, budgets and promotion criteria.
- To rerun simulations use the previous environment and the archives listed in [inputs.json](inputs.json). Set FDMR_EVIDENCE_ROOT to the absolute checks-data directory and FDMR_RESULTS to a fresh absolute output directory. Input collection is separate.
- Run `python run_twelfth.py` to replay the manifest. Append `bay`, `nl` or `sandy` to select a region. FDMR_JOBS controls concurrency. Run `python run_twelfth.py test` against the archive for the physics and scoring checks.
- Run `python run_twelfth.py preferred rotterdam may25nl` or `python run_twelfth.py preferred benicia flood` in a fresh results directory to reproduce the retained historical methods.
