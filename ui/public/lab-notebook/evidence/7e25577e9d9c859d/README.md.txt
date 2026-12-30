# When the upstream reach does not explain a change

A station-local trigger saw the latest available discharge and its history. The upstream comparison used the same cutoff and only physically earlier measurements, with three candidate travel speeds and a one-hour freshness allowance. No downstream reading was backfilled into the triggering decision.

| Report scenario | Rule | Eligible | Distinct episodes | Upstream agreement | Discrepancies |
| --- | --- | ---: | ---: | ---: | ---: |
| Surviving updates | Abrupt | 2,719 | 0 | 0 | 0 |
| Surviving updates | Three hours | 2,719 | 11 | 0 | 11 |
| 15-minute delay | Abrupt | 131,294 | 2 | 0 | 2 |
| 15-minute delay | Three hours | 131,264 | 56 | 1 | 55 |

## What failed

At a 15-minute delay, the two abrupt discrepancies were Gridley and Vernalis. In both cases even the fastest and slowest mapped paths lacked a matching upstream shift. Both had a new update 15 minutes later. Replacing the later reading with the preceding one would have helped at Vernalis and damaged the reading-based prediction at Gridley. On the surviving clock the earlier context at Vernalis was missing.

The three-hour test raised 54 of 56 episodes at Freeport. Only one had an upstream response meeting the loose one-quarter agreement test. Reversals through zero in the preceding day identified only seven of those 54. A large tidal oscillation can remain positive when superimposed on a strong mean outflow. A sign-only classification misses those cycles.

An unsupported change is a review question. At the 55 unresolved episodes, reusing the earlier level increased the measured next-hour RMSE from 80.79 to 245.65 m³/s. It hurt at 54. With surviving write times the same change hurt at all 11 unresolved episodes, moving RMSE from 39.72 to 273.88 m³/s. No automatic substitution follows from this result.

## Reading the evidence

The 14 unique receiving stations are counted once in the total. Both routes ending at Vernalis are reported individually. The trial checks the same evidence against speeds 0.5, 1 and 2 m/s in that order. Each event lists triples for complete branch support, agreement of the net change and agreement on at least one branch. The verified count means only this conditional temporal agreement. It cannot identify a cause. The sensitivity clock and the final-write clock are scenarios, not logs of issued forecasts. No score or measured flow changed.

## Reproduction

Use the [preceding setup](../budget216_events_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AC=$V/budget216_context_20261230
export PYTHONPATH="$PWD/$AC:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AC/check_context.py"
python -B "$AC/context_flow.py" "$REF" "$OUT/context.json"
cmp "$AC/results.json" "$OUT/context.json"
~~~
