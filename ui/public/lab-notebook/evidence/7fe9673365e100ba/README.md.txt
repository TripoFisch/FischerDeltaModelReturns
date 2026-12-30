# Which way does water arrive at the optical station?

At Old River near Highway 4 the optical instrument reported unusually high readings more often on negative than positive flow. The second November interval is fragile. Without its longest episode, the frequency on negative flow is 7 in 800 compared with 4 in 417 on positive flow. Another 44 high observations have no matching measured discharge. The simulation usually agrees with the signs we could check. That does not tell us what happened when the flow record was missing.

The [initial comparison](protocol.md) uses the two ends of the three-channel run, 89 through 91. The [junction comparison](junction.md) walks outward to the first split in each direction, including channels 88 and 92. Each exterior arm labels water entering from that arm. Exchanges and residual additions can bring in unknown water. Each run carries labels with the local model flow even when it reverses. The labels track a water mixture. They do not measure a sediment load or establish which remote source first supplied the water.

In the second analysis, much of the high-period mixture comes through 94. The ordinary mixture at the same site also contains a large share of that water. Neither branch comparison clears the predeclared separation between ordinary and high periods on both starts. The route is a place to investigate, without a source attribution.

## Offline reproduction

Follow the [event setup](../ssc216_old_river_20261230/README.md) including V, OBS and OUT. W is the same trusted water archive as the [supply comparison](../ssc216_old_supply_20261230/README.md). Only load solver objects from that trusted archive. Run from the checkout in the existing one-thread numerical environment.

~~~sh
ROUT=$V/ssc216_old_routes_20261230
export PYTHONPATH="$ROUT:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$ROUT"/check_*.py
python -B "$ROUT/throughflow.py" "$W" "$OBS" "$OUT/paths.json"
python -B "$ROUT/first_split.py" "$W" "$OBS" "$OUT/junction.json"
cmp "$OUT/paths.json" "$ROUT/results.json"
cmp "$OUT/junction.json" "$ROUT/junction.json"
~~~

The two sets of labels end at different locations and must be interpreted separately. The water histories and diagnostic event times can include later information. No live prediction or algorithm change was made.
