# Where the Bay research stands on 29 December 2026

The clearest gain is in predicting the current at a gauge. Salt still presents the larger forecasting problem. The operating model is unchanged. The [international laboratory guide](laboratories.md) covers large physical models, flumes and field observations. The [forecast guide](forecasts-guide.md) explains the separate clocks, observation rules and earlier controls.

## How big are the gains?

These are reconstructed comparisons. Some use historically observed model inputs that would have been unknown when the forecast was issued. A station estimate predicts a measurement. A physical change must also put the right water and salt in the next channel, through the full tide. The forecast table uses root mean square error. The Dutch flume results use mean absolute distance errors. Smaller values mean closer agreement. The first two rows compare the same three methods across six starts from August to November 2026. Each gauge on one start date has equal weight within its row.

| What was checked | Unadjusted | Earlier method | New estimate | Main limitation |
| --- | ---: | ---: | ---: | --- |
| Flow at four development gauges, 24 starts | 265.82 m³/s | 117.80 | 100.31 | Six missed turns and 28 false turns. Unadjusted flow had nine missed and 24 false. |
| Flow at the other seven gauges, 37 eligible starts | 173.49 m³/s | 95.20 | 79.66 | Two weeks near Byron got worse by more than 5% against unadjusted flow. |
| Conductivity at 233 Bay station starts | 433.93 µS/cm | 431.81 with the physical change alone | 424.57 with the point estimate | Only 100 of 231 matched forecasts beat holding the last reading. |
| Hourly temperature at Robinson Riffle in 2026 | 1.454°C | — | 1.403°C | Fewer missed warm events, more false warnings. |

### Did the flow improvement generalize?

The preceding 72 hours tell us how the modeled tide differs from the observed one. The older method used the magnitude and slope of the flow wave. The new calculation shifts that wave directly, then adds one sixteenth of an estimated correction for rapid changes. Missing readings are left missing. A fallback uses valid pairs of observations when complete daily windows are unavailable. This estimate preserves the time integral of the original five-minute flow but does not solve continuity at each junction.

The four [development sites](response-rollup.csv) are Old River at Bacon Island, Middle River, Threemile Slough and the Sacramento River at Rio Vista. Over the whole fortnight the estimate beat the earlier method on all 24 starts. On the last day alone it won 19 of 24, with mean error falling from 116.46 to 101.57 m³/s.

On the [seven additional gauges](others-sites.csv), the new calculation was closer than the earlier three-day method on 36 of 37 complete starts and beat holding in all 37. [Last-day error](others-rollup.csv) fell from 96.87 to 83.29 m³/s, with 34 of 37 improvements over the earlier method. Only one start was usable near the Delta-Mendota Canal. Its gauge is near a branch and the next nearest centerline was less than a metre farther away. [The geometry record](others-locations.json) preserves the distances and projection fractions for all 11 gauges.

| Additional station | Starts | Unadjusted | Three-day method | New estimate | Missed turns / observed turns |
| --- | ---: | ---: | ---: | ---: | ---: |
| Old River near the Delta-Mendota Canal | 1 | 26.45 | 23.99 | 19.70 | 14 / 67 |
| San Joaquin River at Jersey Point | 6 | 767.95 | 370.37 | 296.79 | 0 / 323 |
| Old River near Byron | 6 | 57.93 | 55.42 | 54.53 | 37 / 222 |
| Grant Line Canal near Tracy | 6 | 38.42 | 33.56 | 31.92 | 210 / 515 |
| Dutch Slough | 6 | 59.08 | 30.66 | 22.58 | 0 / 312 |
| Sacramento River below Walnut Grove Bridge | 6 | 75.99 | 50.43 | 44.83 | 57 / 268 |
| Sacramento River below Georgiana Slough | 6 | 66.10 | 42.60 | 37.31 | 34 / 318 |

All three error columns are site means in m³/s. [Event counts](others-events-sites.csv) use the same flow sign and match a turn in the same direction within 90 minutes, once, without crossing a gap. Dutch Slough had two false turns despite missing none. Across all seven stations, missed turns fell from 364 to 352 and false turns from 81 to 64 relative to the unadjusted simulation. The earlier three-day method missed 343 turns and predicted 77 false ones. On the 2,025 observed turns the new calculation missed nine more than the earlier one and generated 13 fewer false ones. A [15-minute shift in timestamp](../../../docs/lab-notebook/entries/river-mouth-faults-20261229.json) can erase some local gains.

### Why Grant Line deserves a physical investigation

The 37 brief pulses in its measurements contributed about 0.069% of the sampled absolute water volume. Only 53 of 210 missed turns touched a complete pulse lasting 30 minutes or less. Requiring four consecutive readings on the new side of zero still left 99 missed turns and 31 false turns. We kept the [unaltered event scores](pulse-turns.csv). No sensor failure was inferred from a reversal alone.

The forecast indicated negative flow when measured flow was positive for about 23.7 million m³ of estimated reverse transport. The opposite mismatch involved about 4.5 million m³ of measured reverse transport. These sums use the available quarter-hour samples and the gauge sign convention. They measure disagreement about flow direction. They cannot close a canal water budget. [Short intervals and integrated volumes](pulse-water.csv) and [the missing-event ledger](pulse-missed.csv) support a direct check against pump and diversion logs, local storage and rating changes. Fixed solar-time and faster lunar pulses failed to explain this reliably. Look at the documented operation before adding a clock or changing the channel.

### Are we beating DSM2 on salt?

On three shared dates, October 3, October 18 and November 2, the hydraulic calculation averaged 850.73 µS/cm against 859.41 for DSM2 QUAL. The 15 wins averaged 13.74 µS/cm less error and the six losses averaged 3.97 µS/cm more. Both models had large errors at Port Chicago, where DSM2 won all three comparisons. A win by a few units at a station with thousands of units of error still leaves the river poorly represented.

| Station | Hydraulic error | DSM2 error | Sturgeon wins out of three |
| --- | ---: | ---: | ---: |
| Antioch | 1,188.74 | 1,195.62 | 2 |
| Bacon Island | 103.90 | 126.54 | 3 |
| Collinsville | 1,302.77 | 1,305.87 | 2 |
| Jersey Point | 365.01 | 392.64 | 3 |
| Middle River | 55.21 | 60.16 | 3 |
| Port Chicago | 2,885.00 | 2,878.36 | 0 |
| Prisoners Point | 54.49 | 56.66 | 2 |

Each row gives the mean of the three matched conductivity errors in µS/cm. The [matched pairs](guarded-pairs.csv) use trial `ideal`, band `whole` and method `hydraulic`.

Using local measurements available before each start to adjust the predicted gauge reading (`ramp`) lowered the mean to 828.30 µS/cm. It won 21 of 21 for the whole period, 20 of 21 over five days and 18 of 21 in week two. Only 19 of the 21 full-period advantages exceeded 1%. Removing a day of initial observations left 19 wins in a separate test. The [decision record](../../../docs/lab-notebook/entries/river-mouth-balance-20261229.json) keeps the operating model unchanged. These dates and historical inputs cannot establish an advantage in forecasts issued in real time.

At the end of the forecast the broader comparison against holding the last reading remains a priority. Across the full duration the new estimate improved on the control in 216 of 233 cases but beat holding in only 100 of 231, up from 96. Day-14 conductivity error fell from 434.73 to 430.24 µS/cm without changing the count of 113 wins among 218 paired records. A station-only estimate beat holding on [92 of 123 different historical starts](../../../docs/lab-notebook/entries/gauge-water-confirm-20261229.json). Its information and dates differ. We cannot transfer that score to the river solver.

[Tom Paine Slough](../../../docs/lab-notebook/entries/montezuma-terminal-check-20261229.json) supplied one localized physical candidate. Accounting for some water already next to the intake reduced the five-period mean from 472 to 424 µS/cm at the registered position and from 573 to 490 at the surveyed platform. Shorter time steps reproduced the gains. A 0.5% measurement-scale perturbation changed one small result at the registered point. The change had no effect on the DSM2 comparison sites.

### What did the actual shorelines tell us?

At [Sherman Lake](../../../docs/lab-notebook/entries/sherman-habitat-20261229.json), two August satellite scenes showed continuous water along both eastern branches. The western route on channel 301 crossed vegetated marsh. Only 18.38% of its valid centerline samples had a positive water index on both days. Two aerial views show three openings where the network represents two. Water hidden under vegetation can still move. A third opening might already be represented in the combined flow. Measure the wetted cross sections and how long the marsh stores water before changing either connection.

At [Discovery Bay](../../../docs/lab-notebook/entries/montezuma-discovery-coupled-20261229.json), separating two waterways reduced western tide error by about 11% across six dates. The early conductivity error at Victoria Island increased by more than 5% on November 2. We kept the original connections. At [Decker Island](../../../docs/lab-notebook/entries/decker-mouth-20261229.json), different ways of dividing the water at the mouth shifted the inferred position by roughly 235 m. That prediction test is still pending.

### What did the physical models change?

The [Sausalito barrier measurements](sausalito.md) tell us how far a real disturbance propagated in a historical model. The [Delft results](departure-summary.csv) show why checking only the farthest salt reach is risky. At 250 m spacing, following the momentum carried by a moving layer reduced the error in retreat from 3.60 to 2.76 km at prototype scale and improved the tidal swing in 29 of 32 cases. It raised error in maximum reach from 1.94 to 3.33 km across all 35 configurations. Halving the time step on nine cases preserved the problem. Varying near-bed turbulence, distributing mixing through the depth and preserving sharper velocity profiles did not pass both endpoint tests. No tank coefficient was installed in the Bay.

A separate [field test across ten estuaries](../../../docs/lab-notebook/entries/delft-prismatic-balance-20261229.json) compared salt penetration in 23 cases. Allowing the spreading rate to change with the motion reduced the mean distance error from 21.65 to 9.18 km. Only 18 cases settled for both methods. For those, error fell from 17.06 to 7.89 km. The [transfer to a network](laboratories.md) made conductivity estimates worse. That is why the field result is useful for screening methods and still needs a local transport test.

### Would a fish or an angler notice the improvement?

At [Robinson Riffle](../../../docs/lab-notebook/entries/riffle-joint-combine-20261229.json), following water already in transit and the daily heating pattern reduced 2024 hourly error from 0.998 to 0.933°C. In 2026 the day-14 hourly error fell from 1.708 to 1.674°C. In [the warm-event test](../../../docs/lab-notebook/entries/riffle-joint-hours-20261229.json), 2026 misses fell from 124 to 106, while false calls rose from 125 to 157. The intended 80% interval covered just [61.5% of day-14 daily averages](../../../docs/lab-notebook/entries/riffle-joint-uncertainty-20261229.json). These are temperature checks. They do not establish a prediction of fish location, survival or catch.

## What should be tested next?

1. Compare signed flow and integrated volume with actual operating records at Grant Line. Audit salt supply, sensor depth and reference times at Port Chicago, where the two hydraulic reconstructions share a large miss. Keep the Byron weeks and the timestamp perturbations as explicit failure tests.
2. Collect new forecast starts with the precise input arrival times preserved. Evaluate the hydraulic solution and sensor estimate separately, including sites where no local history is used. Compare competitors on the common duration and show the remaining days against observations.
3. Check both advances and retreats of salt using the local transport candidate, then evaluate warm exposure, the duration of adverse conditions and uncertainty on disjoint dates. Preserve the original counts of misses and false alarms.

## Reproduction

Use the [forecast setup](forecasts-guide.md), the earlier [hydraulic inputs](reproduce.md) and the [physical flume instructions](tidal-mechanisms.md). Launch with the original study directory, SCR and RESEARCH set, the archived hybrid module available and one numerical thread per worker. The script creates two fresh directories under the research build directory. It expects verified public discharge snapshots, upstream 2026 water and geometry, six cached histories, the thesis PDF, prescribed flume water, the earlier library and the study code. Restore these before beginning. The notebook includes the computation and result tables. The original source archives remain separate.

```sh
python -B replicate_forecasts.py prepare
python -B replicate_forecasts.py flow
python -B replicate_forecasts.py flume
```

The flow chain generates the prediction hashes before scoring. The flume chain builds separate kernels in scratch. In [the flume table](departure-summary.csv), arm 6 is the earlier density-sensitive calculation, 10 transports layer momentum, 11 and 12 isolate horizontal and vertical displacement and 13 reverses displacement on the coarse mesh. Arms 20–23 vary the mixing profile or stress. Arms 24–27 apply those choices with displacement. Arm 28 uses limited cubic interpolation. The [time and grid sensitivity](departure-sensitivity.csv) covers nine witnesses only. Exact replay checks against the saved tables are a test of repeatability. They do not turn earlier dates into independent tests.

The offline rerun matched all 92 [river outputs](replicated-flow.json) and all 12 [flume outputs](replicated-flume.json) by SHA-256. This check started from frozen station inputs, simulated water and earlier reference files in new directories. It repeated the forecast estimates, their scoring and the selected flume calculations. It did not regenerate the entire hydraulic archive or repeat every experiment on this page. See the [replay record](../../../docs/lab-notebook/entries/river-mouth-replication-20261229.json).
