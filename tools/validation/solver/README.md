# Our own solver against DWR's HYDRO (#118)

`match_dsm2.py` reads a finished HYDRO run (`fdmr_plugins.dsm2.network`) and runs our own 1D network solver (`fdmr_math::saint_venant`) on the same Delta, days and forcing:
- DWR's channels, with sections at HYDRO's own virtual cross-sections;
- DWR's reservoirs as pools, with DWR's opening coefficients;
- Martinez's level and every external flow, as HYDRO applied them;
- HYDRO's state at the window's start.

Gates are replayed, not operated. Each carries the flow HYDRO computed through it, because DWR's operating rules (87 of them, in DSM2's own rule language) are not yet our own. The comparison then tests our channels, junctions and pools against HYDRO's, like for like.

```sh
cd python && python ../tools/validation/solver/match_dsm2.py RUN_DIR 2023-08-01 14 --json out.json
```

## 28 November 2026: the Suisun gates experiment's run, 1 to 15 August 2023

482 nodes, 551 channels, 2,753 points, 9 pools and 21 gates replayed, 5-minute steps, theta 0.6 (HYDRO's own). Our solver ran the 14 days in 30 s. HYDRO takes about 12 s for 14 days.

| Measure | Result |
|---|---|
| Level, RMS difference at every channel end | median 1 mm, 90th percentile 4 mm, worst 8 cm (channels 455, 456 and 482, in Suisun Marsh) |
| Flow, RMS difference as a share of the channel's tidal spread | median 1.6%, 90th percentile 2.8%, worst 16% (channels 271 and 272) |
| Pools' levels, RMS difference | 0.1 to 0.2 cm for the flooded islands and Discovery Bay; 1.0 to 3.5 cm for Decker Island, Tule Red and Yolo Flyway (gated) |

Net flow over the 14 days at the gauged channels, ours against HYDRO's, m³/s:

| Channel | Ours | HYDRO |
|---|---|---|
| Sacramento R at Rio Vista (430) | 274.2 | 274.1 |
| San Joaquin R at Jersey Point (83) | 31.9 | 32.4 |
| Threemile Slough (310) | −75.9 | −76.2 |
| Dutch Slough (274) | −3.4 | −3.6 |
| Old R at Bacon Island (106) | −125.5 | −127.0 |
| Middle R (144) | −94.4 | −91.2 |
| Old R near Byron (90) | −150.6 | −150.8 |
| Grant Line Canal (213) | 49.2 | 49.2 |
| Sacramento R below Walnut Grove (422) | 187.3 | 187.3 |
| Sacramento R below Georgiana Sl (423) | 110.6 | 110.6 |

**What remains before it can replace HYDRO:**
- **Gates and DWR's operating rules as our own.** Today they are replayed.
- **Speed.** About 2.5 times HYDRO's time.
- **The worst channels.** Explain the Suisun Marsh channels' 8 cm and the 16% at channels 271 and 272.

## 28 November 2026: #115, openings that face the current (`openings_115.py`)

**The test.** Does the velocity head of channel flow aimed into a flooded island's openings make the islands pass the flood and the ebb unequally, enough to reverse the circulation round Franks Tract (#41)?
- **The law.** `fdmr_math::saint_venant::Facing` adds that head to the node's level in the orifice law.
- **The geometry.** Each opening's facing channels are measured from the published network geometry: the direction into the pool's mapped water against each channel's arriving direction. Nothing is fitted.
- **13 facings set,** at Franks Tract, Liberty, Discovery Bay and Clifton Court. Mildred and Little Franks Tract have no mapped water, so they get none.
- **The window.** The 2021 barrier experiment's run, 1 July for 80 days, with the barrier closed. Our solver ran with DWR's symmetric openings, and again with facing openings. Measured flows are edi.1162.2.

**Mean daily net flow, m³/s:**

| Station | Days | Measured | HYDRO | Ours, DWR's openings | Ours, facing |
|---|---|---|---|---|---|
| Old River at the San Joaquin | 69 | −13.2 | −59.3 | −57.8 | −57.9 |
| Old River at Quimby Island | 73 | −6.6 | −31.1 | −29.9 | −29.9 |
| Holland Cut | 73 | 8.9 | −11.9 | −11.4 | −11.4 |
| Fisherman's Cut | 76 | −16.5 | −10.9 | −11.0 | −11.1 |
| Dutch Slough | 67 | −5.5 | 1.3 | 1.3 | 1.4 |

**What it says.**
- **The openings' velocity head is not the cause.** It moves the net flows by at most 0.1 m³/s. The channels at the openings run at velocity heads of a centimetre or two, which is small beside the tide's level differences across them.
- **Our solver agrees with HYDRO.** With DWR's own openings it reproduces HYDRO within about 1.5 m³/s at every station, standing misfits included.
- **What is left for #41.** The circulation inside the tract: a jet entering, a sink drawing out. A well-mixed pool cannot represent that, so the tract needs to be a 2D block (2.0).
- **Not converged after 80 days.** The run failed to converge 83 days in (#120).

## 28 November 2026: #121, Franks Tract as a 2D flooded block (`openings_115.py --flooded`)

**The test.** Is the circulation inside Franks Tract the cause of #41: a jet entering through one opening, a sink drawing out at the others? A fully mixed pool cannot make that. A 2D block can.
- **The block.** `fdmr_math::shallow2d`, depth-averaged shallow water on a C-grid (ref:arakawa1977), joined to the network at DWR's seven openings (`fdmr_math::saint_venant::Flooded`). The network sees only the breaches' flows. The water it passes is the water the basin receives, exactly.
- **Its bed.** DWR NCRO's 2018 single-beam survey of the tract (ref:dwr2018franks), 714,639 soundings in 50 m bins (`bathymetry.py`). A cell is water where it was sounded: 1,359 cells of 100 m, 13.6 km², against 12.9 in DWR's table.
- **Its openings.** Each is one 100 m cell wide on the tract's edge nearest its node, from DWR's coefficient over a mean depth. Manning's n is 0.025, from DWR's channels at the openings. No wind. Nothing is fitted.
- **The window.** As for #115: the 2021 barrier run, 1 July for 80 days.

**Mean daily net flow, m³/s:**

| Station | Measured | HYDRO | Ours, DWR's pool | Ours, 2D (DWR's area table) | Ours, 2D (2018 soundings) |
|---|---|---|---|---|---|
| Old River at the San Joaquin | −13.2 | −59.3 | −57.8 | −60.4 | −60.9 |
| Old River at Quimby Island | −6.6 | −31.1 | −29.9 | −30.8 | −31.0 |
| Holland Cut | 8.9 | −11.9 | −11.4 | −14.0 | −13.4 |
| Fisherman's Cut | −16.5 | −10.9 | −11.0 | −10.1 | −10.5 |
| Dutch Slough | −5.5 | 1.3 | 1.3 | 1.3 | 1.8 |

The middle 2D run laid its bed out from DWR's area table, deepest farthest from shore, over the mapped water (18.6 km²: the map's outline widened by a cell's reach).

**What it says.**
- **The circulation inside the tract is not the cause either.** The tract in 2D moves the net flows by 1–3 m³/s against gaps of 20–47, and at Holland Cut the wrong way. That holds whether its bed is measured or laid out, and with its area right or 40% too large.
- **#41 is not in Franks Tract.** Its openings (#115), its internal currents and its depths have all now been tested. The misfit is the same in HYDRO and in our solver. It sits in what they share: the channel network and DWR's inputs.

**Also found: DWR's tract holds twice the water that was measured.**
- **The numbers.** Integrated as DSM2 does, DWR's area-against-level table holds 35.7 Mm³ at 0 m NAVD88. The survey holds 18.5 Mm³ (1.9 times less), and 24.8 against 42.0 at +0.5 m.
- **Why.** The areas agree at every tidal level, within 2%. But the table has no point between −5 m (15 acres) and −1 m (2,864 acres), and a straight line across that gap fills in water that isn't there. The survey has only 0.5 km² of the tract below −2 m.
- **What it touches.** It does not change the tidal prism, so it does not change the net flows. It does change how much water a fully mixed tract mixes salt into, which bears on #42. Filed as #123.

**Caveats.**
- **The openings' widths** use the mean depth from DWR's table (3.3 m). The survey's mean depth is about 2 m, which would make the openings 1.6 times wider.
- **The advection** is first-order upwind, which damps a jet. At 50 m cells (13.0 km² of water; the survey's 50 m bins fall unevenly on the finer grid, so 1,548 cells take their nearest sounded neighbour's bed), the flows are much the same: Old River at the San Joaquin −62.7, Old River at Quimby Island −32.4, Holland Cut −14.4, Fisherman's Cut −10.1, Dutch Slough 1.7. Resolution is not hiding the circulation.

## 29 November 2026: #41, a finer grid in space and time (`resolution_41.py`)

**Why.** Sridharan et al. (2018, appendix C, ref:sridharan2018dsm2) found two things about DSM2's grid:
- **The problem.** Its points are too far apart for the waves made between junctions. So it needs a time weighting of 0.6 to stay steady, and it resolves weakly nonlinear effects poorly. Tidal residual flows are one such effect.
- **Their suggestion.** About 200 m and 20 s.

Our solver runs on HYDRO's own points, step and weighting: 2,753 points about 750 m apart, 300 s, θ = 0.6. It misses the circulation round Franks Tract just as HYDRO does.

**What was run.** `network.refine` is model-wide:
- every channel gets points at most a set distance apart, each a section mixed from HYDRO's two nearest;
- each step is cut into substeps, with the forcing drawn linearly between records;
- θ is set.

The window is the 2021 barrier run, 1–30 July 2021, from HYDRO's state and forcing. Net flow, m³/s, over the 26 days with measurements:

| Station | Measured | HYDRO | Ours | θ 0.55 | 60 s, θ 0.55 | 200 m, 60 s, θ 0.55 |
|---|---|---|---|---|---|---|
| Holland Cut | +13.0 | −8.9 | −8.4 | −8.4 | −8.4 | −8.4 |
| Old River at the San Joaquin | −14.7 | −57.8 | −56.2 | −56.3 | −56.3 | −56.7 |
| Old River at Quimby Island | −3.4 | −29.5 | −28.3 | −28.3 | −28.3 | −28.7 |
| Fisherman's Cut | −16.4 | −12.0 | −12.0 | −12.1 | −12.1 | −12.1 |
| Dutch Slough | −3.9 | +1.5 | +1.6 | +1.6 | +1.6 | +1.7 |

The finest setting, 200 m, 20 s and θ 0.52 (7,326 points), stopped converging at step 187, which stays on #120's list.

**What it shows.** Time weighting, time step and spacing move these net flows by under 1 m³/s. The misfit is not in DSM2's numerics. Ruled out so far:
- the openings' in/out ratio (#115);
- the circulation inside the tract (#121);
- the basins' volume (#123);
- resolution (here).

**The geometry.** DWR's input set already carries DSM2 v8.3's rebuilt cross-sections: the channel table's DX column, made with CSDP from the 2 m DEM and post-2009 surveys (Tom et al. 2023, ref:tom2023csdp). Tom et al. report net-flow skill at Old River at Bacon Island, but not at the gauges round Franks Tract.

## 29 November 2026: #121, Franks Tract's breaches sized from the measured depth

**Why.** The 2D trial above sized each opening as DWR's coefficient over the basin's mean depth from DWR's table, 3.3 m. Now each opening's width is that coefficient over the sounded water's mean depth at 0.5 m, within 300 m of its node (`network.BREACH_REACH`):
- the depths are 1.6, 0.9, 1.7, 1.5, 1.6 and 2.6 m;
- one opening has no soundings near it and takes the survey's mean, 2.0 m;
- the openings come out 1–2 cells wide at 100 m, where before they were 1.

**The window.** The 2021 barrier window, 80 days from 1 July 2021. Net flow, m³/s:

| Station | Measured | HYDRO | Ours, DWR's pool | 2D, before | 2D, measured breaches |
|---|---|---|---|---|---|
| Dutch Slough at Jersey Island | −5.5 | +1.3 | +1.3 | +1.4 | +1.8 |
| Holland Cut | +8.9 | −11.9 | −11.4 | −14.2 | −13.0 |
| Old River at the San Joaquin | −13.2 | −59.3 | −57.8 | −59.6 | −60.2 |
| Old River at Quimby Island | −6.6 | −31.1 | −29.9 | −29.4 | −30.6 |
| Fisherman's Cut | −16.5 | −10.9 | −11.0 | −10.4 | −10.7 |

**What it shows.** Wider, measured breaches move the gauges by about 1 m³/s. That was the last hypothesis for #41 that a run could test. #41 and #42 are closed as known misfits, shown on the experiments page.

## 29 November 2026: #121, wind and weed in Franks Tract (`openings_115.py --wind`, `--vegetation`)

**The test.** Does a measured wind, or the drag of the tract's mapped weed, move the net flows round Franks Tract? The 2D block above already holds both terms, wind stress (ref:wu1982wind) and vegetation drag by type and cover. They now get sourced values.

**The wind.**
- **Stockton airport.** The nearest station already in the store is Stockton airport's ASOS (GHCNh USW00023237, ref:ghcnh), 37 km east-southeast of the tract.
  - Its readings, speed and the bearing the wind blows from, are averaged as vectors each hour. 1,742 of the window's 1,920 hours have a reading, and the rest are bridged.
  - The block takes the hourly wind at each step's middle, the same over the whole tract.
  - Over the window the mean speed is 3.5 m/s, and the mean wind is from 308°.
- **Its height.** Federal standards site wind sensors at 10 m. ASOS sensors are typically at 33 or 27 ft, by site (ref:noaa1998asos, section 3.2). Stockton's own height is not published, so it is taken as 10 m, unadjusted.
- **The tract's own station.** CDEC's FRK stands in the tract's open water (ref:cdec, sensors 9 and 10, every 15 minutes).
  - All 1,920 hours have a reading. The mean speed is 4.3 m/s, from 334°.
  - Its mean squared speed, which sets the stress, is 24.2 m²/s², against Stockton's 14.4.
  - Its anemometer's height is published neither on CDEC's station page nor in CEMP's data package (ref:nelson2026cemp), so its speed cannot be brought to 10 m. It is run as measured, as a check on what a stronger, local wind does, not as the forcing.

**The weed.**
- **The map.** UC Davis CSTARS's July 2021 classification of the Delta from airborne imaging spectroscopy (ref:khanna2025delta): 2 m pixels, one class for submerged aquatic vegetation (SAV), 90.6% overall accuracy.
  - `vegetation.py` counts SAV as a share of the water's surface in 50 m bins. The water's surface is open water, SAV, the floating weeds and tree shadow on water.
  - SAV covers 74% of the tract's water. The block's cells average 0.75.
  - The map's notes say wind glint in 2021 over-classified water and under-classified SAV, so if anything this cover is low.
- **The drag.** It is DWR's own for Franks Tract in Bay-Delta SCHISM (ref:dwr_bdschism_vegetation), in SCHISM's form α = D N C_D / 2 per unit depth (ref:schism_vegetation):
  - stem diameter 0.02 m, drag coefficient 0.20, and 30 stems per m², their densest bed;
  - so 0.06 1/m at full cover (`regions/sf-bay-delta/vegetation.toml`).
- **What it is, and is not.**
  - DWR call these effective values, set with their model, not measured stems.
  - Their 3D model applies the drag only within a canopy 0.25–1 m tall. Over the whole depth, as SCHISM does in a 2D cell, this is an upper bound.
  - The beds are mixed, not Egeria alone: in 2017 Egeria densa was at 70% of survey points and the native Potamogeton richardsonii at 80% (ref:caudill2019, Table 2).
  - No published, measured drag for Egeria densa could be read, so none is used.

**The window.** The 2021 barrier window, 80 days from 1 July 2021. The run without wind or weed gives the last section's numbers exactly. Net flow, m³/s:

| Station | Measured | HYDRO | 2D, no wind or weed | Stockton's wind | FRK's wind | SAV | SAV and Stockton's wind |
|---|---|---|---|---|---|---|---|
| Dutch Slough at Jersey Island | −5.5 | +1.3 | +1.8 | +1.8 | +2.3 | +1.6 | +1.6 |
| Holland Cut | +8.9 | −11.9 | −13.0 | −14.1 | −15.6 | −14.3 | −15.0 |
| Old River at the San Joaquin | −13.2 | −59.3 | −60.2 | −61.1 | −63.6 | −62.0 | −62.5 |
| Old River at Quimby Island | −6.6 | −31.1 | −30.6 | −31.2 | −31.8 | −32.2 | −32.2 |
| Fisherman's Cut | −16.5 | −10.9 | −10.7 | −9.8 | −9.6 | −9.8 | −9.5 |

**What it shows.**
- **Neither closes #41.** Wind and weed move the net flows by up to 3.4 m³/s, against gaps of 6–47. All but one move away from what was measured. The exception is the weed's 0.2 at Dutch Slough.
- **The local wind moves the most.** Stockton's wind moves Holland Cut by −1.1 and FRK's by −2.6. The weed, at DWR's densest over three-quarters of the tract, moves it by −1.3. Together, the two moves roughly add.
- **#41 stays a known misfit.** The block now carries a measured wind and a mapped cover, for the salt and settling work to come.
