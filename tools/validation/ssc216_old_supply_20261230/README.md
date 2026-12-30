# Old River's local bed and the adjacent channels

The experiment in the [protocol](protocol.md) separates sensitivity to post-issue bed release. The channel at Highway 4 is 90. Its graph start at node 79 meets channel 89, and its graph end at node 80 meets 91. These terms denote the stored direction of the channel. The actual current can reverse. The reach has six transport cells. Each reported end volume is a two-element list in cubic metres, first into the reach and then out.

There are eight combinations of releasing areas. The low bit of the number in each release name enables the local bed, the second bit enables adjacent reaches and the third enables the remaining network. Mode 7 is the original, called both. The two further checks separately enable the adjacent arm at either end while both non-adjacent sources stay active.

Every area continues to capture particles. Therefore simply subtracting the isolated effects is insufficient. The effect assigned to each area averages its marginal change in concentration over all six orders for enabling the three areas. The effects plus the no-release control equal the original profile at every observation. The port contrasts additionally hold distant and local release active throughout. Neither calculation tracks an individual particle's origin.

The release law makes a potential request for unlimited stock at the specified shear. A large unmet amount does not establish that the bed should be eroded more quickly. Any available solid cannot be mobilized twice. Incoming suspended sediment, repeated settling and a finite initial stock all matter.

## Offline reproduction

Use the [event study environment](../ssc216_old_river_20261230/README.md) with the same V, OBS, OUT and Python paths. W is the trusted, hashed water archive identified in the [baseline](../ssc216_memory_20261230/README.md). SOURCES must be a new private scratch directory. Only load trusted solver objects. The solver is unchanged. Each worker runs the validation code in its own process.

~~~sh
SUP=$V/ssc216_old_supply_20261230
export PYTHONPATH="$SUP:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$SUP"/check_*.py
for d in 10-18 11-02 11-19
do
  python -B "$SUP/separate.py" "$W" "$SOURCES" "$d"
done
python -B "$SUP/measure.py" "$OBS" "$SOURCES" "$OUT/sources.json"
cmp "$OUT/sources.json" "$SUP/results.json"
~~~

The report includes all five station comparisons. Full scores use 17,745 quarters. The paired holding subset uses 17,128 quarters. The missing 617 had no valid previous Old River observation on 2 November. No protected runs, site corrections or numerical defaults changed.
