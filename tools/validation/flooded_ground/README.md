# Flooded ground: the land beside the water, overtopped (#125)

In 1.0 the map draws land below the water's level as flooded, but the model does not route water onto it. Now the ground beside the network is a flooded-area block (docs/contract.md, `flooded-area`). It takes water only once the level outside is over its bank, and the network carries on with it.

## The maths (model-wide)

- **Banks.** A block's breach may stand on a bank: each face has a crest, and its sill is the higher of the crest and the cell's bed. Water crosses as a broad-crested weir (Henderson 1966, ref:henderson1966): critical over the crest, `q = sqrt(g) (2 h1/3)^(3/2)`, until the low side is above two thirds of the head; above that it is drowned, `q = h2 sqrt(2 g (h1 - h2))`. The two meet at the critical depth. No loss coefficient is taken: this is the ideal flow, listed as an assumption. A face passes no more in a step than would bring its cell halfway to the level outside. Code: `fdmr_math::shallow2d` (`weir_flow`, `Breach::crest`).
- **Dry until overtopped.** Ground behind a bank starts dry: only cells joined to the outside through sills below the level are filled (`Grid::at_rest_through`). A block that is dry, with the water outside below every sill, takes no steps and costs nothing.
- **In the network.** A breach given a flow (the network's corrector) shares it among the bank's faces by what each would pass at the node's level. Dry ground receives exactly what the network gave (`a_flow_given_over_a_bank_reaches_dry_ground_whole`).
- **Checks** (the register's, `saint-venant-preissmann`):
  - the weir law at both limits and its continuity;
  - ground staying dry below its crest;
  - an overtopped bank filling the ground by exactly the water it passes;
  - a river over its bank in a network: the water budget closes, and the flood's peak downstream is lower;
  - banks found on synthetic ground with their crests;
  - ground in a network, flooding only over its bank.

## The ground (region data)

Each area is listed in `regions/<id>/ground.toml` and built by `python -m fdmr_runner.ground_build` into `regions/<id>/ground/<name>.json`:
- **The ground:** USGS 3DEP's bare earth (ref:usgs3dep_image) on cells of about 3.3 m (`ground_build.CELL_DEG`). A levee's crest is a few metres wide: on 11 m cells four of New Hope Tract's crests read 0.8 to 1.4 m below 3DEP's own at 1 m, on 3.3 m cells within 0.05 m (30 Nov 2026).
- **The network's water (#164):** the open water USGS NHD High Resolution draws as outlines (ref:nhd; rivers, canals, bays, lakes, reservoirs; not its inundation areas or marshes), the pieces of it lying within 50 m of DWR's channel lines (on true ground the lines lie on their water). A ditch or pond inside a tract, cut off by its levee, is not the network's. The Rhine-Meuse would take TOP10NL's water (`ground.toml` `water`).
- **The area:** the ground joined to a seed below a level `top`, without crossing the network's water.
- **Its cells:** about 100 m, each bed the mean of the area's ground in it.
- **Its banks:** from each edge face, the walk goes outward until most of a step is the network's water, and on 30 m (`INTO_WATER_M`), since an outline can cover a levee's water side. The crest is the lowest way across: of the lines of ground cells running from the area's own ground to the water, the lowest of each line's highest ground. A breach narrower than the face is so taken as the face's width. The face takes the nearer end node of the channel nearest that water.
- **Manning's n:** 0.035, Chow's normal value for floodplain pasture with high grass and for mature row crops (range 0.025 to 0.050; ref:chow1959, as the HEC-RAS manual reproduces it, ref:usace2025hecras).

**Why the banks were wrong in #125: 3DEP's ground was stretched north-south.** The 3DEP image service keeps its pixels square in degrees. Asked for cells square on the ground (longer east-west than north-south in degrees), it widened the box north-south about its middle and handed back other ground. Each row came from a place off by about a fifth of its distance from the grid's middle (1 - cos 38°, the cells' east-west over north-south in degrees): 40 rows off at 200 rows from the middle of a 1700-row grid, measured, and 180 rows (2 km of 11 m cells) at its edges. McCormack-Williamson Tract's block of #125 was built on a grid of 1100 rows: the South Mokelumne's levees at 38.215 N stood 1.3 km east of where a small request centred on them puts them. So:
- "DWR's grid lines lie up to about 150 m off their channels" was this error: on correct ground DWR's lines and NHD's water both lie on the rivers;
- New Hope Tract's crests of 0.02 to 0.49 m and the -1.7 m crest south of it were ground beside the levees read as banks;
- the "lowered north-east corner" of McCormack-Williamson Tract was such ground too.

`fdmr_adapters.usgs3dep` now asks on cells square in degrees and takes the rows onto the cells asked for. The flood map's land (`regions/sf-bay-delta/flood_land.json`, `fdmr_runner.flood_build land`) was fetched the same way and must be rebuilt.

**McCormack-Williamson Tract** (the first area), between the Mokelumne below the Cosumnes and Snodgrass Slough:
- 439 cells of 100 m, 4.4 km² of ground at 0 to 1.8 m NAVD88;
- levees of 4 to 5 m, but for its north-east corner, where 3DEP shows the ground running at 1.2 to 1.7 m straight to the Mokelumne's water: the levee lowered so floods spill in;
- 114 bank faces to 8 nodes. One face beside Snodgrass Slough reads 1.4 m, where a ditch at the levee's toe inside the river's mapped width is taken for water: an error of the method, not fitted away.

## The test: February 2025

DSWx-S1, the radar water maps of #14, begin in August 2024. February 2025 is the first large flood they saw: the Cosumnes at Michigan Bar peaked at 8,240 cfs on 14 February, and the Yolo Bypass near Woodland at 81,400 cfs on 8 February (USGS daily values). The Mokelumne at Benson's Ferry (CDEC BEN, NAVD88) peaked at 3.68 m on 15 February, two metres over the tract's weir.

1. `check.py`: the tract's block alone, every bank face on Benson's Ferry's measured stage (`stage_ben.json`), 20 January to 15 March 2025, 5-minute steps.
2. `fetch_water.py` (on the runner, which holds the Earthdata token): the radar's passes over the north Delta.
3. `check.py --water`: the tract's water extent against the radar's, pass by pass: water area, hits, misses, false alarms and the critical success index.
4. `network.py` (on the runner; `network.json`): our solver on DWR's historical inputs, with and without the ground. It reports the tract's water, our level at the weir's node against Benson's Ferry, and the channels whose daily flow changed most.
   - **It runs 15 January to 21 March 2024, not February 2025.** DWR's historical inputs end in December 2024 (ref:dwr2026dsm2input). A run for 2025 stopped at once on a daily island diversion that held no values.
   - 2024 is the latest flood inside the inputs, and the nearest to February 2025's: Benson's Ferry rose over the weir to 2.5 m (7 February), 2.8 m (21 February) and 3.3 m (4 March), against 3.7 m in 2025 (`stage_ben_2024.json`).
   - The radar's maps begin in August 2024, so this run is not scored against them.

The forced run takes about 6 minutes, so CI does not rerun it; `check.py --check` compares a rerun with `results.json`.

## Results

### 29 November 2026: the forced run against the radar (`check.py`, `results.json`)

**The model.** Every bank face takes Benson's Ferry's stage.
- The tract fills through its weir as the Mokelumne rises over it: 0.6 km² under water on 20 January (stage 1.5 m), the whole 4.4 km² from 25 January (1.9 m).
- At the peak (3.68 m, 15 February) it holds 12 million m³. On 14 February alone it takes in 4.4 million m³, 51 m³/s averaged over the day.
- It drains back to 3 to 4 million m³ by the end of February.

**The radar** (OPERA DSWx-S1, 30 m), per pass over the tract's 439 cells:

| Pass (UTC) | Radar water km² | Model water km² | Hits | Misses | False alarms | CSI |
|---|---|---|---|---|---|---|
| 2025-01-26 02:00 | 3.31 | 4.32 | 332 | 0 | 101 | 0.77 |
| 2025-01-31 02:08 | 3.25 | 4.08 | 324 | 2 | 85 | 0.79 |
| 2025-02-07 02:00 | 3.40 | 4.38 | 341 | 0 | 98 | 0.78 |
| 2025-02-12 02:08 | 3.41 | 4.38 | 342 | 0 | 97 | 0.78 |
| 2025-02-19 01:59 | 3.23 | 4.38 | 324 | 0 | 115 | 0.74 |
| 2025-02-24 02:08 | 3.33 | 4.36 | 334 | 0 | 103 | 0.76 |
| 2025-03-03 02:00 | 0.00 | 4.21 | 0 | 0 | 422 | 0.00 |
| 2025-03-08 02:08 | 3.22 | 4.28 | 323 | 0 | 106 | 0.75 |
| 2025-03-15 02:00 | 3.37 | 4.32 | 338 | 0 | 95 | 0.78 |

(Every pass is in `results.json`.) On 3 March the radar read no water anywhere on the tract, against 3.2 km² on the passes either side: a pass the radar got wrong, kept as it is.

**What this does and does not test.** The radar sees the tract as water on every pass, 2.8 to 3.4 km² of its 4.4. That includes the dry reference, September to November 2024, and the winter of 2025-26.
- **The tract is open water all year.** Since its restoration it is tidal, through openings below the tide, so the agreement in February says the model has the tract wet, not that its weir works.
- **The false alarms are the same 100 or so cells on every pass:** the tract's higher ground and marsh, which the radar does not see as open water.
- **DWR's Delta grid has no water there at all** (no reservoir, no channel): a gap in the published model's network (#163).

**No ground beside the north Delta's network flooded over a bank in February 2025, as the radar saw it.** Against the dry reference, the new water in the box was:
- 7.6 km² before the flood (19 to 31 January);
- 5.7 km² at the Yolo Bypass's peak (7 to 12 February);
- 8.4 km² after Benson's Ferry's peak (19 to 24 February).

Almost all of it is field-sized patches of 0.3 to 0.5 km² on Staten Island, wet before the flood came: fields flooded on purpose in winter. Patches new after the peak and dry before it come to 0.05 km² at most, none beside the network. A patch of 1.3 km² near Snodgrass Slough (38.297 N, 121.504 W) that was wet in January 2026 had turned wet in December 2025, before that winter's high water, and stayed so: a new wetland or managed flooding, not a flood.

**The radar on the Yolo Bypass's floor** (38.33 to 38.47 N, 122 km² round the Toe Drain):
- 3 to 7 km² of water in the dry autumn;
- 3 to 4 km² from 7 to 19 February 2025, while the bypass carried up to 81,400 cfs;
- 27 km² on 24 February.

DSWx-S1 misses most of a flowing, vegetated floodplain. It is a sign to look at (#14), not a measure of a bypass flood's extent.

So the test #125 asked for, the model against a real flood the radar saw over ground beside the network, cannot be made with this flood: none happened there that the radar can see. What can be judged is below (the negative check), and in `network.py`'s run on the runner.

### The negative check: tracts the radar saw stay dry

The radar saw no tract beside the network flood over a bank, so the model must not flood one either at this flood's peak. Benson's Ferry reached 3.68 m. Blocks were built the same way for the tracts round McCormack-Williamson. None is in `ground.toml`, because the method fails here:

| Seed | Area | Nodes | Lowest crests found |
|---|---|---|---|
| New Hope Tract (38.225 N, 121.465 W) | 19.8 km² | 257-262, 275 | 0.02, 0.14, 0.49 m, then 2.8 m and up |
| South of it (38.205 N, 121.475 W) | 2.6 km² | 262, 275 | -1.7 m |
| North of the tract (38.270 N, 121.450 W, below 3 m) | 2.5 km² | 253-258, 446, 449 | 2.2 m and up |
| Beside Snodgrass Slough (38.285 N, 121.505 W) | 0.6 km² | 453, 454 | 3.4 m and up |

The low crests are false: DWR's channel lines, buffered to their widths, lie over these tracts' own low ground, and that ground is taken for the water past a bank. With them, New Hope Tract would flood at the tide's level, which the radar plainly did not see.

**The method's bank finding does not stand on its own.** It needs the water mapped where it is, not where DWR's schematic lines lie, or the levees' measured crests.
- The radar's own permanent water was tried as the water: pixels wet on at least 80% of the 19 dry-autumn passes. It mapped McCormack-Williamson Tract as water, as it is, but it misses channels narrower than its 30 m pixels, so tracts leaked through them.
- Mapped water polygons (USGS NHD High Resolution) or a levee crest survey would serve. That is #164.

The McCormack-Williamson block's crests were checked by eye against 3DEP's profiles: levees of 4 to 5 m, the north-east corner at 1.2 to 1.7 m. Two of its faces are known wrong: the 1.4 m face beside Snodgrass Slough (a toe ditch), and the 0.8 m face at its east tip. 3DEP's water inside the tract runs to the river there, perhaps the restoration's opening.

### 29 November 2026: the network run, 15 January to 21 March 2024 (`network.py`, `network.json`)

Our solver on DWR's historical inputs, with DWR's gates operated by DWR's rules, 5-minute steps, run twice: once as DWR's network is, once with McCormack-Williamson Tract's block on its 114 bank faces, each on its own node's level. On the runner (runner_jobs_14, main 7a676aa) it took 99 s without the ground and 774 s with it.

**The tract's water.**
- It starts dry. By the end of the first day it holds 3.1 million m³ over 4.2 km²: the low faces at the east tip (0.8 m) and the north-east corner (1.2 to 1.7 m) are below the tide's high water at Benson's Ferry (1.5 m that day).
- It stays wet for the whole run, 4.1 to 4.4 km², holding 2.7 to 4.9 million m³ at each day's end. As a tidal pool would, it fills and drains with each tide.
- It held most at the flood's peak: 7.4 million m³ at 18:35 UTC on 2 March. Over its banks it took in up to 221 m³/s and gave back up to 130 m³/s.
- Its water budget closes to 2,292 m³: what it holds at the end, less at the start, less what crossed its banks.

So in the network the tract is the open water the radar sees all year. That depends on its two low faces, which are the method's least certain (above).

**Our level at the weir's node (257) against Benson's Ferry's measured stage** (`stage_ben_2024.json`):

| | Peak, model | Peak, measured | Mean difference | RMS difference |
|---|---|---|---|---|
| DWR's network | 4.40 m | 3.31 m | -0.21 m | 0.44 m |
| With the ground | 4.02 m | 3.31 m | -0.20 m | 0.40 m |

The ground takes 0.38 m off the flood's peak at the gauge and a tenth off the RMS difference. The model is still 0.7 m over the gauge at the peak, though 0.2 m low over the run as a whole: #175.

**The channels whose daily mean flow changed most** with the ground (`network.json`):

| Channels (DWR's) | Where | Largest change | On | Mean without |
|---|---|---|---|---|
| 335, 336 | the Mokelumne along the tract's east side | -89 m³/s | 2 March | 59 m³/s |
| 330, 331 | the Snodgrass Slough side, west of the tract | +77 to +90 m³/s | 2 March | 2 m³/s |
| 333 | the cut between the two at the tract's south end | +67 m³/s | 2 March | -23 m³/s |
| 332 | below the tract on its west side | +23 m³/s | 2 March | 24 m³/s |
| 357 to 360 | the river south of the tract, to 38.18 N | +15 m³/s | 3 March | 38 m³/s |
| 437, 441 | Suisun Bay | -17 m³/s | 19 February | 1,760 to 1,840 m³/s |

**At the flood's peak the tract carries the flood across itself.** On 2 March about 90 m³/s, as a day's mean, leaves the Mokelumne on its east side and comes out on its west side. The river below takes 15 m³/s more the next day, as the tract drains. In Suisun Bay the change is 1%. Nothing else in the network changed by more than that.

**Verdict on #125.** The ground beside the water becomes water once the level outside is over its bank, and the network carries on with it:
- the maths: a weir over each bank, ground dry until it is overtopped;
- the region's data: the ground and its banks, from USGS 3DEP;
- the network's flows change downstream, and the flood's peak at the gauge is lower, nearer the measured.

What is not done goes to 3.0:
- salinity and particles through the ground (#174);
- a test against a real over-bank flood the radar saw: none happened beside the network in February 2025, and the tract is tidal water all year (#163);
- banks for the other tracts (#164);
- the rest of the flood's misfit at Benson's Ferry (#175).

## What follows

- **McCormack-Williamson Tract is open water all year** in the radar, and DWR's grid has nothing there: a tidal pool missing from the network (#163).
- **Bank finding from mapped water or measured crests**, then the tracts beside the network as blocks (#164).
- **DSWx-S1 misses water flowing over the bypasses' vegetated floodplains** (above). A flood's extent there needs another map, such as optical passes on clear days after a peak (DSWx-HLS).
- **The ground is not in the published model:**
  - the Delta's published flows are still HYDRO's (#126);
  - a tidefile, which QUAL, our transport block (#124) and the published fields read, cannot carry a 2D block (fdmr_plugins.dsm2.tidefile);
  - so salinity and particles on flows with flooded ground need transport that reads our solver's records directly. The block's cost also needs cutting: 774 s against 99 s for the 10-week run (#174).
- **Our level at Benson's Ferry is 0.7 m high at the March 2024 flood's peak**, even with the ground (#175).
