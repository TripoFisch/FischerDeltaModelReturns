# Can the same mud model help Holland Cut and Turner Cut?

**A more resistant bed often helps Holland Cut while starving Turner Cut of suspended sediment.** When the original run already carries too little material, slowing the return from the bed can do real harm. No trial passed the five-station checks. Keep the current solver and use this contrast to investigate the supply from connected waters.

![Changes in station mean absolute error under three sets of sediment experiments](sites.png)

## What the gauges can tell us

We compared Sturgeon's channel averages with concentrations inferred from five optical sensors through the [existing regional relations](../../../regions/sf-bay-delta/dsm2.toml). At Turner Cut the October average estimate was 3.50 mg/L against 1.05 simulated. On the other starts the estimates were 5.54 and 4.49 against 0.65 and 0.99 simulated. Holland Cut had the opposite problem on all three starts. Both gauges use the same optical units. Different grain properties, depths and sensor conditions can still affect the conversion.

The [earlier study](../delta_holland_mud_20261230/README.md) supplies exact screening, dates and controls. The three retrospective periods started on October 18, November 2 and November 19 of 2026 and ran for 336, 336 and 332 hours. All 17,745 usable quarter-hours remain in the primary comparison, including unusually large spikes. Old River at Highway 4 has no supported October period and a partial November 2 record without a usable last reading. There are 14 station-periods in all and 13 with a hold comparison. No direct laboratory measurement is implied. Station histories could include corrections retrieved after issue.

For each period we average the absolute errors and take the square root of the mean squared errors. Average those scores first across starts at a station, then equally across available stations. Week one covers the first 672 post-issue quarters. Each week uses its own support, so the two summaries need not average to the full-period score. The [registered rule](delta-mud-age.md) requires improvements across both weeks and overall, smaller errors and within-block fluctuations in the residual at Holland on each start, and no loss over 1% on either full-period score in any station-period. The last column below counts station-periods exceeding this guard.

| Method | Mean absolute error | Root mean square error | Holland Cut root mean square error, Oct 18 / Nov 2 / Nov 19 | Losses |
| --- | ---: | ---: | --- | ---: |
| Unchanged | 3.502 | 6.261 | 1.795 / 3.770 / 3.121 | — |
| Tidal aging | 3.467 | 6.346 | 1.230 / 2.641 / 1.856 | 9 |
| Daily aging | 3.475 | 6.333 | 1.355 / 2.991 / 2.236 | 9 |
| Settling-time aging | 3.545 | 6.403 | 1.155 / 2.196 / 1.393 | 10 |
| Rougher bed | 3.985 | 6.708 | 1.271 / 1.655 / 1.591 | 10 |
| Smoother bed | 4.723 | 7.266 | 1.532 / 1.389 / 1.622 | 12 |
| Bank geometry | 3.479 | 6.323 | 1.807 / 3.600 / 3.184 | 7 |
| Two field speeds | 3.678 | 6.437 | 1.261 / 1.727 / 2.011 | 10 |
| One field mean | 3.682 | 6.439 | 1.263 / 1.723 / 2.013 | 10 |
| Two speeds, original mean | 3.504 | 6.260 | 1.805 / 3.786 / 3.131 | 0 |

All errors are in mg/L. On the 13 station-periods with a paired reference, continuing the last reading gave **2.131 absolute and 4.799 root mean square error**. The unchanged model gave 3.082 and 5.609. The tidal aging approach reached 3.002 and 5.599 on that subset. None beat the last reading overall. At Holland Cut alone, holding gave root mean square errors of 0.556, 0.823 and 0.506. The comparison applies to the complete periods and says little about the best prediction at a specific hour.

### 1. What if deposits strengthen as they rest?

The [two-stock calculation](aging.py) uses up the younger surface material first and allows older material to return during the remainder of the same five-minute step. Stronger flows can reach both. The first approach moved 44.3, 56.9 and 50.1 million kg into the older layer over the three periods, of which 20.6, 23.3 and 23.0 million kg returned to the water. A grain can settle many times. These values measure traffic between stocks.

The 12 h 25 min clock cut Holland Cut's average absolute error by 40%. Its within-block root mean square error fell from 1.19, 1.70 and 1.68 to 0.95, 1.39 and 1.21. At Turner Cut the estimated concentration already exceeded the baseline simulation. The new simulated means fell to 0.04, 0.15 and 0.19 mg/L. This is why the apparent improvement in week one, from 3.264 to 3.153 in absolute error and 5.627 to 5.568 in root mean square error, warrants caution. Week two worsened on both scores. Omitting Turner Cut changed the direction of the overall root mean square comparison. Removing only the highest reading in each period still left the trial behind, 5.448 against 5.335. No single sensor spike explains the failure.

### 2. How much resistance reaches the sediment?

The [drag alternatives](delta-mud-drag.md) use measured scales from [Allen and coauthors in San Pablo Bay](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2018JC014825) and a separate geometry bound. Giving the erodible bed only the stress implied by a 0.1 mm roughness length cut the Holland Cut erosion totals from 532, 789 and 883 tonnes to 272, 304 and 409. It reduced the average absolute error there by 53% while raising it at Mallard Island by 44%. With the smoother limit the Mallard Island increase reached 91%. The width-to-perimeter control reduced total absolute error slightly but hurt seven station-periods. No single omitted station or start let any drag alternative lower both regional errors. The near-zero predictions at Turner Cut in both roughness trials make the missing supply especially important.

### 3. What if we carry two particle sizes?

The [Delta survey](https://www.vliz.be/imisdocs/publications/ocrd/276608.pdf#page=1) supplied two mean speeds. The [protocol](delta-mud-flocs.md) specifies a weighted mean of 1.7788 mm/s. With the reported speeds the simulated network held 23.2, 33.3 and 32.4 million kg on the bed at the end, compared with 19.5, 28.9 and 23.6 million kg in the control. At Holland Cut the totals eroded grew by more than threefold even though the average concentration fell. Faster settling can return material to the bed for repeated erosion. The net load and gross exchange answer different questions.

Two classes reduced mean absolute error by only 0.004 mg/L relative to the single field mean. When their initial weighted rate was rescaled to the model's original 0.25 mm/s, every station-period stayed inside the 1% guard. Regional absolute error rose 0.0015 mg/L and root mean square error fell 0.0010 mg/L. On matched last-reading support both errors rose. No start could be left out to obtain a gain on both regional measures. The small differences do not establish a physical improvement.

The 39 individual runs include two controls on each date. The no-transfer case reproduced the earlier complete channel hashes and equal-strength layers reproduced every scored station error. The largest relative imbalance across individual and combined ledgers was under 4.4 parts per billion. The accounting checks leave the supply, the partition between channels and flooded areas, and representativeness of the optical readings open. Next compare independent boundary sediment and direct samples near Turner Cut before changing erosion throughout the network.

## Reproduction

The [full evidence](scores.json) includes hashes for the trusted inputs, issue states, sediment ledgers, support, week scores, bias, within-block and tidal results. The [summary](summary.json) records station weights through the per-site scores, exclusions and the matched comparison. Each uncombined calculation uses normalized concentration and sediment mass. The combined records restore the class weights and recompute net balance relative to starting mass plus incoming mass. The individual model ledgers use their native relative balance. The 1e-7 limit applies to both definitions. Each pair uses the same frozen hydraulic solution.

Use the [Holland Cut guide](../delta_holland_mud_20261230/README.md) for the Sturgeon environment, approved water and optical inputs W and OBS and a fresh scratch directory OUT. Only use trusted water caches. Run the following from this directory.

```sh
export PYTHONPATH="$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PYTHONPATH"
python checks.py
for date in 10-18 11-02 11-19
do
    python aging.py "$W" "$OUT" "$date"
    python flocs.py "$W" "$OUT" "$date"
done
python assess.py "$OUT" "$OBS" "$OUT"
python chart.py "$OUT"
cmp scores.json "$OUT/scores.json"
cmp summary.json "$OUT/summary.json"
```

The checks use the committed evidence and synthetic inventories without the water caches. They verify finite release, partial exposure, conservation, both directions of flow, roughness limits, class shares, identical control scores, paired sample counts and recalculated acceptance rules. The chart requires Pillow. Complete numerical reproduction additionally needs the native environment and matching input files. No production setting or public score changed.
