# Follow channel 268 from Franks Tract to node 219

The [short entrance calculation](../delta_franks_ports_20261230/aperture.md) used a fraction of the channel head at a fixed water level. Here we use the whole difference in water level. **The choice of water surface matters far more than widening the channel on a zero-metre map.** At zero metres even the most generous entrance calculation only reaches 28% of the archived gross flow. At the levels the model actually simulated, a conservative split with the pool gets much closer. All flow comparisons here are internal hydraulic checks.

![Surveyed bed, model line, acoustic coverage and one simulated tide](branch.png)

## Where is the connected channel?

Use the [DWR 10 m terrain, archived lines and mapped water](../delta_turner_maps_20261230/README.md) and [wet junction](../delta_franks_loop_20261230/README.md) near node 216. All heights are metres NAVD88, with NAD83 UTM 10N positions. At 216, channels 264 and 265 join 268. At 219 the next branch is 269. Both ends connect to the same Franks Tract pool. The complete studied route including endpoints fits the terrain window with at least 1,790 m margin. The downstream 269 branch is outside this hydraulic experiment.

The archived length is 2,513 m. Its drawn line is 2,695 m. A 5 m sampling of that line falls on mapped water below 0 m at 79.7% of positions. Dropping the shoreline mask raises that to 80.0%. Those sampling positions are correlated. They do not increase terrain resolution.

Keep the earlier meeting A. Its offset from node 216 is 85.6 m. Use the nearest cell at least 1.5 m deep within 200 m at 219, just 6.4 m from the junction. Also try a fresh nearest deep cell at 216, offset 79.1 m. Test connectivity through shared cell faces while increasing the minimum depth. The largest connected threshold is 1.244 m on both masks. At a 1 m minimum, compare shortest distance with distance weighted by inverse depth to the five-thirds power, using both wet side cells on diagonals. From A these paths measure 2,786 and 2,809 m. The deep route passes through the earlier D entrance point. It extends 85 m from the drawn axis, with 24.3% of its length beyond the nominal half-width. The alternative anchor adds about 4 m. See [all routes and elevation samples](terrain.json).

## How much of the pressure reaches the entrance?

Use the [wet face equations](../delta_franks_ports_20261230/aperture.md) for the whole branch. Hold the connected 20 m end bands at relative heads one and zero. Use the same Manning roughness 0.0338. Each grid solution must respect imposed potential bounds, mass and work within 1e-6 relative. The trial surface is first held at 0 m NAVD88. At a 100 m lateral limit, 36.1% of the whole pressure difference lies between A and D and 36.2% of the frictional work falls on faces there. The earlier length share was only 13%. Concentrated friction is real in this reconstruction, but it cannot explain the gap by itself.

For each 300 s step take the mean of the two bounding stage differences. The pressure solution gives discharge C per square root metre of head. Multiply by the signed square root of that step's head. Compare absolute integrated flow and directions with the original two end flows. A hydraulic pass needs 80–120% gross volume and at least 90% sign agreement at each end in each period. The ranges below span those three runs.

| 0 m footprint | C | Gross at 216 | Gross at 219 |
|---|---:|---:|---:|
| 40 m lateral limit | 51.79 | 15.1–16.1% | 13.5–14.3% |
| 100 m | 53.11 | 15.5–16.5% | 13.8–14.7% |
| 200 m | 53.29 | 15.6–16.6% | 13.9–14.7% |
| 400 m | 53.65 | 15.7–16.7% | 14.0–14.8% |
| All pressure over the entrance alone, 100 m | 89.81 | 26.3–27.9% | 23.4–24.8% |

Changing the 100 m centerline, its starting anchor or shoreline support moves C by less than 0.03. All zero-level tests fail. Direction alone looks much better at 92.9–94.3%. The original flows are simulated five-minute means, positive from 216 toward 219 at both faces. The [water receipt](archive.json) checks clock alignment against the earlier independent transport observer at 216 and both end fluxes against stored channel volume. The maximum discrepancy of 0.063 m³ per step lies inside the float32 rounding envelope. Frozen inputs start on October 18 and November 2 at 08:00 UTC for 336 hours and November 19 at 12:00 UTC for 332 hours, all in 2026. There are 12,048 intervals. See [all fixed-surface checks](reference.json) and [unit pressure solutions](grid.json). Zero storage statistics in steady cases mean storage was omitted.

Continue to [actual simulated stages](tidal.md), [acoustic coverage](reservoir.md) and [exclusive reservoir storage](joint.md).

## Reproduce all four experiments

From this folder, use the trusted analysis environment with the native water reader, verified terrain and centerlines in INPUT, the three hydraulic cases in W, earlier island evidence in ARMS and a new empty OUT folder. Only load trusted serialized water. Run the original archive fingerprints before scoring.

```sh
export PYTHONPATH="$PWD/../delta_franks_ports_20261230:$PWD/../delta_franks_loop_20261230:$PWD/../delta_franks_channels_20261230:$PWD/../delta_franks_momentum_20261230:$PWD/../delta_franks_routes_20261230:$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python ground219.py "$INPUT" "$OUT" "$OUT"
python water219.py "$W" "$ARMS/second-control" "$OUT" "$OUT"
for cap in 40 100 200 400
do
    python cell219.py "$OUT" "$cap"
done
python response219.py "$OUT" "$OUT"
for cap in 40 100 200
do
    python reservoir219.py "$OUT" "$cap"
    python joint219.py "$W" "$OUT" "$cap"
done
python collect219.py "$OUT" "$OUT"
python draw219.py "$OUT" "$OUT"
for f in archive.json terrain.json grid.json reference.json response.json survey.json joint.json branch.png
do
    cmp "$f" "$OUT/$f"
done
python check219.py
```

Thirteen checks cover terrain connectivity, a known kinetic mode, reversals, the stage clock, interpolation bounds, storage, masks and conservation. Do not interpret a match to simulated water as validation against field measurements.
