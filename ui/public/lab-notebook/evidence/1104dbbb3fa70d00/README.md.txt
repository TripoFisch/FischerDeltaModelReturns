# How much energy could converging channels deliver?

The [geographic check](protocol.md) tests the contribution from incoming arms with known orientations. At the 171 three-or-more-channel junctions, the mapped lines shared their model endpoints. That is a property of the drawing. It does not establish the exact width, the collision angle or the role of side basins on the water. The comparison uses only connected modeled channel discharges. The initial orientation check matched 551 of 553 reaches. An end of a reach can contribute to a junction only when at least two arms bring in water and a channel removes some.

The power estimate uses the difference between the incoming mean squared velocity and the square of the incoming mean vector, with discharge weights. Multiplying by half the mass passing per second gives watts. Direction cannot increase the energy above the kinetic energy of the exchanged water. Comparing with all incoming vectors parallel shows the sensitivity to horizontal direction rather than differences in speed alone. Where inflow and outflow differ, only the smaller flow counts. All temperatures use the same assumed water density.

In power.json, the three entries in each energy list give the aligned estimate, the mapped estimate and the limit from the full incoming kinetic energy. These are interval sums in gigajoules. A positive count is the number of five-minute intervals with a positive mapped allocation to the station's channel, using a floor of one billionth of a watt. The heading screen uses the final 50, 250 or 500 m or the entire length for a shorter branch. The model endpoint agreement survives a 50 m tolerance. The actual direction can still be sensitive to choice of chord.

The [sediment intervention](bed.md) gives the departing end cell at most its own share of that work. The model does not simulate a hydraulic feedback or make new bed material available. Gross erosion can include material settling and returning repeatedly. The incremental erosion is relative to using the baseline shear at the same instantaneous inventory and should not be read as the difference in total export between two runs.

## Offline reproduction

Use the same solver checkout, numerical dependencies and paths as the [original water runs](../ssc216_memory_20261230/README.md) and [observation study](../ssc216_old_river_20261230/README.md). W and OBS are the original trusted water and screen inputs. INPUTS holds the original extract.zip geometry identified in the [geography study](../ssc216_section_20261230/README.md). This experiment reads only geometry.json from that archive. Choose separate empty private directories OUT and MIX. The tests require Shapely with the project coordinate transformation and raster packages.

~~~sh
V=tools/validation
PW=$V/ssc216_confluence_work_20261230
export PYTHONPATH="$PW:$V/ssc216_wake_bed_20261230:$V/delta_turner_maps_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$PW"/check_*.py
python -B "$PW/power.py" "$W" "$INPUTS" "$OUT/power.json"
cmp "$PW/power.json" "$OUT/power.json"
for d in 10-18 11-02 11-19
do
  python -B "$PW/mixing_work.py" "$W" "$INPUTS" "$MIX" "$d"
done
python -B "$PW/score_work.py" "$OBS" "$MIX" "$OUT/bed.json"
cmp "$PW/bed.json" "$OUT/bed.json"
~~~

The test harness executes trial variants in isolated processes by start. It restores the original routines after each invocation. The ordinary and neutral controls must each reproduce the original channel digest. Input and gauge periods are unchanged. No actual release, forecast or calibration is modified.
