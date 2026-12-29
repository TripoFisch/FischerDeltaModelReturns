# Two ways to measure flushing

Use the environments in western-replay.md and flow-stations.md. After rebuilding the original blind predictions, pre-issue samples, source archives and unchanged currents, keep the phases separate.

```sh
python -B fresh.py $CASES
python -B fresh.py
python -B fresh_stats.py
python -B washout.py $CASES
python -B wash_stats.py
```

The prior seven days use the simulated point and quarter-hour E record, with no records after issue. The scoring window uses archived screened observations and the standard guarded launch. Compare only paired times in complete 25-hour blocks with at least 80 quarter hours. Anchor blocks outward in each direction from launch. Rolling comparisons also use 100 slots. Keep the full 25 hours within each phase for the rolling flow mean. Endpoint velocities are represented by model discharge sampled from the centers of five-minute steps. Interpolate each side separately, using only water from the same phase. Last measurements can use the last available step.

* Signs follow the registered USGS comparison and the directed start to end nodes in the endpoints files. Positive and negative peaks are directional magnitudes, with separate mean-removed tests. The lateral connection at Threemile is especially important to keep distinct from a section of the Sacramento. A matched reversal is the closest same-direction crossing within three hours, with linear interpolation. Multiple crossings can match the same model crossing. Delays are in minutes. All other flow errors use m³/s.
* The sign of the conductivity residual is model minus instrument, in µS/cm. The phase difference subtracts its mean during negative flow from its mean during positive flow. Require ten samples in each direction. For each sensor/channel pair, distinguish correlation between launch means, within-launch deviations pooled across starts, and the number of negative correlations among the six launches. The low and high results repeat the centered association while leaving out one start. Serial dependence and repeated geometry preclude counting windows as independent evidence.
* Track the initial water by eight source channels and the rest. Each five-minute passive transfer also assigns any unrepresented inflow to its arrival day. This includes unresolved exchanges with external nodes, pools and stored-volume roundoff. Track the original pre-correction concentration in parallel as a conservative surrogate tracer. Use fresh entering water for that tracer. Constant-one and unreplenished labels, initial and final volumes, every addition, and every exit are checked separately. All gauges use the registered cell for that sensor. The standard forecast has additional physics and a different analysis. The difference from a passive tracer with zero concentration on inflow cannot identify the source concentration. The at_source column divides a residual by entering fraction only above ten percent for a magnitude diagnostic.
* First half means the first crossing below or at half. Water can return after that and a blank means censored. Day means for wash-ages use the measurement clock with at least 24 readings. The final launch ends at hour 332.

The earlier 1, 3, 7 and 14 day backward attribution uses all modeled sample times in the station day. A missing measurement therefore can change a matched mean slightly. Compare fractions with mud-origin-origin-mean.csv.

