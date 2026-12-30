# Transport and decay of mixing power

The [physical protocol](protocol.md) specifies the energy source, channel limits, decay, sequencing, time controls and error guards. The energy tracer uses the same available water as the earlier experiments. No hydraulic feedback is assumed. Energy moving across a junction leaves this tracer budget. All new credit to erosion or maintenance of suspension comes from energy dissipated inside a cell.

The first run completed all ten cases on 18 October and 19 November and six cases on 2 November before that start stopped. The next case, frictionBed, produced a tiny negative energy despite passing the total-energy check. The stop is intentional. Dividing a tiny inventory by a large volume rounds the energy per cubic metre. Multiplying that value back by exported volume can transfer more energy than is stored. The [precision study](../ssc216_plume_precision_20261230/README.md) includes a synthetic example, a reproduction of the stop and a complete independent rerun.

## Reproduction

Use the same environment, source maps, trusted water inputs and checkout as the [local settling study](../ssc216_junction_lift_20261230/README.md). Start with a fresh empty private directory PLUME. The first two commands in the loop finish all cases. The final invocation should halt on the original positivity check. Preserve the partial outputs for comparison. The shared grade_plume.py is used only on a complete matrix.

~~~sh
TP=$V/ssc216_mixing_plume_20261230
export PYTHONPATH="$TP:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$TP/check_plume.py"
for d in 10-18 11-19 11-02
do
  python -B "$TP/plume.py" "$W" "$INPUTS" "$PLUME" "$d"
done
~~~

A record with only six of ten runs should never be treated as a full station comparison. The independent full repeat retains the regional and local safeguards specified here.
