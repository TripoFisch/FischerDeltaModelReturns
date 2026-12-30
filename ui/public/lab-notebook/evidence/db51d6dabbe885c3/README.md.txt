# What changes when the current takes two paths?

The [previous bank comparison](../delta_franks_width_20261230/README.md) found two high spots on the drawn southern axis of Franks Tract. One sits by the water that wraps around the island. The other sits at node 216, where channels 264, 265 and 268 and one opening of the modeled pool meet. These are separate locations. At the island this study asks how much of the current takes each side and whether their tides can reverse at different times. At the junction it asks whether all three local arms still communicate when shallow ground is excluded.

![The branch pair and downstream node at Franks Tract](island.png)

## What the terrain supports

Use the same [DWR 10 m bed survey and mapped banks](../delta_turner_maps_20261230/README.md) and the previous [deeper wet route](../delta_franks_width_20261230/deep.json) at zero NAVD88. Find a second path through wet cells that passes within 50 m of the original eighth midpoint at its cross section. Use the same width limit, shared wet endpoints, diagonal restrictions and depth-weighted path costs. Trace the largest segment between common vertices. The paths are inferred alternatives. No station readings determined their locations.

The two branches enclose 122,150 m², with **46,100 m² of terrain at or above zero**. The shorter route along the south side runs 846 m with a mean centerline depth of 4.94 m. The northern route by the pool runs 1,003 m at an average 2.57 m. Centerline samples weight each grid step equally. The division runs from approximately 49% to 78% of the deeper wet path. It affects the seventh through tenth model cells. Route lengths do not replace the hydraulic lengths.

Assign terrain to the nearest of the two routes or any other existing channel. Give each route its own longitudinal position through the loop, mapping both to the same original cell sequence. Limit lateral reach to half the modeled top width on each side of each route. Keep the largest connected patch and truncate the sum of both footprints to one total hydraulic area per cell, in proportion to the available samples. Keep separate bed supplies only where both parts contain ten or more samples. Reserve the agreed ground on 121 from the preceding study and hold it outside the pool and 264 assignments. The other channels' pixels cannot become either of the two tested beds.

Reserve the [previously derived 12.60 km² pool](../delta_franks_edge_20261230/bounds.json) with an 18.9 million m³ reference volume. Compare giving it first and last choice, with and without a mapped shoreline on the terrain. These are upper and lower assignment checks. The separate beds use no additional water or sediment. On the hydraulic grid the two stocks together take exactly the existing cell's bed and surface. Their depth ratios are normalized to the original water volume. The north share is capped by sampled area over each cell's greatest modeled surface area. Missing ground stays in the existing main-channel stock. This retrospective cap uses later simulated values.

| Allocation at zero | 264 area accounted for | 264 volume accounted for | Pool volume, million m³ |
|---|---:|---:|---:|
| Channels first, mapped | 73.6% | 95.9% | 20.40 |
| Pool first, mapped | 56.8% | 84.8% | 20.33 |
| Channels first, terrain only | 74.2% | 96.2% | 20.42 |
| Pool first, terrain only | 60.9% | 87.2% | 20.37 |

The channel totals cover all twelve cells, including reaches outside the island. This half-width test differs from the preceding full-width search. Pool volume passes the ten percent test in all four cases. Channel area fails the 90% requirement in every case. Volume agreement by itself does not establish the geometry.

## Can one side turn before the other?

For each exchange step, let the two water shares be a and b with total one. The solved cell velocity U is fixed. Write the velocities as U + bD and U − aD. Their weighted average stays exactly U. Compute the difference D with a common pressure gradient and implicit quadratic drag over 300 seconds. Subtracting the momentum equations cancels the pressure term.

```text
D_new = D_old - dt (k_n u_n |u_n| - k_s u_s |u_s|)
k_i = g n² / R_i^(4/3)
```

Use the existing Manning roughness and scale the original hydraulic radius by each relative depth. Start with the equilibrium split and solve the monotone equation by Newton iteration. Compare instantaneous conveyance proportional to wet surface times depth to the power 5/3, common speed across both beds, and the inertial split above. Use each local shear to limit erosion of its own finite stock. Divide settling by wet surface. Remix the suspended water across the cell every step using the previous [sediment budget](../delta_franks_shelf_20261230/mud.py).

The diagnostic allows local opposing velocities at slack water but does not separately advect suspended material up the two sides. It uses one local slope and ignores the effect of unequal along-path gradients, vegetation, lateral momentum transfer and wave exposure. The original water field remains fixed. The separate beds test the erosion consequence alone.

In the October case, the northern patch in cell eight holds about 31% of the water and takes 58% of the allocated surface. It carries 17% of the absolute discharge under equilibrium, 31% under uniform speed and 18% with inertia. During the three inertial replays it runs against the other patch in about 4.8 to 4.9% of five-minute intervals. The largest instantaneous opposing component across all four cells reaches 16.0 m³/s in this diagnostic.

That detail matters. Under equilibrium the northern stocks gain 14.4, 46.7 and 35.2 tonnes during the three replays. Adding inertia cuts those gains to 0.25, 1.25 and 0.99 tonnes. Changes in flow share alone understate how differently the beds erode during reversals. With the pool allocated first the gains instead reach 6.2, 21.1 and 17.3 tonnes.

## Where the three arms actually connect

The [previous node check](../delta_franks_width_20261230/junction.json) put node 216 on ground at +2.01 m NAVD88. At 0 m, the wet pixels nearest the sample locations 100 and 200 m along each archived arm connected within a radius of 300 m. When progressively shallower pixels were removed, the greatest common depth along those connections was only 0.10 and 0.43 m respectively. The [new threshold check](junction_depth.json) keeps the probe locations fixed while changing the minimum depth.

Then take the deepest wet point within half a nominal width of each sample. Assign it to the nearest among the three samples to avoid giving two arms the same point. All deep probes are within 220 m of the junction. Both terrain masks connect channels 265 and 268 at depth within 300 m of node 216. Neither connects those points to the deep 264 probe at that radius. At 1 km, the deepest four-connected network joining all three still supports 2.29 m for the 100 m samples and 1.62 m for the 200 m samples.

The [radius test](access.json) places the closest common path at 341 m from the node on terrain alone and 360 m with mapped banks. Requiring 1 m of depth takes the path to a radius of 377 m on both masks. Shortest paths on the 10 m grid allow diagonal steps only across wet corners.

| Deep samples near the 100 m probes | Straight distance | Shortest wet route at 1 m or deeper |
|---|---:|---:|
| 264 to 265 | 359 m | 857 m |
| 265 to 268 | 180 m | 191 m |

A search for depth can place the 264 probe on a different parallel channel from the nearest wet probe. The longer route is real in the terrain mask. Which arm the hydraulic section represents is uncertain. This is a reason to identify both waterways against surveyed channel limits before moving a junction.

## What reaches 264 in the model?

Observe the unchanged solver at every transport substep. Record the limited incoming face concentration on each channel, the start-of-step pool concentration, and the node's mixed outgoing water. Allocate incoming mass in proportion to outgoing water at that same instant. Each row below sums gross transactions toward 264. Repeated tidal visits count again, so these numbers do not measure the original source of each grain.

| Start | From 265 | From 268 | From the pool | Other | Total toward 264 |
|---|---:|---:|---:|---:|---:|
| Oct 18 | 128.3 t | 105.4 t | 9.1 t | 0.8 t | 243.5 t |
| Nov 2 | 185.0 t | 154.5 t | 13.9 t | 0.9 t | 354.3 t |
| Nov 19 | 192.7 t | 165.6 t | 15.3 t | 2.2 t | 375.7 t |

The two channels together account for about **95 to 96 percent** of incoming sediment at this end of 264. The direct pool contribution is 3.7 to 4.1 percent. At the opposite end, junction 102 has its own separate pool opening. Do not combine the two percentages. In the reverse direction, 264 supplies 282.1, 423.2 and 400.9 tonnes to junction 216. Inertia lowers incoming transfers from both neighboring channels at 216 while slightly raising the 264 contribution to Holland Cut at 102. The [full port ledger](node216.json) includes each signed amount. Positive mean flow is toward junction 216. In and out fields are nonnegative gross totals.

## Holland improved mainly when the eastern bed changed

The first three columns give Holland root mean square error in estimated mg/L. The next two are mean absolute and root mean square errors averaged equally across all five stations after averaging each station's available starts. The final two repeat that calculation without Holland.

| Treatment | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE | Four MAE | Four RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 1.7954 | 3.7703 | 3.1207 | 3.5021 | 6.2614 | 3.7821 | 7.10283 |
| Steady channel split | 1.7357 | 3.6261 | 3.0482 | 3.4799 | 6.2442 | 3.7756 | 7.10445 |
| Uniform speed | 1.7954 | 3.7705 | 3.1208 | 3.5021 | 6.2614 | 3.7822 | 7.10283 |
| Inertia | 1.7917 | 3.7729 | 3.1296 | 3.5050 | 6.2618 | 3.7844 | 7.10277 |
| Inertia with pool first | 1.7676 | 3.7074 | 3.0710 | 3.4909 | 6.2525 | 3.7790 | 7.10351 |
| Inertia plus eastern bed | 1.6498 | 3.5232 | 2.8503 | 3.4526 | 6.2185 | 3.7694 | 7.10456 |
| Eastern bed alone | 1.6545 | 3.5207 | 2.8420 | 3.4500 | 6.2182 | 3.7673 | 7.10468 |
| Latest Holland reading | 0.5564 | 0.8228 | 0.506 | — | — | — | — |

Extra digits disclose the direction of tiny changes. Field accuracy is much lower. Adding the inertial split to the eastern bed lowers Holland error 0.29% on October 18 but raises it 0.07% and 0.29% on the November dates. Alone, inertia lowers the centered error of short fluctuations on all three starts while raising whole-period mean absolute error on each. Four treatments passed the earlier station criteria. None passed the added requirement to improve both averages outside Holland. The largest station loss for inertia was 0.53% in mean absolute error at Old River on November 19.

**Decision.** Keep all original settings. Investigate whether the two parallel waterways beside 216 currently collapse into one junction. First align both sides against independent channel sections and check measured exchange direction near 265 and 268. Testing separate stage gradients and travel times around the dry ground requires a hydraulic replay. Local erosion alone cannot establish that the connection should change.

## Field checks and replication

Use only the [same verified CDEC optical archive](../delta_mud_clock_20261230/README.md). All 17,745 matched quarter-hours remain across five stations. Holland Cut contributes 3,892, of which 3,682 support centered errors within fixed 25-hour blocks containing at least 90 readings. Keep sparse dates and extremes. Old River lacks October observations and has limited coverage on November 2. The October 18 and November 2 starts run 336 hours from 08:00 UTC. November 19 runs 332 hours from 12:00 UTC, all in 2026. These are repeated retrospective development periods with reconstructed inputs. Suspended sediment is estimated from field turbidity using the existing local calibrations. A single-depth optical measurement does not validate the transport rate or bed load.

Start in this directory using the trusted study environment and the corrected native extension. Use INPUT for the terrain and channel archives, W for trusted original water caches, OBS for the CDEC cache and OUT for an empty output folder. Never load an untrusted serialized water cache. Compare the generated profiles before simulation. The solver reads the checked profile. The node-216 runs repeat two of the earlier cases, instrumenting a different junction.

```sh
export PYTHONPATH="$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python passages.py "$INPUT" "$W" "$OUT"
cmp passages.json "$OUT/passages.json"
python sill.py "$INPUT" "$OUT"
python reach.py "$INPUT" "$OUT"
python island.py "$INPUT" "$OUT"
mkdir -p "$OUT/control"
for day in 10-18 11-02 11-19
do
    python ../delta_holland_paths_20261230/paths.py "$W" "$OUT/control" "$day" 7
    python current.py "$W" "$OUT" "$day"
done
python assess.py "$OUT" "$OBS" "$OUT"
python node216.py "$W" "$OUT" control
python node216.py "$W" "$OUT" inertia
python node216.py "$OUT" "$OUT"
for name in junction_depth.json access.json island.png node216.json results.json summary.json
do
    cmp "$name" "$OUT/$name"
done
python check_arms.py
```

[Terrain and stock support](passages.json) use square metres for areas, cubic metres for water and metres for depths. The first area in every pair for 264 is the northern passage, and the second includes the remainder of the channel. On 121 the pair is shallow then deep. In [the full ledger](results.json), 264 equilibrium fractions are geometric references averaged over twelve cells. Actual fractions by tested cell use cumulative absolute water flow and include reversals. The [scores](summary.json) include paired site changes and the separate four-station test. Positive changes indicate larger errors.

All three reference replays reproduced their archived channel hashes and original ledgers under the rebuilt native library. Moving the observation point from node 102 to 216 in three original and three inertial runs reproduced simulated channel results, stocks and budgets byte for byte. The largest relative global sediment discrepancy across the tests was below four parts per billion. The reconstructed velocity weighted by branch volume differed from the solved velocity by at most 1.2 × 10⁻¹⁶ m/s. All geometry, score files and the map regenerated identically.
