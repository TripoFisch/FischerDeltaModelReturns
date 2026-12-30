# A jump near a tide reversal needs context

The initial decision uses only the current batch and previously available measurements. Alerts have no effect on any published or raw result. Separate retrospective labels ask whether the next update lay within a quarter of the jump of either the preceding level or the candidate level. Neither answer establishes a faulty sensor.

## Recorded receipt clock

There were 5,409 new latest measurements, including 5,408 with sufficient prior context. No numerical rule alerted on those supported updates. The exceptional Vernalis reading occupied the only context gap. A separate history warning identified that gap without pretending that an earlier substitute had been available. A surviving update clock cannot stand in for lost earlier write times. No contemporaneous coverage was recovered for the separate bypass input group.

## Uniform 15-minute delay sensitivity

| Rule | Other USGS | CDEC | Bypass | Vernalis |
| --- | ---: | ---: | ---: | ---: |
| Change relative to previous | 14 | 0 | 0 | 1 |
| Change relative to recent levels | 0 | 0 | 0 | 1 |
| Change relative to recent movement | 1 | 1 | 0 | 2 |

The simple ratio alerted fourteen times at Freeport. None returned close to the earlier reading by the next update. Blindly substituting the prior value would have raised one-hour RMSE over those cases from 70.25 to 82.83 m³/s. The movement rule caught the rise at Vernalis and also the following return. Substituting the previous value on that return would undo the benefit. It also signaled a change at Gridley where substitution increased the next-hour error from 0.127 to 28.515 m³/s and a Tuolumne change where it rose from 1.560 to 6.297.

The recent-level rule raised one alert among 9,368 supported Vernalis updates and none on other rivers. Only under the simulated delay would an immediately available earlier reading have cut next-day error at that alert from 535.177 to 0.303 m³/s. The next reading arrived 15 minutes later under that assumption. No independent fault was identified in the other basins. This is evidence for an advisory only.

## Reading the results

Every rolling reference score remains in results.json. The one-hour or 24-hour window must fit completely within each open panel and contain the required measured targets. Overlapping windows count repeated references intentionally. The all field stores raw counts, squared error sums, RMSE and absolute errors. The no_context field isolates cases where a numerical warning may be unsafe. The prior alternative in a triggered row uses the same targets as its raw counterpart. Measurement rates are m³/s and wait times are total seconds for all confirmed events. They are separate from the [seven-start control](../budget216_inlets_20261230/README.md).

## Reproduction

Use the [preceding setup](../budget216_admission_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AF=$V/budget216_flags_20261230
export PYTHONPATH="$PWD/$AF:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AF/check_warning.py"
python -B "$AF/warnings_eval.py" "$REF" "$OUT/flags.json"
cmp "$AF/results.json" "$OUT/flags.json"
~~~
