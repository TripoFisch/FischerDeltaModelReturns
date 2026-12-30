# Looking from mass concentration to turbidity

The [field test](protocol.md) starts with the reported physical concentration of a bottle, then asks what number the instrument actually displayed at collection. It is an unusually favorable test. The unknown concentration has already been measured. An algebraic inverse of the ordinary optical conversion is used as the reference. A ratio fitted with earlier samples cannot become an operational calibration from this historical test alone.

Readings are in FNU at Holland Cut, Old River and Turner Cut, and NTU at Mallard Island and Rio Vista. Each site has separate scores. The weighted monotone fit merges equal laboratory concentrations and pools adjacent blocks whose fitted values would otherwise fall. The robust slope uses the median of all finite slopes between different log concentrations. Neither curve extrapolates beyond its training data. Where the fit cannot be used, the ordinary inverse remains in the full score.

The [channel replay](replay.md) asks the harder question of how well the existing modeled concentrations reproduce actual optical readings. It tests historical scaling in the observation operator only. Holding uses the same unadjusted instrument as the target. Repeated seasonal observations differ from measurements made through different parts of a channel or at a surface optical station. The original conversion from optical units to an estimate in mg/L is compared in parallel. It cannot be interpreted as the error against actual bottles during the replay.

Holland's ratio adjustment had large historical gains. At Turner the same approach hurt when later laboratory concentrations were given. In the model comparison most simulated Turner Cut concentrations also fall outside the range of earlier direct samples. A better optical measurement model alone would leave a large question about the sediment physics.

## Offline reproduction

Use the same local Python and station paths as the [interval study](../ssc216_bottle_intervals_20261230/README.md) and the [scale bounds](../ssc216_measurement_bounds_20261230/README.md). The field check needs the pinned table in the repository. The second study needs the three historical control simulations in MODEL and the frozen optical records in OBS. Use an empty private OUT directory.

~~~sh
DET=$V/ssc216_detector_20261230
export PYTHONPATH="$DET:$GP:$GA:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$DET"/check_*.py
python -B "$DET/detector.py" "$OUT/readings.json"
python -B "$DET/optical_cases.py" "$OBS" "$MODEL" "$OUT/optical.json"
cmp "$DET/results.json" "$OUT/readings.json"
cmp "$DET/replay.json" "$OUT/optical.json"
~~~

The initial optical replay stopped on an empty Old River array. A control now checks a station with no valid history or future readings, which remains explicitly unsupported. No value is imputed. Held observations from the historical sample study were available to earlier research. There is no new blind confirmation or live prediction here.
