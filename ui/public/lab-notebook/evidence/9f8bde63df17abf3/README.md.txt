# Where does channel 264 actually meet the other two arms?

The [previous sections](../delta_franks_momentum_20261230/sections.png) showed two possible waterways beside the archived junction 216. If we follow the nearest water from the line, we reach one channel. Moving the probes toward deeper water puts them across a strip of land in another channel. A plume cannot take a shortcut through that strip. Trace both connections first, then ask whether their direction changes the sediment calculation.

![Two real paths around the dry ground and the reconstructed wet meeting](routes.png)

## The land between the two candidates

Use the same [DWR bed elevations, archived lines and mapped banks](../delta_turner_maps_20261230/README.md). All distances here are in metres on a 10 m grid. Anchor a point in each candidate waterway by finding water at least 1.5 m deep nearest each 200 m probe under the earlier nearest and deep searches. This keeps the endpoints wet when changing the required depth. These probe locations are chosen from the terrain. No instrument sits at the implied section by assumption.

The endpoints are 126 m apart across the strip. About 73 m of the crossing samples dry ground, with both mapped water and terrain alone. The dry width uses nearest terrain cells sampled at roughly 1 m along the line. Grid spacing limits its precision. Paths through at least 1 m of water reconnect by going **370 m around the northeast end or 1,543 m around the southwest end**.

Compute the shortest continuous wet path around each end. Divide the grid along the original 264 axis at the midpoint of the two anchors. For each half allow a 75 m overlap across the dividing line. Use eight neighbors, requiring both adjacent side cells to be wet on a diagonal. This prevents crossing a dry bank through a corner. The elevations are referenced to a water surface at 0 m NAVD88. The three thresholds treat progressively shallower cells as unavailable. They do not simulate a particular tide.

| Minimum depth | Mapped northeast | Terrain northeast | Mapped southwest | Terrain southwest |
|---|---:|---:|---:|---:|
| Any water | 321 m | 293 m | 1,509 m | 1,509 m |
| 1 m | 370 m | 370 m | 1,543 m | 1,543 m |
| 1.5 m | 406 m | 406 m | 1,668 m | 1,668 m |

## Recovering a meeting without prescribing its location

Start outside the uncertain part of the channel. Project the model lines from 216 toward their next junctions, 102 along 264, 217 along 265 and 219 along 268. Use three sets of targets. One uses points 600 m from 216 along each drawn axis, a second uses 900 m and a third uses all three neighboring junctions. For every target take the closest point at least 1.5 m deep within 200 m. None of the surface samples or field observations selects an arm.

Compute shortest distances from each anchor to every connected grid cell. Find the cell minimizing the sum of the three distances. For three anchors this gives a minimum-cost connecting tree. A tree has a unique joining point where the paths to those three anchors first separate, so its cost is at least this sum. Joining the three shortest paths there attains that lower bound. Verify that no arm interiors share a cell. A geometry like this does not assign width or storage to the channels.

For the length test every edge costs its length. For the depth-weighted test multiply length by the mean of the endpoint depths to the power minus five thirds, evaluated separately at the two ends. The power favors deep paths using the wide-section Manning conveyance dependence. It is a route preference, without inferring roughness, discharge or water level gradients. Score neither choice by how well it fits a station.

At the 1 m threshold both masks give the same two meetings for all three destination sets. Both lie northwest of the archived junction. The shortest connection moves it 164 m and the depth-weighted one 107 m. Allowing any depth gives movements of 170 and 107 m respectively. None of the arm paths touches the study edge. The original position is 622382 E, 4208802 N in NAD83 UTM zone 10N.

| At least 1 m deep | Meeting location | Distance to near 264 probe | Distance to deep 264 probe |
|---|---|---:|---:|
| Shortest | 622260 E, 4208910 N | 61 m | 168 m |
| Favor deep beds | 622300 E, 4208870 N | 40 m | 141 m |

The distances measure each arm's closest approach to the earlier 200 m probes. Even the depth-weighted solution follows the **northern** waterway. It does not use the southern deep point as an immediate connection. The depth-weighted routes to the next nodes measure 2,893 m along 264, 1,335 m along 265 and 2,785 m along 268. Model lengths are 2,492, 1,212 and 2,513 m. They remain unchanged. The archive has node and channel identifiers. It does not establish a surveyed flow split between the parallel waterways.

## Can the two passages substitute for one another?

At each of the two wet strip anchors draw a cut perpendicular to the archived axis. The cut includes only the connected wet cells within 10 m along the channel of its anchor. Compare the least-distance meeting with each cut excluded separately, then both, keeping the three far destinations fixed. Switch only which cells the geographic search can use. The tests close no gates or hydraulic channels.

| Excluded crossing at 1 m | Total length of three paths | Meeting distance from 216 | Passage used by 264 |
|---|---:|---:|---|
| Neither | 6,901 m | 164 m | Northern |
| Southern only | 6,901 m | 164 m | Northern |
| Northern only | 7,362 m | 498 m | Southern |
| Both | 8,846 m | 1,473 m | Neither |

Removing the southern section alone leaves all three shortest paths unchanged in length. Removing only the northern section moves the three-way meeting and adds 461 m of total path. The southern waterway can act as a bypass. With both excluded, a much longer route through the broader network still connects the three destinations. If very shallow water is allowed, excluding the north alone moves the meeting 1,284 m away, onto another alternative. The two shoreline choices agree on these lengths. Geometry alone cannot determine discharge on the longer route.

### Which arm limits the network depth?

The loop remains wet across both endpoints at a 1.5 m threshold. Yet all twelve three-arm tests at that threshold lose their common connection. The first exclusion check failed because it expected a meeting in every case. Preserve the failed connections explicitly and test the maximum connected depth separately using four-neighbor components. The wet corner rule means allowing diagonals would leave the connected sets unchanged.

The [limiting depth check](shoals.json) finds that **268 is the limiting arm**. At the 600 m anchors 264 and 265 share water at least 2.29 m deep. Requiring a route to 268 lowers that limit to 1.13 m. Letting each target move 100 m does not change the limit. At the 900 m anchors the same 1.13 m limit applies. The full set of next nodes connects at 1.24 m over the broader network. The two masks agree.

A permitted long detour can conceal a shallower local connection. Restrict the search to within 1.2 km of node 216 for the 600 and 900 m anchors. The limiting depth now drops to about **1.01 m** on routes involving 268. On representative shortest paths at that threshold, the closest limiting cells are 175 m from the original junction toward 264 and 226 m for the 265 connection. These are examples of where passage narrows in depth. Grid spacing and elevation uncertainty preclude interpreting centimetres as measurement accuracy.

## What did the bearings change at Holland Cut?

Use the [previous momentum experiment](../delta_franks_momentum_20261230/README.md) and keep the original simulated flows and end-cell areas. Replace only the outward directions, measured from the inferred wet junction to points 100 m along its three arms. For the far destinations check 200 m as well. Use mapped water at least 1 m deep. Only connected, uncensored branches supporting both approach distances are eligible. Use no concentration to choose a turn. Weight incoming alignment by discharge squared divided by the current hydraulic area. Exchange equal volumes of source water between receivers without altering any port discharge or external export on that step. Apply the balancing pool transfer at every transport substep.

All three anchor sets give identical steering matrices for each cost at 100 m. The eight registered path and bearing combinations yield four distinct matrices. Repeat each distinct calculation once on each date, with the same matched data. The table below shows how often the current from 265 is preferred over 268 when both supply 264 and the pool together. This is a fraction of time, independent of how large the resulting water exchange is.

| Basis | Turn from 265 | Turn from 268 | Time favoring 265 across the starts |
|---|---:|---:|---:|
| Original axes | 18.6° | 65.9° | 100% |
| Shortest, 100 m | 58.0° | 59.3° | 97.2 to 97.8% |
| Shortest, 200 m | 52.1° | 65.6° | 100% |
| Favor deep beds, 100 m | 32.1° | 77.6° | 100% |
| Favor deep beds, 200 m | 32.5° | 70.6° | 100% |

The near tie between turns for the 100 m shortest path still favors 265 because the solved incoming momentum differs. The four alternatives reduce gross delivery toward Holland by 0.21 to 1.80 tonnes across the cases relative to the original solver. This counts all paths and repeated tidal visits.

All 17,745 quarter-hour [optical measurements](../delta_mud_clock_20261230/README.md) remain, including the sparse and extreme values. The three replays begin in 2026 on October 18 and November 2 at 08:00 UTC for 336 hours and November 19 at 12:00 UTC for 332 hours. Holland has 3,892 measurements and 3,682 support the centered comparisons within 25-hour blocks containing at least 90 readings. Old River contributes no October readings and has limited data for the second start. These are retrospective sediment estimates calibrated from field turbidity. No instrument measures the flow split here.

Require lower mean absolute error (MAE), root mean square error (RMSE) and centered squared error at Holland on every date. Both five-site error averages must fall overall and each week. Both errors must also fall across the other four gauges overall. Average available starts within a station before averaging stations. No full site-period error may rise by more than one percent. Compare every treatment with the original model. Include the earlier hydraulic rule using the archived directions to check whether moving the bearing itself helps.

The first three columns give Holland RMSE. All columns use estimated mg/L. The extra digits identify the direction of small numerical changes. Actual field precision is lower.

| Directions | Oct 18 | Nov 2 | Nov 19 | Five MAE | Five RMSE | Four MAE | Four RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 1.79536 | 3.77034 | 3.12073 | 3.502097 | 6.261362 | 3.782146 | 7.102833 |
| Original axes with momentum | 1.79282 | 3.76593 | 3.11519 | 3.501293 | 6.260468 | 3.781970 | 7.102757 |
| Shortest, 100 m | 1.79476 | 3.76924 | 3.11925 | 3.501901 | 6.261138 | 3.782113 | 7.102819 |
| Shortest, 200 m | 1.79418 | 3.76826 | 3.11805 | 3.501721 | 6.260938 | 3.782069 | 7.102798 |
| Favor deep beds, 100 m | 1.79272 | 3.76576 | 3.11498 | 3.501260 | 6.260429 | 3.781958 | 7.102748 |
| Favor deep beds, 200 m | 1.79305 | 3.76632 | 3.11567 | 3.501365 | 6.260545 | 3.781985 | 7.102762 |
| Latest reading | 0.55636 | 0.82277 | 0.50626 | — | — | — | — |

All four distinct wet direction tests passed against the fully mixed control. Only the depth-weighted 100 m case also passed the same [incremental checks](previous.json) against the previous model-line momentum rule. In that comparison it improved both errors at 13 of 14 observed station periods. The extra five-site RMSE reduction was only 0.000039 mg/L, far too small to establish the correct connection by looking at station error alone. The latest reading still did much better at Holland.

**Decision.** Leave model settings unchanged. Test two junctions on the northern approach and a southern bypass as a connected loop, with the shallow 268 entrance modeled separately. Require continuity, avoid assigning the same volume or bed to both routes and check flow directions independently. The possible passage of sediment around the loop deserves a hydraulic test before changing the public geometry.

## Replication

Use the same trusted inputs and current native extension. From this directory, set INPUT to the terrain and model geometry archive folder, W to trusted water caches, OBS to the CDEC cache, PREVIOUS to the earlier momentum output directory and OUT to a new empty folder. Use only verified serialized water caches.

```sh
export PYTHONPATH="$PWD/../delta_franks_momentum_20261230:$PWD/../delta_franks_routes_20261230:$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python connection.py "$INPUT" "$OUT"
cmp tree.json "$OUT/tree.json"
python shoals.py "$INPUT" "$OUT"
python exclusions.py "$INPUT" "$OUT"
python draw_channels.py "$INPUT" "$OUT"
mkdir -p "$OUT/control"
for day in 10-18 11-02 11-19
do
    python ../delta_holland_paths_20261230/paths.py "$W" "$OUT/control" "$day" 7
    python wet216.py "$W" "$OUT" "$day"
done
python assess216.py "$OUT" "$OBS" "$PREVIOUS" "$OUT"
python relative216.py "$OUT"
for name in previous.json shoals.json exclude.json routes.png routing.json results.json summary.json
do
    cmp "$name" "$OUT/$name"
done
python check_channels.py
```

The [wet tree data](tree.json) report grid paths as row and column within the study window defined in connection.py. Meeting positions use NAD83 UTM zone 10N. Each test key gives path cost, depth threshold and destination distance or end. The [cut results](exclude.json) list the removed cells and routes. The [steering report](routing.json) lists the two turns toward 264 for 265 and 268 respectively. The [site comparison](summary.json) uses positive changes for losses. The [full evidence](results.json) contains individual paired checks, signed transfers and all sediment budgets. A case with an identical alignment matrix reuses its first calculation on that date and records the matching name.

Eighteen new replays include three complete controls, three no-transfer checks and twelve distinct treatments. Control and no-transfer results reproduced the archived channel fingerprints and scores. The largest relative sediment discrepancy remained below four parts per billion. All ten targeted tests passed. The map and seven JSON evidence files regenerated identically.
