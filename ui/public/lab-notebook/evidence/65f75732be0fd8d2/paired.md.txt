# Combine the pressure response and plume direction

The [pressure experiment](README.md) changed how much water enters and leaves 268. The [previous steering experiment](../delta_franks_channels_20261230/README.md) changed how two donors supply two outlets when both are active. The mechanisms can act simultaneously. Use the smaller hydraulically accepted footprint to limit unmeasured margin storage. Keep the existing depth-weighted bearings from wet routes to the branch endpoints, evaluated 100 m from their meeting. The distance for the bearing is independent of the 100 m lateral limit.

Use the pressure response and new storage on the copied full network. At each simultaneous transfer compare the projection of the incoming momentum toward each destination. Swap equal volumes to favor better aligned pairings, never exceeding the available mixed transfers. Settle the pool's signed material correction immediately. The three simulations completed 37,304, 37,418 and 40,003 transport substeps respectively. Each substep received its pool update. Each relative sediment residual stayed below 4e-9.

## Same records and rules

Keep all 17,745 eligible optical pairs. Reapply the [water and error checks](README.md) against the original, the single direction rule and the single pressure response. The first three numeric columns show Holland RMSE. All values are estimates in mg/L. These are development replays.

| Test | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE | Other four MAE | Other four RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Direction | 1.79272 | 3.76576 | 3.11498 | 3.501260 | 6.260429 | 3.781958 | 7.102748 |
| Pressure | 1.79341 | 3.76721 | 3.11818 | 3.501548 | 6.260826 | 3.781995 | 7.102799 |
| Both | 1.79102 | 3.76300 | 3.11277 | 3.500775 | 6.259964 | 3.781823 | 7.102721 |
| Last Holland reading | 0.55636 | 0.82277 | 0.50626 | — | — | — | — |

Both errors improve at 12 of 14 station-periods against every reference. The largest penalty relative to the original is 0.00237% for Old River RMSE on November 2. The five-site improvement over the original is about 0.022%. The combined Holland averages are still high by 1.23, 3.19 and 2.49 mg/L. Neither treatment resolves that sustained excess. All three registered internal comparisons pass. These improvements are much smaller than the uncertainty in suspended sediment inferred from an optical sensor. Keep this as the next experimental control. Test on independent periods and verify the opening geometry before considering a default change.

## Repeat

After the [other runs](README.md), keep the same environment and variables. The paired scorer copies verified control files within OUT for comparisons. The original hydraulics stay frozen. [Complete records](paired.json) include the applied water changes, pool substeps and all station screens.

```sh
for d in 10-18 11-02 11-19
do
    python combine268.py "$W" "$LOWER" "$OUT" "$d"
done
python paired268.py "$OUT" "$OBS" "$OUT"
cmp paired.json "$OUT/paired.json"
```
