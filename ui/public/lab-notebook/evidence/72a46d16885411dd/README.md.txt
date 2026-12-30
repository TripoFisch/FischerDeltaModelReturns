# How long does the modeled route take?

Start from each sustained optical peak and trace a small change in sediment concentration backward to the five possible entry arms. This is a way to identify useful sampling times. The calculation uses actual event times retrospectively. It is unsuitable as a forecasting input.

Use the [protocol](protocol.md) for the exposure, control and transfer definitions. The first step calculates what fraction of a unit concentration addition at the edge would reach the observation time. The second step finds the contribution from each possible arrival interval. The times in the report give minutes before the target. The sum of all the five-minute weights is the transfer for a sustained additional concentration at that edge. The largest sum over twelve consecutive records is the best possible transfer from a one-hour pulse.

For arm 94 the middle of the nominal response was nearly three hours before the peaks on the first November run and more than ten hours before the peaks on the later run. The nominal calculation treats all settled material as lost. It would take a much greater concentration at the outer edge for the same response on the later start. A returning deposit could change the result. The conservative and irreversible cases describe different assumptions. Neither a true travel time nor a real concentration was measured at that edge.

## Offline reproduction

Use the [route setup](../ssc216_old_routes_20261230/README.md), including V, OBS, W, OUT and the imports. SOURCES holds the pinned, original both-source replays from the [supply study](../ssc216_old_supply_20261230/README.md). Keep observations separate from forcing. Use only the specified trusted water objects.

~~~sh
KER=$V/ssc216_old_kernel_20261230
export PYTHONPATH="$KER:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$KER"/check_*.py
python -B "$KER/response_clock.py" "$W" "$OBS" "$SOURCES" "$OUT/kernel.json"
cmp "$OUT/kernel.json" "$KER/results.json"
~~~

All three starts are represented. October has no qualifying OH4 targets. The two November runs contain 13 and 3 sustained peaks, of which 8 and 2 have at least one ordinary control 25 hours away. The reference transfer excludes any ordinary reading outside the same window. The reverse conservative calculation is checked against independent forward water labels on both grids.
