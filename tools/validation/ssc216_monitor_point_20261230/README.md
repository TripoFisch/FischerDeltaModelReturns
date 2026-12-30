# Comparing point samples and the full channel

The [registered sampling study](protocol.md) holds all forecasts fixed. It compares an existing channel volume mean with the solver's actual sample at a reported distance in feet. One cell toward or away from the modeled start is a direction in the channel file. It need not be upstream in reversing water. Unscaled line lengths and independently projected locations are location sensitivities. The tests did not edit a single position in the model.

The envelope of every cell at each timestamp answers whether another position could physically recover a missed optical reading in this one-dimensional field. It is an upper bound on interpolation at that moment. It cannot be used as a prediction. All 229 high Old River readings exceeded even that bound under the original optical conversion. Different conversion factors, actual cross-stream structure and instrument effects remain open questions.

## Offline reproduction

Use the [event paths](../ssc216_old_river_20261230/README.md), W with the three original trusted water cases, and the earlier checked [coordinate report](../ssc216_monitor_bank_20261230/results.json). Choose an empty private POINT_RUN. The reader checks the original complete channel fingerprint and samples all sensor positions and cell centers in the same solve. Point samples must agree with independent interpolation. The station comparison reuses the matched scoring routine. Its second control column, zero, is a reference alias as specified in the report. No second transport experiment was run for that column.

~~~sh
PT=$V/ssc216_monitor_point_20261230
export PYTHONPATH="$PT:$V/ssc216_wake_bed_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$PT"/check_*.py
for d in 10-18 11-02 11-19
do
  python -B "$PT/read_points.py" "$W" "$POINT_RUN" "$d"
done
python -B "$PT/point_check.py" "$OBS" "$POINT_RUN" "$OUT/sampling.json"
cmp "$PT/results.json" "$OUT/sampling.json"
~~~

All observations are retrospective optical equivalents. Forecast water can include later historical revisions. No test establishes an actual issued performance change.
