# What actually happened near the other warnings?

The alert list from the [one-sided screen](../budget216_flags_20261230/README.md) was reproduced on the uniform 15-minute reporting scenario. After freezing those decisions, later readings and nearby gauges were examined. They could not have been used in the original alerts. All times are UTC.

## Gridley

On November 12 at 20:45 the observed discharge fell 28.600 m³/s. The one-hour, six-hour and daily medians shifted by −28.54, −28.60 and −28.74 m³/s. The following day varied by just 0.227 m³/s. The readings were not exactly constant. At each nominal speed, three-hour Thermalito changes near the expected release time were below 0.03 m³/s in magnitude. At Boyd's Landing, neither the three-hour nor daily change reproduced the drop. Accounting for arrival time from Marysville showed no matching change in the separate Yuba branch either.

The [earlier corroboration check](../../../docs/lab-notebook/entries/feather-corroboration-20261227.json) and [water-level comparison](../../../docs/lab-notebook/entries/gridley-stage-check-20261227.json) already identified a November Gridley discrepancy. This is a check of how that type of discrepancy appears in the alert system. It cannot establish a separate sensor failure. The possibility of a local withdrawal, return, calibration change or pressure-level problem remains unresolved.

## Tuolumne and the tidal sites

At the station below La Grange Dam the October 1 19:45 jump of 6.230 m³/s had a 6-hour shift of 4.616. The full 24-hour comparison was unavailable near the panel end. Only the fastest nominal travel time to Modesto had support at the expected arrival and showed a small decrease. No matched change was demonstrated.

Thirteen of the fourteen Freeport ratio alerts had measured flow of both signs and a reversal within two hours. Twelve had a change in the same direction 99 quarters earlier and twelve also at 100 quarters. This supports a tidal explanation for many alerts. A previous-day test does not confirm the cause of every signal. The two Vernalis movements, November 25 at 20:45 and 21:00, were equal and opposite. The corresponding six-hour and 24-hour median changes were zero.

The signed local and neighboring median shifts, travel assumptions, absent support and repeated-value counts are in results.json. Before and after support is the number of measured samples, and time displacements are hours. Distances use the same [registered geometry](../budget216_sources_20261230/README.md).

## Reproduction

Use the [preceding setup](../budget216_flags_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
AW=$V/budget216_events_20261230
export PYTHONPATH="$PWD/$AW:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$AW/check_events.py"
python -B "$AW/event_check.py" "$REF" "$OUT/events.json"
cmp "$AW/results.json" "$OUT/events.json"
~~~
