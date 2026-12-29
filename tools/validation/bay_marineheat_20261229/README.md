# South Bay summer temperature and coastal exchange

A warm-season check changed the answer. In November and March, slow replacement with water near the local temperature cut the slough error substantially. In July it lost to the older air-anomaly method on all six supported launches. At two ocean-connected piers a replacement rate based on currents recovered most of the July loss. The same treatment hurt Alameda during the earlier tests.

**Decision.** Keep the exchange calculation as research. Preserve both the previously good controls and the new misses. There is no temperature forecast promotion.

## Fourteen-day temperature error

Each number is the square root of total squared error divided by matched water thermometer readings, in °C. Lower is better. The first two rows repeat known November 2016 and March 2017 observations. The third uses known July slough measurements. The fourth uses reserved NOAA pier readings in the same two Julys. All weather is a retrospective GEFS control, generated after those dates.

| Place and period | Readings | Hold latest | Day-one reference | Fortnight reference | Slow exchange | Inferred depth | Gate exchange | Both |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alviso, November and March | 10,699 | 2.595 | 2.160 | 2.403 | 1.282 | 1.470 | — | — |
| Piers, November and March | 10,593 | 1.357 | 1.106 | 1.622 | 0.990 | 0.849 | 0.953 | 1.099 |
| Alviso, July | 7,940 | 1.779 | 1.073 | 0.731 | 1.513 | 1.729 | — | — |
| Piers, July | 10,732 | 1.040 | 0.634 | 0.751 | 1.877 | 1.972 | 0.700 | 0.630 |

An em dash means none of the three meshes supplies a continuous wet path at the thermometer. The code falls back exactly to slow exchange or to the depth-only variant in these cells. Such fallbacks cannot validate marine transfer in the slough.

- **Alviso.** In July, the slow replacement hypothesis ran 1.224°C too warm on average. The corresponding bias of the fortnight air reference was −0.061°C. The sum of absolute errors in degree-hours above 24°C rose from 308 to 1,507. This is a thermal exposure diagnostic with an arbitrary threshold. The upstream feeder lacked enough prior measurements in both 2016 launches. Two stations × four dates gave only six usable cases.
- **San Francisco and Alameda.** The full-grid excursion rule beat slow exchange in all eight July cases. Pier RMSE fell from 2.279 to 0.509°C in San Francisco and from 1.362 to 0.849°C in Alameda. The simpler day-one control was 0.616 and 0.651°C. The excursion rule beat slow exchange in only two earlier cases out of eight. At Alameda on 15 November 2016 the extra error was 0.588°C over two weeks and 1.018°C in week two. A 0.90 m synthetic tide produced a July aggregate of 0.621°C, while in November the pooled pier error rose from 0.735 to 1.057°C. Selecting an amplitude or an exchange mechanism by season from these results would reuse the tests.
- **Effective depth.** A daily heat balance inversion recovered 21 synthetic depths within 10⁻¹² m. Applied to field diurnal amplitudes it improved the earlier pier aggregate to 0.849°C but worsened both slough windows and the July pier aggregate. Reject the amplitude as a universal signal of mixing depth. Checking phase against solar noon improved the earlier pier error again to 0.826°C, with the July test still at 1.862°C.

## What is being tested

The earlier [temperature equations](../bay_shoreheat_20261229/heat_core.py) supply ten prior controls, nine heat-budget variants and six exchange cases. The day-one control called short and the fortnight control called fortnight24 apply a quarter of a filtered air-temperature difference to water. Their baselines and starting-temperature memories differ. Slow exchange uses a two-metre slab, fixed atmospheric exchange of 30 W/m² per K, half the modelled incoming radiation above the atmosphere and a constant 100 W/m² loss. Replacement occurs over 72 hours. Outside water begins at the estimated starting temperature and relaxes toward a two-week background over 168 hours.

The [new budget](reservoir.py) adds fourteen variants. For effective depth, fit four frequencies to prior temperatures and invert the 24-hour amplitude of a linear forced heat balance. Compare a solar phase veto, inversion with reduced or increased radiation, and survey depth. For marine exchange the [rotating tide calculation](paths.py) finds the cheapest route from a fixed Golden Gate section to each pier. Divide each edge length by the positive half-cycle excursion along that edge. Sum along the path and use exp(−cost) as the replacement fraction per half period expressed as a continuous rate. Across a full-grid 0.60 m nominal tide this produces a 3.31 km path of cost 0.346 at San Francisco and 19.48 km of cost 1.873 at Alameda. This idealised measure permits consecutive edges to reach peak flood at different times. It gives neither a measured water age nor a tracer trajectory. The source temperature remains a proxy based on local history.

## Audit trail

The [fixed comparison](core.sha256) predates the July views. It includes both scripts and plans plus prior forcing and geometry. The [earlier windows](baseline.json), [July slough](warm.json) and [reserved July piers](independent.json) retain every clock, station, primary day and candidate, with failed support, omissions and errors. A [serialization check](typed.json) corrected type fidelity in the USGS input comparison before the July scores. There is no additional fitting. All predictions remain bit-identical after withholding future water values.

The two annual pairs are short, overlapping in weather across gauges and too small for a reliable confidence interval. Later quality flags, actual station reporting lags and field calibration uncertainty can change operational availability. Water histories and target clocks, the true 2016–17 archive generation class and the protected periods are described in [the replay guide](reproduce.md). This experiment supplies no competitor ranking or claim of an issued 14-day forecast.
