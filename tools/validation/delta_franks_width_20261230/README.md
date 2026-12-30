# Why a narrow channel can look wide at Franks Tract

The [earlier edge experiment](../delta_franks_edge_20261230/README.md) showed that separate shallow deposits could reduce the mud pulse at Holland Cut but left too little terrain on the channel side. Here the question is where the water actually lies. Two center points on the southern route run across higher ground, and much of the width counted on the outer banks extends into open storage.

![Wet widths and routes along the southern edge of Franks Tract](channel.png)

## Check the banks before assigning areas

Use the archived axes and [sources of terrain and mapped water](../delta_turner_maps_20261230/README.md). Take a tangent over 60 m at the midpoint of each existing hydraulic cell. Sample every 10 m on the perpendicular from 600 m on one side to 600 m on the other. Measure to the first dry point in each direction from the nearest wet sample. If the axis is dry, flag it and record the signed shift. Retain the whole wet span including the sample width. A span ending at the search boundary is only a lower bound. A wide section that runs into the tract cannot tell us how much water belongs to either store.

No width from the solver enters the terrain measurement. Compare it afterward to the interpolated top width of the two archived end sections. Repeat at zero NAVD88 and at each location's 10th, 50th and 90th percentile simulated stages across the three replays excluding warmup. They average approximately 1.13, 1.61 and 2.02 m. The channel model supplies these stages. The checks describe where a level would encounter ground without establishing whether the model got the level right.

| At 0 m NAVD88 | 121 east | 264 south |
|---|---:|---:|
| Midpoints | 8 | 12 |
| Dry at the axis | 0 | 2 |
| Terrain narrower than hydraulic width | 2 | 7 |
| Search ended before a bank | 5 | 4 |
| Narrower at the median stage, terrain alone | 1 | 2 |
| Narrower at that stage, with mapped water | 2 | 4 |

At zero both water masks agree on those counts. Points 7 and 12 on 264 are dry under both masks at zero and at the median modeled stage. At zero the nearest wet ground is 20 and 60 m away in the terrain profile. Adding the shoreline mask makes the first offset 30 m. The second is near the archived far endpoint. At point 1 only 80 m is wet versus 218 m in the section table. On the east side, points 2 and 3 span 160 and 170 m versus 182 and 213 m. These widths use the nearest raster sample, with no correction for subcell banks, bridges, dredging, vegetation or water trapped behind a levee.

## A channel footprint can move toward wet ground

Project the 10 m terrain pixels onto the nearest of all archived river axes, within one interpolated top width of the center. Cut at the end normals and assign each pixel to one longitudinal cell. Start at the nearest point in its largest four-connected wet patch and grow toward the nearest available ground. Stop at the hydraulic footprint for that cell rounded to full 100 m² pixels or when that patch runs out. This admits an asymmetric cross section without reaching across dry ground to fill a quota. Independent cells can still be disconnected along the channel. The hydrograph and the original water remain fixed.

Reserve the pool using the [survey-derived 12.60 km² area](../delta_franks_edge_20261230/bounds.json) and 18.9 million m³ volume below zero. Derive the nominal depth break as their ratio, about 1.50 m. Use the same opening hull, broad wet core and depth-dependent distance as before. Compare letting the pool claim ground first with allocating the two channels first. Repeat with and without the mapped shoreline. Keep the allocation and width measurements separate. The latter do not use a channel quota.

| Archived axis and mapped shoreline | Area on 121 | Volume on 121 | Area on 264 | Volume on 264 |
|---|---:|---:|---:|---:|
| Channels first | 92.2% | 102.8% | 86.9% | 99.5% |
| Pool first | 52.9% | 68.7% | 55.4% | 81.3% |

All percentages use the hydraulic section tables at zero. The earlier work also reported fractions of a fixed nominal width. These denominators differ. The channel-first allocation on 264 uses 89,400 m² beyond a centered half-width. Even so the first and last cells retain only about 29 and 32% of their hydraulic areas. Removing the shoreline limit gives 87.1% of the 264 footprint overall. The two mapped allocations put 251,000 and 45,400 m² of assigned channel bed within 25 m of the [2018 pool sounding centers](../../../regions/sf-bay-delta/bathymetry/franks_tract.json). These centers indicate survey coverage only. They cannot assign ownership.

## Can the path stay wet?

For each branch, search wet pixels within one archived nominal width. Snap the endpoints to the nearest wet pixel center. Use horizontal or diagonal steps with no diagonal crossing of dry corners. Compare the shortest path and a second path that minimizes distance weighted by inverse depth to the 5/3 power. The latter favors higher conveyance per unit width. It does not solve for momentum.

The far end of 264 moves **68.7 m** to reach a wet pixel. Both paths deviate by as much as 219 m from the archived trace. The deeper route crosses a minimum 0.43 m of water at the zero cut, while the shortest path crosses just 0.04 m. The corresponding routed lengths are 2,944 and 2,863 m. The drawn path measures 2,836 m, while the model uses a 2,492 m hydraulic length. Stair steps on the 10 m grid can lengthen a route. Neither test changes solved channel length, momentum or network endpoints.

On 264 the deeper and shorter paths recover 79.0% and 81.3% of the section area with channels first on mapped water. A wet route by itself does not supply missing bank geometry. Assigning a new axis changes relative distance to the other waterways and the available area per longitudinal cell.

### Is the connection itself missing?

The [endpoint check](junction.json) puts node 216 at the meeting of 264, 265 and 268. The archived traces share the node exactly. Its terrain pixel is +2.01 m NAVD88, outside the mapped water. At zero the nearest wet terrain lies 68.7 m away. At a median 1.61 m it lies 48.6 m away, or 50.4 m with mapped banks.

Probe each incident arm at 100 and 200 m along its trace from this node. Move each probe to the nearest wet pixel within a nominal channel width. In all four level checks, under both masks, the nearest candidates for all three arms lie in the same four-connected wet patch within 300 m of the node. The same holds at 1 km. The three offsets at zero for the 100 m probes on 264, 265 and 268 are 56.6 m, 15.0 m and 4.3 m. A dry junction coordinate can coexist with connected nearby water. The check does not identify the correct mouth, sill height, flow coefficient or tidal exchange rate. Do not sever the model connection on the evidence of one pixel.

## Bounded storage tests

For the primary treatment give a shallow bed a separate inventory only if both allocation orders and both water masks agree about the exact cell. Only wet pixels assigned to the same branch and longitudinal cell in all four calculations survive. Test mapped channel priority and mapped pool priority independently. In a stricter comparison omit even the agreed pixels near the 2018 survey bins. Apply the same agreement rule to each alternative route. These last two routes were registered after observing the dry midpoints. They remain diagnostics of the same boundary question.

Use the previous [separate bed exchange](../delta_franks_shelf_20261230/mud.py) and [strict area cap](../delta_franks_edge_20261230/margin.py). Keep a single stock for cells with fewer than ten samples or one depth class. Preserve total water and divide the discharge by local conveyance to estimate the change in shear. Separate the deposits, limit entrainment to each patch's supply, and remix suspended sediment across the channel every five minutes. Cap each patch fraction using the maximum water surface the cell attains in that replay so that even at high stage the protected area does not exceed the surveyed shallow support. The maximum uses later simulated states. This test does not issue forecasts.

Use [the same CDEC archive and optical conversions](../delta_mud_clock_20261230/README.md), with the original latest-reading benchmarks and fixed station set. Keep all 17,745 matches including sparse readings and extremes. Holland Cut contributes 3,892. Remove means in complete 25-hour blocks with at least 90 paired quarter-hour readings to score faster variations on 3,682 Holland matches. Compare full and weekly errors after first averaging the available starts by station, then weighting stations equally. The three replays begin at 08:00 UTC on October 18 and November 2 and noon UTC on November 19, 2026. The first two cover 336 hours and the last 332 hours. Old River lacks October data and has limited November 2 support. Turbidity readings are optical estimates of sediment with local calibrations. No direct suspended sediment or bed inventory samples establish the process.

## A local gain with a mixed result elsewhere

The first three numbers are Holland Cut root mean square errors in estimated mg/L. The last two are equally weighted gauge errors. The control uses the previous bed physics on the same water. Station results, including every regression, remain in the [comparison data](summary.json).

| Treatment | Oct 18 | Nov 2 | Nov 19 | Five-site MAE | Five-site RMSE |
|---|---:|---:|---:|---:|---:|
| Original | 1.795 | 3.770 | 3.121 | 3.502 | 6.261 |
| Agreed pixels | 1.565 | 3.352 | 2.691 | 3.416 | 6.193 |
| Channel first | 1.382 | 2.993 | 2.351 | 3.349 | 6.138 |
| Pool first | 1.501 | 3.231 | 2.571 | 3.393 | 6.174 |
| Agreed outside survey circles | 1.577 | 3.373 | 2.719 | 3.422 | 6.197 |
| Deeper route | 1.635 | 3.480 | 2.846 | 3.443 | 6.215 |
| Shortest wet route | 1.492 | 3.216 | 2.552 | 3.390 | 6.171 |
| Last Holland reading | 0.556 | 0.823 | 0.506 | — | — |

The agreed treatment lowered Holland's errors 12.8%, 11.1% and 13.8%. It protected approximately 48,000 m² on 121 and 49,600 to 49,700 m² on 264. Simulated shallow deposits increased by 57 to 85 tonnes and 38 to 60 tonnes respectively. The model's weak 745-minute component still arrived roughly 159 to 250 minutes late.

All six met the registered station limits, including both weeks and the centered 25-hour comparison. For every treatment, however, only five station periods improved on both measures. Eight worsened and one was mixed. The primary test's largest deterioration was 0.470% in Old River root mean square error on November 2. Turner Cut changes were under 0.003%. Treat such small changes cautiously.

As a separate check on concentration of the gains, average the four remaining stations in the full-period by-site results. Without Holland, mean absolute error fell from 3.782 to 3.758 mg/L, largely due to Old River. Root mean square error rose from 7.103 to 7.107. All six tested treatments increased that four-station measure. None passed the spatial accounting rule for both channels, and the latest reading still beats them at Holland.

**Decision.** Keep the original model. Resolve the two low-water paths along the southern bank and check the actual opening near 216 before assigning a continuous shallow store. Next compare lateral exchange and the dominant suspended load independently. The gains at Holland alone do not establish transfer to another reach.

## Reproduce

Start in this directory in the trusted local model environment with the corrected native library first on the Python path. Set INPUT for the original geometry and terrain archives, OBS for the frozen CDEC archive, W for the three water caches and OUT for an empty writable folder. Only load trusted hydraulic inputs. The [earlier study](../delta_franks_edge_20261230/README.md) gives the prerequisites. The simulation intentionally reads the checked-in geometry after its receipts and profiles compare equal.

```sh
export PYTHONPATH="$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python width.py "$INPUT" "$W" "$OUT"
python routes.py "$INPUT" "$W" "$OUT"
python junction.py "$INPUT" "$OUT"
python support.py "$OUT"
python map_width.py "$INPUT" "$OUT"
for name in geometry.json deep.json short.json support.json junction.json channel.png
do
    cmp "$name" "$OUT/$name"
done
mkdir -p "$OUT/control"
for day in 10-18 11-02 11-19
do
    python ../delta_holland_paths_20261230/paths.py "$W" "$OUT/control" "$day" 7
    python treatment.py "$W" "$OUT" "$day"
done
python support.py "$OUT" "$OBS" "$OUT"
cmp results.json "$OUT/results.json"
cmp summary.json "$OUT/summary.json"
python check_width.py
```

[Width evidence](geometry.json) lists the measurements at every location and level. [Deeper](deep.json) and [shorter](short.json) tracks use row and column indices in the same terrain window. [Accounting](support.json) separates the geometric checks from [station scores](summary.json). A positive percentage in a station-period change means larger error. [The full record](results.json) includes matched controls, issue hashes, mass ledgers and signed inlet fluxes. Shallow precedes deep in stock pairs. The acoustic bins are survey coverage rather than an independent sediment measurement. Terrain and acoustic sources may overlap.

The first route replay stopped before integration when a variable that identified a route was reused as an allocation label. The two identifiers are now distinct. The corrected geometry output and the profiles used in all replays were compared byte for byte.

Fresh runs for the agreed footprint on November 2 and the deeper route on November 19 matched the stored simulation arrays and inlet budgets byte for byte. Maximum relative sediment imbalance was below four parts per billion. The corrected native library reproduced all three original ledgers and channel hashes.
