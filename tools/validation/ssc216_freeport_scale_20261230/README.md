# How wide should an agreement band be?

The [original comparison](../ssc216_freeport_spread_20261230/README.md) saw the distribution of triplet ranges before this chronological experiment. Only the first half determines each factor. The second half is a check against fitting the factor to the same dates. Both halves come from an explored archive. Laboratory delay would have prevented using these factors live during much of this period.

An agreement band for a single field reading asks whether both other samples drawn within five minutes fall within the band. The first reading sets its center and scale. Compare the larger distance to the other two readings with the estimated radius. The score charges twice the radius plus twenty times any overshoot. Smaller values favor narrow bands while penalizing misses. A 90% design target under identical conditions does not guarantee 90% coverage in a changing river.

The square-root scale showed promise but the higher-concentration group contained only nine dates under the prescribed split, below the required ten. A different or additional dataset is needed. Sample variability here includes the water, collection method and lab. Assigning it as a floor on forecast errors at other locations or on optical readings would be unjustified.

## Reproduction

Follow the [field study](../ssc216_freeport_spread_20261230/README.md) with the same WEB, OUT and import paths and fresh output files.

~~~sh
G=tools/validation/ssc216_freeport_scale_20261230
export PYTHONPATH="$PWD/tools/validation/ssc216_freeport_spread_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$G/check_scales.py"
python -B "$G/spread_score.py" "$WEB" "$OUT/scales.json"
cmp "$OUT/scales.json" "$G/scales.json"
~~~
