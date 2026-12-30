# Can a different optical scale reverse the comparison?

The same instrument can supply a last reading and the later observations used to score that last reading. If a gauge is reading systematically high or low, changing only one side of this comparison is misleading. The [registered test](protocol.md) varies both sides together while keeping the channel estimate fixed.

For optical reading y, held reading h and modeled concentration z, the scenario gives a measured equivalent k y and a held estimate k h. The difference of mean squared errors is the mean of

    (z − k y)² − k² (h − y)².

The extrema on a finite interval are its endpoints and any internal stationary value. For mean absolute errors the analogous function is linear between breakpoints z divided by y. We sort the breakpoints, sum both parts with prefix totals and verify every reported extremum by direct calculation. The first version expected only positive readings. A retained zero at Turner Cut on the 2 November run triggered the guard. A zero produces a constant model error and has no finite breakpoint. The corrected calculation retains that quarter. A synthetic example checks this case.

Each comparison covers a single site and run. Negative differences favor the model. A win requires both error measures to agree in direction over the entire range. For the stable result, that same winner must also hold at the actual scale, both individual weeks and after omitting only the largest reading. This is a deliberately demanding test of sensitivity. It cannot separate optical error from point sampling, grain properties or inadequate model resolution. The measurements are never corrected or removed from the main score.

## Offline reproduction

Use the Python environment and paths from the [laboratory checks](../ssc216_grain_evidence_20261230/README.md) and the [gauge comparison](../ssc216_old_river_20261230/README.md). MODEL is the original control directory in the [replay guide](../ssc216_memory_20261230/README.md), OBS the frozen optical archive and OUT a new empty directory. The code only reads the original three runs and does not contact any service.

~~~sh
RANGE=$V/ssc216_measurement_bounds_20261230
export PYTHONPATH="$RANGE:$GA:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$RANGE"/check_*.py
python -B "$RANGE/ratio_bounds.py" "$OBS" "$MODEL" "$OUT/bounds.json"
cmp "$RANGE/results.json" "$OUT/bounds.json"
~~~

The numerical comparison retained 17,745 valid optical quarters, with 17,128 matched to a prior reading in 13 station-periods. There were no valid future Old River readings for the first start and no suitable prior reading for the 617 observations on the next start. The earlier bottle ratios describe historical uncertainty in a gauge conversion. A scenario with a single scale for the whole period cannot represent all possible errors.
