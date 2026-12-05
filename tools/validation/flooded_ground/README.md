# Flooded ground: the land beside the water, overtopped (#125, #164), the Cosumnes's flood (#175), and salt and parcels through the ground (#174)

**4 December 2026 qualification of the historical radar comparisons below.** The former OPERA adapter confused S1 WTR with HLS classes: it accepted classes 1 and 2 as water and excluded S1 class 3 (inundated vegetation). The [official S1 specification, section 4.1](https://d2pn8kiwq2w21t.cloudfront.net/documents/OPERA_DSWx-S1_Product_Spec_v1.0.0_D-108761_RevA_2024-08-16_.pdf) defines water as classes 1 and 3; 250/251/255 are masked or missing. The version-2 adapter preserves original WTR pixels and source provenance, excludes old tiles from live summaries, and refetches them before reuse. Old binary-only mosaics, including `water_125.npz`, cannot be repaired from their pixels; `check.py` now rejects them. Historical scores remain recorded evidence under the old interpretation and require a new acquisition/replay before being treated as current validation. Class 0 may include land-cover masking, so even corrected classified non-water is not certain dry ground or evidence of no flooding beneath vegetation. The new adapter does not by itself establish flood depth, hydraulic connection or storage volume.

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

`fdmr_adapters.usgs3dep` now asks on cells square in degrees and takes the rows onto the cells asked for. The flood map's land (`regions/sf-bay-delta/flood_land.json`, `fdmr_runner.flood_build land`) was fetched the same way; it was rebuilt on true ground on the runner on 1 December 2026 (cycle 2026-12-01T12:15Z, 19,626 boxes against 19,520).

**The areas** (`ground.toml`, built 1 December 2026 on 3.3 m ground):

| Area | Cells of 100 m | Bank faces | Nodes | Crests |
|---|---|---|---|---|
| McCormack-Williamson Tract | 627 | 159 | 253-256, 258-260, 449 | 3.41 to 7.27 m |
| New Hope Tract | 3,024 | 208 | 257-262, 274, 275 | 4.16 to 9.54 m |
| West of Snodgrass Slough | 75 | 31 | 254, 342, 455 | 6.43 to 8.31 m |

- **McCormack-Williamson Tract** in 3DEP's lidar is fields at about 0 to 2 m within whole levees. At 3.3 m cells the service serves CA_Sacramento_2017 (flown January 2018) there, by its own catalogue. Its levees have been breached and rebuilt since: its `works` (below) set the crests the lidar predates.
- **The Cosumnes River Preserve's lowlands**, north of the Mokelumne below the Cosumnes, were an area here (236 cells, banks of 1.2 to 2.7 m) and are taken out (below).

**Works: levees changed after the lidar was flown (#164).** An area's `works` in `ground.toml` each name a point on its levee, a length, the crest after, the date from which it stands and its source. `fdmr_plugins.flooded.ground.load` sets the crests of the bank faces nearest the point, as many as the length spans, for the works in force on a run's first day, in date order, so a later work overrides an earlier one on the same faces (`network.py` and `check.py` pass their run's first day). A Dutch dike lowered for Room for the River, or a Columbia levee set back, is one more entry.

## The test: February 2025

DSWx-S1, the radar water maps of #14, begin in August 2024. February 2025 is the first large flood they saw: the Cosumnes at Michigan Bar peaked at 8,240 cfs on 14 February, and the Yolo Bypass near Woodland at 81,400 cfs on 8 February (USGS daily values). The Mokelumne at Benson's Ferry (CDEC BEN, NAVD88) peaked at 3.68 m on 15 February, two metres over the tract's weir.

1. `check.py`: the tract's block alone, every bank face on Benson's Ferry's measured stage (`stage_ben.json`), 20 January to 15 March 2025, 5-minute steps.
2. `fetch_water.py` (on the runner, which holds the Earthdata token): the radar's passes over the north Delta.
3. `check.py --water`: the tract's water extent against the radar's, pass by pass: water area, hits, misses, false alarms and the critical success index.
4. `network.py` (`network.json`): our solver on DWR's historical inputs: DWR's network, with the ground, with the Cosumnes carried (#175), with both, and fed the forks' measured flow. It reports our level at Benson's Ferry (and McConnell) against the gauges, the ground's water, and the channels whose daily flow changed most.
   - **It runs 15 January to 21 March 2024, not February 2025.** DWR's historical inputs end in December 2024 (ref:dwr2026dsm2input). A run for 2025 stopped at once on a daily island diversion that held no values.
   - 2024 is the latest flood inside the inputs, and the nearest to February 2025's: Benson's Ferry rose over the weir to 2.5 m (7 February), 2.8 m (21 February) and 3.3 m (4 March), against 3.7 m in 2025 (`stage_ben_2024.json`).
   - The radar's maps begin in August 2024, so this run is not scored against them.

The forced run takes about 6 minutes, so CI does not rerun it; `check.py --check` compares a rerun with `results.json`.
5. `transport.py` (`transport.json`, #174): the same 2024 run with the river carried, with the tracts and without, and on each run's own water our transport block's EC (QUAL's own study inputs) and the browser's parcels, the tracts' cells among the places they go through.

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

### 29 November 2026: the negative check, tracts the radar saw stay dry (#125, on stretched ground)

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

### 29 November 2026: the network run, 15 January to 21 March 2024 (#125, on stretched ground)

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

### 1 December 2026: banks on true ground and the tracts (#164)

On true ground, with the network's mapped water, the banks stand where the levees are. The method's crests were checked against 3DEP's own at 1 m at four of New Hope Tract's levees: within 0.05 m (above).

**The negative check** (`check.py --negative`, `negative.json`): each tract alone, every bank face on Benson's Ferry's stage, 20 January to 15 March 2025. That is harder than the flood was, since the tracts' other nodes stood lower than Benson's Ferry. The gauge peaked at 3.68 m on 15 February.

| Area | Most water held | Under water at most | On |
|---|---|---|---|
| New Hope Tract | none | none | |
| West of Snodgrass Slough | none | none | |
| North of the Mokelumne (the Preserve's lowlands) | 3.5 million m³ | 2.4 km² | 15 February |

- New Hope Tract and the ground west of Snodgrass Slough stay dry, as the radar saw them: #125's false crests (0.02 m, -1.7 m) are gone.
- The Preserve's lowlands take water over their low banks: taken out the same day (below).
- McCormack-Williamson Tract: below.

### 1 December 2026: McCormack-Williamson Tract open to the tide, and the Preserve's lowlands taken out (#164)

**The runner's checks on the lidar's ground** (`check.py --write --water FILE` and `--area north_of_mokelumne`, run on the runner, live tree cccae5a):
- **McCormack-Williamson Tract**, its levees whole in the 2018 lidar: the model held no water until the flood topped 3.4 m on 15 February, then 6.02 km², full, and kept it. The radar saw 3.4 to 4.3 km² of water on every pass from 26 January to 15 March, before the flood as after it (but 0.0 km² on 3 March, a pass that saw no water anywhere on the tract). CSI 0 before the flood, 0.65 to 0.69 after.
- **The Preserve's lowlands**: the model had 0.85 to 2.0 km² under water on every pass from 7 February; the radar saw 0.0 to 0.23 km². CSI 0.12 at best.

**What keeps McCormack-Williamson Tract wet: it has been open water since January 2023.**
- In January 2023 the Mokelumne overtopped the tract's levee and breached it, then the levees on Dead Horse Cut and Snodgrass Slough breached too, and the tract filled. Reclamation District 2110 stabilised the three breaches from 6 September to 10 November 2023, and left the tract flooded (ref:rwqcb2023mwtrepairs).
- After those repairs the tract's mean lower low water was about 4.9 ft and its mean higher high water about 5.1 ft, NAVD88: a tidal range of about 0.2 ft, through the south-west levee's breach. The Mokelumne breach was built as designed (ref:dwr2023mwtaddendum).
- In 2024 DWR's restoration (Phase B) lowered the south-west levee on Dead Horse Cut to about 2.5 ft over about 1,000 ft, built a weir in the east levee and mended the west levee. Its builders report 2,400 ft of levee lowered in 2024, two weirs and much of the southern levee opened, and the tract's tides restored for good (ref:dwr2023mwtaddendum, ref:sercal2025mwt).
- Vantor's WorldView-3 image of 13 September 2025 (ref:esri_world_imagery) shows each one: open water over the whole tract, the south-west levee gone for about 330 m, the rock-faced east weir (about 275 m), the Mokelumne breach with its sediment fan inside.
- 3DEP serves the tract from CA_Sacramento_2017, flown in January 2018, before all of it. The June 2023 levee lidar (CA_FEMALevee_D23) has no data on the tract's levees: checked by locking the service to each collection at the Mokelumne breach and the south-west levee, 1 December 2026.
- No USGS or CDEC gauge was found on the tract. The documents' heights are in ft on NAVD88: where the lidar and the documents measure the same thing, they agree (the east levee's 18.0 to 20.0 ft against the lidar's 5.8 to 6.2 m; the 2017 Mokelumne breach's rock at 12.0 to 13.0 ft against 3.87 to 4.04 m).

**The fix: the works in `ground.toml`**, each placed where the image shows it:

| Since | Work | Faces | Crest (lidar's) | Source |
|---|---|---|---|---|
| 11 Nov 2023 | the Mokelumne River breach as designed, 300 ft | 1, node 258 | 2.13 m (4.04) | ref:rwqcb2023mwtphaseb, ref:dwr2023mwtaddendum |
| 11 Nov 2023 | the Dead Horse Cut breach as stabilised, 350 ft | 1, node 260 | 1.49 m (3.42): the tract's low water after the repairs, an upper bound | ref:rwqcb2023mwtrepairs, ref:dwr2023mwtaddendum |
| 1 Nov 2024 | the south-west levee degrade, 1,000 ft | 3, node 260 | 0.76 m (3.42 to 5.09) | ref:dwr2023mwtaddendum, ref:sercal2025mwt |
| 1 Nov 2024 | the east levee weir, 900 ft | 3, nodes 258, 449 | 3.38 m (5.99 to 6.09) | ref:rwqcb2023mwtphaseb, ref:sercal2025mwt |
| 1 Nov 2024 | the west levee repair, 500 ft | 2, node 255 | 4.88 m (3.41, 3.42) | ref:rwqcb2023mwtphaseb, ref:sercal2025mwt |

Phase B's dates are its in-water season's end (1 August to 31 October; ref:rwqcb2023mwtphaseb): the documents say only "in 2024".

**McCormack-Williamson Tract on its works, February and March 2025** (`check.py --write`, `results.json`; levels run in WSL fdmr-dev, 9 min 25 s with the negative check, 61 MB; hits and CSI on the runner with the radar's file, 1 Dec 2026, 9 min, over the tract's 627 cells). The tract follows Benson's Ferry's stage through the south-west degrade, within 0.1 m. Its water against the radar's at each pass (the radar's from the runner's run on the lidar's ground):

| Pass (UTC) | Radar water km² | Model water km² | Model level | Hits | Misses | False alarms | CSI |
|---|---|---|---|---|---|---|---|
| 2025-01-26 02:00 | 4.07 | 6.17 | 1.85 m | 408 | 0 | 210 | 0.66 |
| 2025-01-31 02:08 | 3.92 | 5.58 | 1.51 m | 392 | 1 | 167 | 0.70 |
| 2025-01-31 14:07 | 3.41 | 4.82 | 1.22 m | 338 | 4 | 145 | 0.69 |
| 2025-02-07 02:00 | 4.27 | 6.26 | 2.50 m | 428 | 0 | 199 | 0.68 |
| 2025-02-12 02:08 | 4.26 | 6.26 | 2.20 m | 427 | 0 | 200 | 0.68 |
| 2025-02-12 14:07 | 4.08 | 6.26 | 1.99 m | 409 | 0 | 218 | 0.65 |
| 2025-02-19 01:59 | 3.93 | 6.26 | 2.51 m | 394 | 0 | 233 | 0.63 |
| 2025-02-24 02:08 | 4.04 | 6.20 | 1.89 m | 405 | 0 | 216 | 0.65 |
| 2025-02-24 14:07 | 4.00 | 5.92 | 1.68 m | 401 | 0 | 192 | 0.68 |
| 2025-03-03 02:00 | 0.00 | 5.75 | 1.58 m | 0 | 0 | 576 | 0.00 |
| 2025-03-08 02:08 | 3.91 | 5.86 | 1.63 m | 392 | 0 | 194 | 0.67 |
| 2025-03-08 14:08 | 3.89 | 5.54 | 1.49 m | 389 | 1 | 166 | 0.70 |
| 2025-03-15 02:00 | 4.15 | 6.13 | 1.80 m | 416 | 0 | 198 | 0.68 |

- **The tract is water on every pass, as the radar sees it**, where on the lidar's levees it was dry until the flood.
- **The model has 1.4 to 2.3 km² more water than the radar sees.** DWR's addendum gives about 1,200 acres (4.86 km²) at or below the tract's mean higher high water of 5.1 ft (1.55 m), from cbec's 2022 survey; 3DEP's 2018 cells give 5.70 km² there. The rest lies at the tract's edge, where it may be emergent marsh, which the radar does not count as open water, or ground higher now than in 2018 (the Mokelumne breach's sediment fan, the restoration's fill): not told apart here. Per cell: at most 4 misses on any pass, 145 to 233 false alarms; CSI 0.63 to 0.70 on every pass but 3 March, where on the lidar's levees it was 0 before the flood.
- At the peak (3.66 m on 15 February) the east weir and the stage over it fill the whole tract, 17.2 million m³.

**Its tidal pool (#163)** takes the same works (`tidal_pools.toml`): openings at 0.76 m (node 260), 2.13 and 3.87 m (258) and 3.38 m (258, 449), starting at 1.46 m, Benson's Ferry's mean stage over the dry autumn of 2024. Its drawn water is the cells at or below 1.46 m (5.52 km², `pool_water.json`). It is on in every Delta run since 1 December 2026 (below).

**The Preserve's lowlands are taken out** (`ground.toml`, ground/north_of_mokelumne.json deleted). They are the Cosumnes River Preserve's floodplain, not ground behind banks:
- west of Interstate 5 they are riparian forest open to Lost Slough and the Mokelumne: their "banks" there, 1.2 to 1.8 m, lie at or below their own cells' beds (1.5 to 2.0 m);
- their 100 m cells ran across the Mokelumne's channel at Benson's Ferry, Interstate 5's embankment and the managed wetlands' berms east of it, which cells that size average away;
- under forest the radar cannot see water, and where it can see it saw almost none;
- their water budget did not close (#175 below).

### 1 December 2026: the Cosumnes's flood at Benson's Ferry (#175)

**The cause: DWR's Cosumnes is Michigan Bar's flow, put into the network 56 km downstream at once.**
- DWR's inflow at node 446 (RCSM075) is USGS 11335000, the Cosumnes at Michigan Bar, every 15-minute value the same; in March 2024 it peaked at 10,100 cfs at 08:15 PST on 2 March. DWR's grid carries only the Cosumnes's last 780 m (channel 549, node 446 to 257).
- Our level at Benson's Ferry's node (257) peaked at 17:40 UTC on 2 March, 1.5 hours after Michigan Bar. The gauge peaked at 21:00 UTC on 4 March.
- **The water measured below the Mokelumne's forks** (USGS 11336685 and 11336680, tidally filtered daily flow) peaked at 6,900 cfs on 4 and 5 March, against DWR's inflows of 8,147 cfs on 2 March (Cosumnes and Mokelumne, daily). About 20 million m³ went into store between Michigan Bar and the forks over 1 to 3 March, and came back over 4 to 10 March.
- Over 28 February to 15 March, 21% more water passed the forks than DWR put in: water no gauge measures (Deer Creek, Dry Creek, Morrison Creek; USGS 11329500, Dry Creek near Galt, has no daily values for 2024).
- **Fed the water measured below the forks**, less DWR's Mokelumne, at node 446 (`network.py --runs forks`, `forks_2024.json`), our level at Benson's Ferry peaked at 3.41 m against 3.31 m (RMS difference 0.225 m, mean -0.076 m). So the network round Benson's Ferry carries a flood right once the flood reaches it as it really came.

**The fix: the Cosumnes carried from Michigan Bar to node 446 as channels of our solver** (`regions/sf-bay-delta/river_channels.toml`; `fdmr_runner.river_channels`; `fdmr_plugins.tidal_network.add_river`).
- **Its line:** the region's NHDPlus main stem, from 6.9 km below Michigan Bar to node 446, 49.0 km, with a node at McConnell (CDEC MCC), in two reaches.
  - Above 6.9 km the bed falls 2 to 6 m in a km, steep enough for supercritical flow, which our solver does not carry. Michigan Bar's flow enters at 6.9 km as measured.
- **Its 51 sections**, about every kilometre, from 3DEP on 3.3 m cells: at each level, the ground below it joined to the bed along a transect of 5 km, shared out with the Mokelumne's line, DWR's lines and the river's other points.
  - The channel stays within its banks to about 35 km below Michigan Bar. Below McConnell it spreads over a floodplain 1 to 5 km wide.
  - 3DEP reads the river's water as its surface when flown. Where that is the tide's water (at or below 1.77 m, Benson's Ferry's mean daily high water in the dry autumn of 2024), and at the first point above it, the channel below is DWR's own section at node 446.
- **Manning's n 0.05**, Chow's normal value for floodplains with light brush and trees in winter (range 0.035 to 0.060; ref:chow1959), over channel and floodplain alike.

**The network run** (`network.py`, `network.json`): our solver on DWR's historical inputs for 15 January to 21 March 2024, 5-minute steps. Run in WSL fdmr-dev on DWR's published inputs (ref:dwr2026dsm2input), through a stand-in for dsstool on pyhecdss; "DWR's network" reproduces runner_jobs_14 (4.39 m against 4.40 m).

Our level at Benson's Ferry's node (257) against its measured stage (peak 3.31 m at 21:00 UTC on 4 March; the runs with the tracts as rerun on 1 December 2026, below):

| Run | Peak, model | Peak at (UTC) | Mean difference | RMS difference | Time |
|---|---|---|---|---|---|
| DWR's network | 4.39 m | 2 March 17:40 | -0.21 m | 0.45 m | 130 s |
| With the tracts | 4.10 m | 2 March 17:35 | -0.21 m | 0.42 m | 910 s |
| With the Cosumnes carried | 3.45 m | 3 March 18:55 | -0.20 m | 0.35 m | 129 s |
| With both | 3.33 m | 3 March 18:40 | -0.20 m | 0.33 m | 888 s |

- **Carried, the Cosumnes's flood reaches node 446 at 186 m³/s at 21:35 UTC on 3 March**, against DWR's 286 m³/s on 2 March. Below the forks the Cosumnes and the Mokelumne together came to 195 m³/s (6,900 cfs, daily, 4 March).
- **The peak at Benson's Ferry falls by 0.94 m**, to 0.13 m over the gauge. It comes 26 hours before the gauge's instead of 51. The RMS difference falls by a fifth.
- **Manning's n:** at 0.060, the top of Chow's range, the peak is 3.36 m (RMS 0.33 m). At 0.035, the bottom, the run stops on its first day: the shallower, faster flow runs critical over a riffle about 14 km below Michigan Bar.
- **At McConnell** our level peaks 35 minutes after the gauge (13.09 m at 04:00 UTC on 3 March), but stands 1.57 m over it throughout (RMS 1.58 m). 3DEP's "bed" there is the water surface it was flown at, so the channel below it is missing and the river stands too high: the next thing to fix on the river (below).
- **With the tracts as well,** the peak is 3.33 m (rerun 1 December 2026 with the tracts' works and without the Preserve's lowlands: 36 min 32 s for the five runs, 2.35 GB at most, WSL fdmr-dev).
  - McCormack-Williamson Tract, open since the 2023 repairs through the Mokelumne breach (2.13 m) and the Dead Horse Cut breach (1.49 m), is a lake of 5.7 to 6.3 km² through the run, holding 4.1 to 8.9 million m³. It takes up to 202 m³/s from the Mokelumne over the breach and gives up to 112 m³/s back. Its water budget closes: 1,415 m³ over the run.
  - New Hope Tract and the ground west of Snodgrass Slough stay dry.
  - Before (the lidar's levees, and the Preserve's lowlands as a block): 3.30 m, RMS 0.34 m. Then only the Preserve's lowlands took water, up to 1.5 million m³, passing up to 84 m³/s from Lost Slough to the Mokelumne, and their budget did not close: 11.5 million m³ over the run, 2 m³/s on average.
- **What is still off:** the mean difference stays at -0.20 m over the run, and the flood peaks a day early at Benson's Ferry. Neither is the Cosumnes's peak. The water no gauge measures (21% over the flood) is not in DWR's inputs.

### 1 December 2026: McCormack-Williamson Tract's tidal pool in the published run (#163)

**The trial** (on the runner; files in /srv/fdmr-data/scratch/mcw163b/ on CT 705): two Delta runs as the cycle makes them, as of 30 November 2026 00:00, one as published (`base.checks`) and one with `--tidal-pools` (`pool.checks`), the pool on the works above.
- **The pool follows the tide.** Its level over the last 14 days: 1.12 to 2.12 m NAVD88, mean 1.63 m (`level.txt`).
- **Our solver carries it as HYDRO does** (`shadow.json`, 14 days): 10 pools (DWR's 9 and the tract); median RMS difference in level 0.0001 m; RMS difference in flow as a share of each channel's tidal range, median 0.019, at most 0.093 (channel 532).

**Tidally filtered flow** (25-hour means; mean absolute error against the gauge, m³/s, without → with the pool):

| Station | Without | With | |
|---|---|---|---|
| Sacramento River at Rio Vista | 90.1 | 80.4 | closer; mean 243 → 253 against 334 measured |
| Sacramento River above the Delta Cross Channel | 12.3 | 10.2 | closer; through each tide 45 → 24 |
| Georgiana Slough | 7.7 | 4.1 | closer |
| Steamboat Slough | 10.7 | 9.3 | closer |
| Collinsville | 907 | 869 | closer |
| Emmaton | 561 | 517 | closer |
| Delta Cross Channel | 6.9 | 15.5 | further; mean 92.6 → 78.7 against 93.9 measured; through each tide 67.6 → 29.4, closer |
| Sacramento River below Georgiana Slough | 7.3 | 8.8 | further |
| Jersey Point | 275 | 315 | further |
| Port Chicago | 1870 | 1923 | further |

**Net daily flow, mean difference from the gauge** (m³/s, without → with): Rio Vista -78.8 → -73.0; Threemile Slough -16.7 → -19.3; Walnut Grove +4.5 → +12.0; Sacramento River below Georgiana Slough +7.8 → +12.8. Salinity was almost unchanged.

**The verdict: on by default** (`dsm2.toml` `tidal_pools`, 1 December 2026).
- The tract is open tidal water: the documents, the 2025 image and every radar pass of early 2025 say so (above). Without the pool the published run has dry land there.
- The pool runs sound: it follows the tide, and our solver carries it as HYDRO does.
- 6 of the 10 checked flows came closer to their gauges, among them Georgiana Slough and the Sacramento above the Delta Cross Channel, near the tract, and Rio Vista; the Sacramento below Georgiana Slough, as near, moved away. Flow through each tide came much closer at the two stations nearest the tract (above the Delta Cross Channel 45 → 24, the Delta Cross Channel 67.6 → 29.4 m³/s): the water a tidal pool takes in and gives back each tide is what those swings measure.
- The cost: the Delta Cross Channel's mean flow, right without the pool (92.6 against 93.9 m³/s), is 16% low with it (78.7); net flow at Walnut Grove and below Georgiana Slough is further over the gauges; Jersey Point's filtered flow is 15% further off and Port Chicago's 3%.
- The test set before the trial (no check away from the tract moving more than 5%) did not hold: most of the moves are larger than that, more of them toward the gauges than away. Nothing was fitted: the pool's ground, works and weir coefficient are those above, and they were not changed after the trial.
- One window only (the 14 days to 30 November 2026), with the Delta Cross Channel as measured then.

**The likely first cause of what got worse:** the pool's area. 3DEP's 2018 cells give 5.70 km² at the tract's mean higher high water (1.55 m), where DWR's addendum gives about 4.86 km² from cbec's 2022 survey, and the cells hold 1.4 to 2.3 km² more water than the radar sees on each pass (above). So at high water the pool is about 17% larger than DWR's survey gives, and takes in and gives back more water each tide than the tract does. Not tested here.

### 1 December 2026: salinity and parcels through the ground, and the blocks' cost (#174)

**The maths.**
- **The step** (`fdmr_math::shallow2d`, `Scheme::SemiImplicit`, now the default). The free surface is taken implicitly, weighted 0.55 at the step's end (Casulli 1990, ref:casulli1990; theta as Casulli and Cattani 1994, ref:casulli1994). Each face's velocity is its explicit part (advection, the wind, friction and drag implicit) less the new levels' slope, so the new levels solve one symmetric system (conjugate gradients). A bank's weir is taken implicitly about the cell's old level: the weir's own slope while it runs free over the step, the steeper of it and the secant to the level outside once it may drown, so a cell cannot pass the level outside. The step is held by the flow's own speed (Courant 0.5) and by five cells' travel of the fastest wave (for accuracy, not stability), where the explicit step was held to half a cell's. Every loop visits only the cells that hold ground and the faces between them: McCormack-Williamson Tract's grid is 139 by 122 cells about its 627.
- **Its water, cell by cell.** The block counts the water each of its faces passes, so the step's water through each face is the difference of two counts, however many parts the step was taken in. Each cell changes by exactly what its faces passed, and its bank faces pass what the network gave the block, theta-weighted as the channels' end flows are (`ground_in_a_network_records_each_cells_water_and_what_its_faces_passed`).
- **Salt** (`fdmr_plugins.transport`, `Basin`). Each cell is a place salt goes through, well mixed. Between cells, upwind and implicit (Patankar 1980, ref:patankar1980): one sparse system per substep, so a shallow cell drained many times over in a step needs no short substeps, and the scheme makes no new highs or lows. Over a bank face, what enters carries the node's mix and what leaves the cell's, as a pool's opening. Its numerical spreading, about u dx / 2 on 100 m cells, stands for the ground's dispersion. Our solver's water reaches the block with no tidefile (`state.from_solver`), and `qual_driver.run` takes it as before.
- **Parcels** (`fdmr_plugins.transport.reach`). The run's water is written as a network reach's day files, each of the ground's cells a pool and each face between cells a junction joining two of them, each bank face a link from its cell to the node outside. The browser's own engine (`fdmr_py.NetworkParcels`) then moves parcels over a bank into the ground and back, cell by cell, as the water goes: a parcel in a cell leaves at the rate the cell's water leaves, by the way it leaves.
- **Checks:** the semi-implicit step floods ground as the explicit one does in a tenth of its steps; a seiche keeps its period on long steps; each cell's water closes to its faces' (both schemes); one concentration stays so through the ground; salt onto the ground is all accounted for; the ground changes the salt in the channel its flow changed; parcels cross the bank and come back (`python/tests/test_transport_flooded.py`).

**The tract alone, 10 days of the February 2025 flood** (`check.py`'s run: every bank face on Benson's Ferry's stage, 8 to 18 February), WSL fdmr-dev:

| Scheme | Time | Steps a network step | Most water held | Inflow at most |
|---|---|---|---|---|
| explicit (#121), as before | 141 s | 32 | 17.2 million m³ | 134 m³/s |
| semi-implicit | 23 s | 3.6 | 17.2 million m³ | 147 m³/s |

The water held is the same. The semi-implicit step lets in up to a tenth more at the peak of a rise: its weir is taken over a longer step.

**The network run, 15 January to 21 March 2024** (`network.py --flooded-scheme`, the Cosumnes carried, with the tracts on their works and without; WSL fdmr-dev, `network_schemes.json`):

| Run | Time | Benson's Ferry: peak | RMS difference | Mean difference | McCormack-Williamson Tract: most held | In and out at most | Its budget |
|---|---|---|---|---|---|---|---|
| Without the tracts | 153 s | 3.447 m | 0.346 m | -0.199 m | | | |
| With them, explicit (as before) | 978 s | 3.334 m | 0.330 m | -0.199 m | 8.95 million m³ | 206 and 112 m³/s | 1,385 m³ |
| With them, semi-implicit | 411 s | 3.333 m | 0.330 m | -0.198 m | 9.17 million m³ | 210 and 113 m³/s | 1,446 m³ |

The tracts' cost falls from 825 s to 242 s over the 66 days; the network's own solve is most of what is left. Benson's Ferry is the same to a millimetre. The tract holds 2.5% more at its peak (5 February), and 4.1 to 6.7 million m³ at each day's end either way. New Hope Tract and the ground west of Snodgrass Slough stay dry in both.

**Salinity and parcels** (`transport.py`, `transport.json`; DWR's 2024 inputs, our solver, the Cosumnes carried, with the tracts and without; EC from QUAL's own study inputs, starting at its 0 µS/cm on 16 January; WSL fdmr-dev, 24 threads, one used):

| | Solver | Its water for the block | EC (our block) | Parcels (two releases, 10 days each) | Most memory |
|---|---|---|---|---|---|
| Without the ground | 168 s | 1 s | 128 s | 151 s | 2.0 GB |
| With the ground (3 blocks, 3,726 cells) | 404 s | 1 s | 318 s | 253 s | 3.9 GB (3.4 GB to the EC) |

- **EC changes where the tract's flow changed** (#125: channels 330 to 336 beside it and 357 to 360 below it). The daily mean EC moved most, with the ground against without, in channels 329 to 341 and 356 to 365:
  - beside the tract, on the Mokelumne's side (333, 337, 338, 340, 341): up to 16 to 24% saltier (+16 to +22 µS/cm on 95 to 120), early February;
  - on the Snodgrass Slough side and below (329 to 332, 360 to 365): up to 11 to 16% fresher (−10 to −33 µS/cm on 127 to 266), late January to mid-February.
  - The tract holds water for weeks, so it mixes the Mokelumne's fresher water with Snodgrass Slough's saltier and gives it back to each side. Its own EC rises from QUAL's starting 0 to 52 µS/cm a week in and 65 to 80 from mid-February: part of the early difference is the tract's starting water, flushed out over the first weeks.
- **Memory.** Loading the whole run's reach for the parcels took 6.9 GB, its day files holding every cell of the three blocks every 5 minutes; the parcels' engine now loads only the days a release needs (`reach.tracer`, `end`), with the same parcels to the last one (a rerun, `transport.py --runs river+ground`: 414 s, 329 s, 259 s).
- **The mass check** closes as without the ground: unaccounted 1.6e-4 of what came in, both runs (32-bit water).
- **Parcels** released at Benson's Ferry (the channel below node 257) at midnight UTC on 1 February and on 1 March 2024, 20,000 each:
  - with the ground, 55% (1 February) and 61% (1 March) of them are on the tract at most, 12 and 11 hours later; without, none;
  - after 10 days, 94.2% and 87.2% are still in the Delta's water, against 93.7% and 83.7% without: the tract holds water back;
  - their mean share in each channel over the 10 days changes most in the same channels (330 to 333, 338, 357 to 365) and in DWR's channels 42 to 49, by 0.2 to 0.5 points of the parcels.

**The cost against a live cycle.** The live shadow (`fdmr_runner.shadow`, the `ours` version) runs our solver over 21 days inside the Delta cycle's 50-minute unit. The ground adds 3.6 s of solver and 2.9 s of our transport block a day of run (the 2024 run's differences over 66 days): about 75 s and 60 s over the shadow's 21 days. It fits. The blocks' water cell by cell adds about 0.9 GB to the run's (3,726 cells, every 5-minute record, 32-bit; New Hope Tract's 3,024 dry cells are most of it).

**Verdict on #174.** With the ground, our transport block and the browser's parcels take the water that crosses it: salinity and parcels differ from the run without it in the channels its flow changed, and the run's time fits the live cycle's budget.

What is not done goes to 3.0 (#227):
- **The ground in the published model.** The live `ours` version is published through a tidefile (`tidefile.from_solver`), on DWR's grid, which has no place for a 2D block or the Cosumnes's channels, and its EC is QUAL's on that tidefile. Publishing the ground needs the shadow's fields written from our solver's own water (as `transport.reach` writes them), the blocks' cells drawn as pools on the map, and its EC from our block (`qual_driver.on_shadow`).
- **A dry block costs memory but carries nothing.** New Hope Tract and the ground west of Snodgrass Slough stayed dry through 2024, but their cells are kept every record; a block could be kept only while wet.

## What follows

- **McCormack-Williamson Tract's works are placed from documents and one image, not surveyed.** The crests are the designs' (the 2024 as-built heights were not found); the Dead Horse Cut breach's sill of 2023-24 is an upper bound read from the tract's low water. A survey of the tract and its works (DWR's cbec surveyed its floor in November 2022, ref:dwr2023mwtaddendum) would replace both 3DEP's 2018 floor and these crests. Its pool (#163) takes the same works, and its area: on in the published run, its area at high water is about 17% more than DWR's survey gives, the first suspect for the Delta Cross Channel's mean flow falling 16% low with it.
- **The Preserve's floodplain is the river's, not a block's.** Its forest is open to Lost Slough and the Mokelumne; it belongs in the Mokelumne's own sections, as the Cosumnes's floodplain is in the Cosumnes's (`river_channels.toml`). Until then the network has no floodplain storage there. The flow-through budget that did not close (11.5 million m³ over 66 days, from Lost Slough to the Mokelumne) is still to find in `fdmr_math::shallow2d`'s breach exchange. It is not every block open at two nodes: McCormack-Williamson Tract, open at nodes 258 and 260 in the 2024 run, closes its budget to 1,415 m³.
- **The Cosumnes's channel below 3DEP's water surface:** our level at McConnell stands 1.57 m over the gauge. A survey of the channel (DWR's, or the Cosumnes River Preserve's), or the channel's depth from the measured rating at McConnell, would set it.
- **The water no gauge measures** (Deer Creek, Dry Creek, Morrison Creek; 21% of the flood below the forks).
- **DSWx-S1 misses water flowing over the bypasses' vegetated floodplains** (above). A flood's extent there needs another map, such as optical passes on clear days after a peak (DSWx-HLS).
- **The ground and the river are not in the published model:**
  - the Delta's published flows are still HYDRO's (#126);
  - the live `ours` version is published through a tidefile, which cannot carry a 2D block or channels DWR's grid has not (fdmr_plugins.dsm2.tidefile). Salinity and parcels on these flows now read our solver's records directly (#174, above); the published fields from them are the follow-up.
