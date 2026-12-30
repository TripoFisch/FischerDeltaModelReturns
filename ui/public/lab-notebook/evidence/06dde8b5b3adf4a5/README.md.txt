# Holland Cut gets most of its incoming sediment at junction 102 through channel 121

**Investigate the connection between the eastern channel and the shallow water of Franks Tract. Keep the current settings.** On three autumn replays, 121 supplied 53–60% of the suspended material that went from this junction into Holland Cut. The direct opening from Franks Tract supplied 24–30%. These are simulated transfers. Independent field measurements here are limited to turbidity at the monitoring sites.

![Routes to junction 102 and their gross shares of water and sediment delivered to 117](junction.png)

## How to read the measurements

Use the three open sediment starts in 2026. The first two start at 08:00 UTC on October 18 and November 2 for 336 hours. The last starts at noon UTC on November 19 for 332 hours. Reuse the [frozen CDEC records and time screening](../delta_mud_clock_20261230/README.md) and [previous Holland checks](../delta_holland_mud_20261230/README.md). Match quarter-hours against channel means by volume. Use the [regional optical relations](../../../regions/sf-bay-delta/dsm2.toml), including 10^0.26 times FNU^0.72 at Holland. Keep all eligible observations and their spikes. A change in optical concentration at a single sensor does not uniquely measure mass crossing a section. Grain composition, calibration and gauge location matter.

Across five sites there are 17,745 observations over 14 supported station-periods. Old River at Highway 4 has none on the October start and just 617 on November 2. Holland has 3,892 pairs. To separate variations over a tide from shifts in level, subtract each series' own mean within consecutive 100-quarter blocks having at least 90 pairs. This covers 3,682 quarters at Holland. The full-period errors retain the remaining observations. These are historical replays with revised inputs. There is no claim of issued forecast skill or independent verification of actual channel loads.

## Follow water and sediment both ways

For every numerical transport substep record the incoming water, its actual limited face concentration and the outgoing mixture. An opening arriving from Franks uses that pool's concentration at the start of the substep. All departing paths get the instantaneous node mixture. Multiply each incoming amount by the fraction of incoming water leaving for Holland Cut. Repeat for the reverse paths from Holland. Integrate water in cubic metres and sediment in kilograms. Every 1 mg/L times 1 m³ represents 0.001 kg. The node has no extra bank connection, external flow or boundary supply here. Material can revisit the node, so gross totals count repeated passages.

| Route | Mean net flow toward node 102 in m³/s | Net sediment toward node 102 in tonnes | Gross sediment routed into 117 in tonnes |
| --- | --- | --- | --- |
| 120 | +36.6 / +36.7 / +33.2 | +75 / +117 / +95 | 6 / 9 / 10 |
| 121 | −11.7 / −12.8 / +10.8 | +136 / +168 / +504 | 550 / 804 / 1,076 |
| 264 | −8.8 / −9.0 / −2.3 | −34 / −54 / −21 | 168 / 249 / 288 |
| Direct Franks opening | −17.2 / −17.7 / −8.4 | +102 / +126 / +122 | 311 / 445 / 432 |
| Holland Cut, 117 | +1.0 / +2.8 / −33.3 | −278 / −357 / −699 | — |

Numbers follow the three starts in order. Channel 120 delivers net water to the junction, yet only about 2 m³/s goes directly from there to Holland on average. Conversely the direct pool opening takes in water on balance while supplying net sediment. At the far end of 121, opening 232 receives a net 128, 184 and 166 tonnes into the pool. Where mud ultimately originated remains unknown.

The model balances all tracer globally to better than five parts per billion. At 102 the sum of absolute step residuals relative to gross inflow is below three parts per hundred million in water and sediment. At Franks the water residual reaches about ten parts per million with the archived volumes. Its sediment residual is below one part per trillion. Signed checks and the actual cumulative and peak discrepancies are in [the main results](results.json).

## Which bed matters?

Keep settling on everywhere. After the same warmup, independently allow erosion on each of the three branches. All eight combinations use the original water. Sum squared errors after removing the block means and compare all six orders of restoring erosion. The increase averaged over orders and summed over the dates is approximately 4,102 from 121, 1,602 from 264 and zero from 120, in (mg/L)². The resulting **72% versus 28%** is a split of this model error increase only. Effects of 121 and 264 are positive in each case. Both are leads for field work under the [registered rule](plan.md).

| Test | Holland Cut root mean square error, mg/L | Five-site mean absolute error, mg/L | Five-site root mean square error, mg/L | Site-periods worse by over 1% |
| --- | --- | ---: | ---: | ---: |
| Original | 1.795 / 3.770 / 3.121 | 3.502 | 6.261 | — |
| Pause erosion on 120 | 1.795 / 3.770 / 3.121 | 3.502 | 6.261 | 0 |
| Pause erosion on 121 | 1.066 / 2.248 / 1.385 | 3.205 | 6.014 | 3 |
| Pause erosion on 264 | 1.351 / 2.905 / 2.320 | 3.326 | 6.131 | 1 |
| Pause erosion on all three | 0.956 / 1.735 / 1.002 | 3.147 | 5.960 | 3 |
| Retain deposits in Franks | 1.281 / 1.439 / 1.213 | 3.229 | 6.052 | 5 |
| Retain deposits in Franks and pause 121 | 1.472 / 1.309 / 1.351 | 3.298 | 6.085 | 5 |
| Hold the last Holland estimate | 0.556 / 0.823 / 0.506 | — | — | — |

Average the periods at each station and then weight sites equally. A loss is a relative increase above one percent in mean absolute or root mean square error on the full site-period. The erosion threshold is unchanged. Pausing erosion on 121 alone lost at Rio Vista on October 18 and November 2, and Old River on November 2. With 264 disabled alone, Old River still lost on November 2. These are diagnostic changes.

On 120 the peak bed stress across all dates and cells stays below 0.096 Pa. The model's 0.13 Pa erosion threshold is never reached, and its bed stores an extra 154–232 tonnes per period. On 121 the threshold is crossed on 47–49% of cell-steps, on 264 about 66%. During those active steps, the erosion calculation exhausts the available old stock 87–91% of the time on 121 and 97–98% on 264. Each cell can release recent deposits again and again. Sediment present at issue and deposits arriving during the tide both affect these results. Repeated exchange is substantial. In the November 19 run 121 returns 936 tonnes while receiving 892 tonnes in deposits.

## A separate pool test

The ordinary model exchanges sediment with channel beds. The water in Franks Tract mixes in one storage volume. To test how strongly retention there affects the result, give the pool the same settling speed as the channels, 0.25 mm/s, on its nominal 13.17 km² area after issue. At every step remove the suspended fraction 1 minus exp(−speed × area × timestep / volume) and keep it in a separate reserve. The 1,515, 2,152 and 2,144 tonnes accumulated are hypothetical. Real wind, waves, return flow and uneven depths could remobilize deposits. No such measured rate was available here. The test worsens the main tidal lag at Holland from 251, 249 and 159 minutes to 309, 317 and 196. These phase estimates are especially uncertain where the observed tidal signal is weak.

The joint run tests both mechanisms together, keeping all material settled in Franks and turning off erosion on 121 alone. The effect of suppressing 121 on centered squared error fell from 954 to 234, 2,015 to 372 and 1,849 to 554. Thus 75%, 82% and 70% of the sensitivity to 121 disappeared when the pool could retain sediment. The two signals overlap strongly. Even with unchanged channel erosion, trapping deposits across Franks already reduced the incoming load via 121 from 550 to 252, 804 to 371 and 1,076 to 653 tonnes. Both modifications together left **too little sediment** on every date. The combined means were 0.76, 1.20 and 1.31 against proxy means of 1.98, 1.67 and 2.42 mg/L. Neither approach can replace measurements of the interacting routes. Both storage tests lost to the last reading at Holland and worsened five site-periods by more than one percent.

## What the terrain supports

Use the same [archived DWR terrain and path sources](../delta_turner_maps_20261230/README.md) as the Turner Cut analysis. Compare the distributed axes to mapped water and the 10 m elevation grid. At 15%, 25% and 35% of the distance from node 102 along 121, uninterrupted cross sections below zero elevation are only 130, 190 and 170 m wide. In the next five sections low ground continues to the 600 m search limit on at least one side. At a 0.5 m higher cut, the first widths are 140, 210 and 180 m, again followed by five open sections. The nominal 280 m width does not describe the changing connection. Part of the traverse enters the flooded tract. The 264 trace skirts open water and crosses higher ground. Just 43% of the 117 trace itself lies inside the mapped-water mask. The [earlier landform check](../../../docs/lab-notebook/entries/holland-pathways-20261228.json) explains how a one-dimensional path can cross an island even though water flows on both sides.

Of 1,500 archived Franks Tract display points, 1,490 are in mapped water connected to the junction. Within terrain below zero elevation, 1,457 are connected. At plus 0.5 m, 1,476 are connected. Some 97 points are within nominal channel strips. Display points do not imply that the model counts those volumes twice. The next test should survey separate deep-channel and shallow-storage volumes along 121 and 264, keep one water and sediment inventory, and check concentrations at both ends before changing erosion. Seek separate observations at 102 and 232.

## Evidence and reproduction

- [Main results](results.json) include signed budgets at junction 102 and Franks Tract with separate first and second weeks. The node's sign is positive toward 102. Each reservoir budget is positive toward Franks Tract. Arrays use the order 117, 120, 121, 264. In the [eight combinations](summary.json), add 1 for erosion on 120, 2 for 121 and 4 for 264. Thus 7 is the original and 0 is the earlier three-channel switch. The latter is reused from the [earlier evidence](../delta_holland_mud_20261230/results.json).
- The [Franks test](pool.json), [joint test](joint.json), [interaction](overlap.json) and [terrain profiles](survey.json) report all comparisons. In each pool result, audit means the original with the extra accounting, and treatment means the corresponding intervention. The bed stress threshold uses the regional settings. Cross sections reaching a search edge are flagged. A dry axis gives zero **measured at the trace**, leaving the width of any nearby wet route unknown.

From this directory use the previous study's trusted Python and native environment. Include the earlier comparison modules and the terrain dependencies NumPy, SciPy, rasterio, Shapely, pyproj and Pillow. Use W and OBS as in the [original CDEC protocol](../delta_holland_mud_20261230/README.md). INPUT contains the original extract.zip and dem.zip identified by the archived hashes. OUT is an empty directory. Never unpickle an untrusted archive.

```sh
export PYTHONPATH="$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python check_paths.py
for day in 10-18 11-02 11-19
do
    python paths.py "$W" "$OUT" "$day" 1 2 3 4 5 6 7
    for mode in audit trap joint
    do
        python pool.py "$W" "$OUT" "$day" "$INPUT/extract.zip" "$mode"
    done
done
python compare.py "$OUT" "$OBS" "$OUT"
python aperture.py "$OUT" "$OBS" "$OUT"
python surveys.py "$INPUT" "$OUT"
python chart.py "$INPUT" "$OUT"
for item in results.json summary.json pool.json joint.json overlap.json survey.json junction.png
do
    cmp "$item" "$OUT/$item"
done
```

The second control with direct bed accounting reproduces all three runs' concentrations and model budgets. The first control also matches all earlier channel array hashes. The eight synthetic checks cover opposing flow directions, branch interactions, separate withdrawals and inputs, settling limits and terrain sampling.

Fresh checks on November 19 with erosion disabled on 121 and October 18 under the combined experiment reproduced the saved arrays and ledgers exactly. The six numerical reports and figure also regenerated byte for byte.
