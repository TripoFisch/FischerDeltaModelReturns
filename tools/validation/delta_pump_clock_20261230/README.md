# Keep direct pump volumes consistent across water and transport

The [earlier water audit](../delta_event_clock_20261230/README.md) implicated a time difference between a changing pump and the salt or other material it removes. See the [test plan](protocol.md) and [maximum errors by precision](results.txt).

The two Delta readers save instantaneous inputs for tidefile export and send a weighted flow to the hydraulic pool. For weight 0.6, the pool sees 60% of the current rate plus 40% of the preceding one. Transport previously used the full current rate. Both readers now identify how they prepared these flows. The converter applies the same rule to each constituent flow before summing its transfers. It still accepts drivers that already provide the applied rates. On a divided step, interpolate the prepared parameters at the right end of each accepted interval and weight each by its duration. Hold the first prepared value through the initial step.

## What changed

* A gated pond with a pump runs for 144 five-minute steps. Inputs use linear interpolation between 15-minute samples. Three time weights, four forcing histories and two storage precisions give 24 paired comparisons. Steady and end-only controls reproduce exactly. All 12 changing cases with a nonzero previous weight improve in both water balance and preservation of concentration 300. A simple half-and-half average also misses the applied flow.
* In the three verified development histories only the direct external pool columns are changed in memory. Output is sampled every quarter hour for 1,344, 1,344 and 1,328 intervals respectively. Water entering at concentration one should leave that concentration alone. The error falls at Clifton Court. A second calculation tags only the initial contents there, with zero tracer in incoming water. Its RMS measures remaining concentration, not error. Neither comparison changes a single sampled value at the 562 other stations and channel midpoints. This local numerical repair supplies no evidence of a watershed forecast gain.
* The network experiment uses frozen, rounded water data. Its first storage record is unchanged. The pond test checks reconstruction of starting storage with the new conversion. Unrelated storage and opening errors remain possible.

## Reproduce

Run the saved checks with standard Python. For fresh calculations use the compiled extension, the project test dependencies and the original trusted development cache in INPUT. The [reader](../delta_event_clock_20261230/archive.py) verifies its hashes before loading. Keep these inputs private. Use the source snapshot just before the repair for the original run.

```sh
D=tools/validation/delta_pump_clock_20261230
python -I "$D/checks.py" | cmp "$D/results.txt" -
scratch=$(mktemp -d)
git archive 7f179eaa2 python/fdmr_plugins | tar -x -C "$scratch"
export PYTHONPATH="$PWD/python/tests:$PWD/python:$PWD/tools/validation/delta_event_clock_20261230:$PYTHONPATH"
PYTHONPATH="$scratch/python:$PYTHONPATH" python "$D/fixture.py" "$scratch/before.json"
python "$D/fixture.py" "$scratch/after.json"
for day in 10-18 11-02 11-19; do python "$D/replay.py" "$INPUT" "$scratch" "$day"; done
for file in before after 10-18 11-02 11-19; do cmp "$D/$file.json" "$scratch/$file.json"; done
python -m pytest -q python/tests/test_{dsm2_driver,dsm2_network,transport_adaptive_flow}.py
```
