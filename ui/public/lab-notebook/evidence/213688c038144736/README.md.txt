# What high optical readings tell us about the Delta

Start with [event classification](protocol.md), [paired missingness](availability.md) and [temperature](thermal.md). At Highway 4 on Old River, the 19 November comparison contains 70 unusually high optical quarters. Flow was unavailable at 44 of them. Temperature was present at every one. The earlier November comparison has 159 high quarters, all paired with discharge. This is evidence of a very specific timing problem in a single window. It does not prove a faulty instrument. Turner and Rio Vista have much greater shares of their squared errors in isolated or very short events. The main scores retain them.

Each label is relative to the station's own window. Four consecutive high quarters count as a sustained episode and imply 45 minutes between the first and last readings. The exposure proxy uses a 15-minute interval per reading. Short highs at a gap or at a boundary can have unknown duration. A timing displacement is a diagnostic comparison only. Neither a high label nor the measured flow is sent into a forecast. The historical archive, the earlier issue collection and the frozen backfill are separate vintages. Later stored receipt times cannot establish that no earlier versions had arrived. No official forecast skill is inferred.

## Offline reproduction

Follow the [original water and sediment instructions](../ssc216_memory_20261230/README.md) including the replay step for the trusted MODEL directory. Use the matching CDEC retrieval directory OBS, the issue bundle database ARCHIVE and verification snapshot REF. This study also uses the previously open CDEC histories in OBS for 19 August, 3 and 18 September and 3 October 2026, verified against the recorded [source digests](../delta_mud_clock_20261230/report.json). The other three open clocks begin 18 October, 2 November and 19 November. Nothing is loaded from the network. Keep a separate new output directory OUT. Run from the checkout with the original Python environment, one thread and the project's usual import paths.

~~~sh
V=tools/validation
ORIV=$V/ssc216_old_river_20261230
export PYTHONPATH="$ORIV:$V/ssc216_signal_20261230:$V/ssc216_memory_20261230:$V/delta_ssc_field_20261230:$V/delta_ssc_checks_20261230:$V/delta_holland_mud_20261230:$V/delta_mud_age_20261230:$V/delta_mud_clock_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m pytest -p no:cacheprovider -q "$ORIV"/check_*.py
python -B "$ORIV/river_events.py" "$OBS" "$MODEL" "$OUT/results.json"
python -B "$ORIV/availability.py" "$OBS" "$ARCHIVE" "$REF" "$OUT/availability.json"
python -B "$ORIV/ambient.py" "$OBS" "$REF" "$OUT/thermal.json"
for key in results availability thermal
do
  cmp "$OUT/$key.json" "$ORIV/$key.json"
done
~~~

The matched model comparison uses five sites at the last three starts. Turbidity conversion gives an estimate in mg/L. It is not a direct measurement of mass, sensor accuracy or flux. Temperature is an additional field indicator for the three sites with FNU instruments. No other water quality variable is used for the event comparisons. There are no new station readings from protected periods.
