# Where the Bacon Island error starts

December 28, 2026 UTC. [Registered plan](holland-bacon-gradient-plan.md) · [Input hashes](gradient-inputs.json) · [All four time offsets and last-reading comparisons](gradient.json)

Three of the four historical replays were already too salty at Holland Cut by more than 100 µS/cm on average. September differed. There the change between gauges accounted for more of the error. These findings held when we moved the Holland measurement 6, 12 and 24 hours earlier and rematched every pair.

## Same-time pairs

| Start | Pairs | Holland error | Observed change | Modeled change | Error in change | Bacon error | Larger source of bias |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Sep 3 | 1,338 | +10.8 | −36.2 | −12.1 | +24.0 | +34.8 | Between gauges |
| Oct 3 | 1,336 | +127.6 | −82.0 | −18.8 | +63.2 | +190.8 | Already at Holland |
| Nov 2 | 1,338 | +111.3 | −5.2 | +5.1 | +10.3 | +121.6 | Already at Holland |
| Nov 19 | 305 | +118.9 | −43.1 | +6.6 | +49.7 | +168.6 | Already at Holland |

All figures are mean conductivity differences in µS/cm. Change is Bacon minus Holland. Error is model minus measurement. Holland error plus error in change equals Bacon error before rounding. A positive error indicates too much conductivity. On both November starts the model even gave the wrong sign for the change. The table needs both instruments to report and therefore uses fewer readings than the [single-station budget](README.md).

| Start | Holland model / hold RMSE | Bacon model / hold RMSE |
| --- | ---: | ---: |
| Sep 3 | 32.8 / 53.4 | 44.6 / 41.4 |
| Oct 3 | 139.2 / 126.4 | 192.6 / 100.8 |
| Nov 2 | 118.6 / 54.3 | 123.8 / 53.2 |
| Nov 19 | 133.0 / 65.7 | 171.2 / 19.7 |

Root mean square errors use the same paired readings, in µS/cm. Holding the last reading won at Bacon on every start. The model won at Holland only in September. The first three replays used measured boundary forcing. Holland supplied initialization information. The last period has sparse readings. Lag checks reuse the same history. They establish neither a travel time nor independent forecast skill.

**Decision.** Trace both ends of Holland Cut before changing the junction. Keep the September gradient problem separate. Leave the solver unchanged.

## Reproduction

Run `python gradient.py --check` in this folder to rescore the four saved Holland series with the archived measurements. We compared every value at the ten original stations and every tracer residual with the earlier control. The largest relative tracer residual was 3.81 × 10⁻⁸ or less.

Full regeneration requires the private, read-only archives and the [earlier replay environment](../bay_fork_pressure_20261228/README.md). Keep each case in its own empty scratch directory. Run `make_fields.py PACKAGE CASE` for each start, then put the research-only grouped limiter before the project Python package and run `gradient.py --capture CASE` with this folder and the earlier scripts on the import path. Run `gradient.py` without arguments in the scratch copy to assemble results. Only replay predictions and timestamps, station offsets and budget checks go into the new NPZ files.

