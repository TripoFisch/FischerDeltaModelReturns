Sturgeon 1.1 shows where water goes, now, over the last 14 days and over the next 14, as moving particles on a map: from Shasta Dam through the Delta and the Bay, and now out past the Golden Gate to the shelf break. It is free and non-commercial. Release 1.1 is milestone 2.0.

**Live:** [San Francisco Bay-Delta](https://tripofisch.com/sturgeon/bay-delta/) and [Rhine-Meuse](https://tripofisch.com/sturgeon/rhine-meuse/). Each region has its own validation page and model editor, linked from its map.

![How the data flows](https://raw.githubusercontent.com/TripoFisch/FischerDeltaModelReturns/v1.1.0/docs/data-flow.svg)

**Start here:** [How it works](https://github.com/TripoFisch/FischerDeltaModelReturns/blob/v1.1.0/docs/how-it-works.md). It walks through the diagram above and then one cycle, the validation and where it runs, and each box names its code.

## New since 1.0.0

- **Our own solver reads DWR's inputs** (#126).
  - A DSM2 driver reads DWR's study as HYDRO reads it and builds our solver's network, gates, 87 operating rules and forcing, with no tidefile. Every table matches HYDRO's own echo row for row, and all 243,915 virtual cross-section rows are within 6e-11 ft.
  - Over a whole live run (1 August to 13 December 2026), 22 of the cycle's 24 gauge checks are within 5% of HYDRO's fit. Middle River's net flow is 7% better, but Old River's at Bacon Island is 5.6% worse.
  - So HYDRO stays published. The switch is one setting (`dsm2.toml` `flows = "ours"`), left off until the Old and Middle River split is fixed (#143).
- **Salinity on our own transport blocks** (#124). Our transport block carries salt on our solver's flows, beside DWR's QUAL, on 200 m cells.
  - At 500 m cells numerical dispersion made it worse than QUAL on 30 of 45 judged days. At 200 m it is no worse than QUAL on 34 of 45, over four past barrier and gate experiments (counted before the fix below; the experiments are being rerun on it, #173).
  - QUAL stays the published salinity. The remaining misfit, saltier than QUAL in the interior Delta, is recorded (#156).
  - A node's inflows and outflows are now taken apart, as QUAL does: where a drain and a diversion shared a node, the block had been making salt.
- **Land units as blocks** (#128). Each DSM2 node's farmed and managed land is a block with its own root-zone store, from DWR's DeltaCD and DETAW, with three laws for what its drains return: `prescribed` (the default, DWR's own drain series), `salt-balance` and `soil-store`.
  - Scored against DWR's drain grab samples and USGS's Suisun wetland surveys: across 30 islands the seasonal mean is about right (bias −46 µS/cm), but its pattern is weak (r 0.23).
  - Sherman Island's drains read about a third of their measured salinity. Suisun's managed wetlands stay fresher than USGS saw.
  - The other two laws are scored on the fixed block in 3.0 (#173). The scores are in the validation report (`delta-land-drains`).
- **Flooded ground** (#125). Ground beside the water becomes water once the level outside tops its bank (a broad-crested weir on each bank face), and our solver's network carries on with it. The ground and banks come from USGS 3DEP.
  - On the March 2024 flood, McCormack-Williamson Tract filled on the first day and held 7.4 million m³ at the peak, with its budget closing to 2,292 m³. At the flood's peak it carried about 90 m³/s from the Mokelumne side to the Snodgrass Slough side.
  - The peak at Benson's Ferry came down from 4.40 m to 4.02 m (measured 3.31 m; the remaining 0.7 m is #175).
  - It is in flow only. Salinity, particles and the published model follow in 3.0 (#174).
- **The Bay mesh rebuilt** (#106, #117, #47, #133).
  - It runs out to NOAA's own ocean edge near the Farallones, with 8,429 nodes. Narrow tidal water keeps NOAA's own nodes: the Oakland Estuary and Tidal Canal, the tidal Petaluma, and the marsh and South Bay sloughs. Every island stays a hole.
  - NOAA's water that the coarse mesh misses fell from 29 km² to 2 km². Water no reach carries is drawn as grey dots.
  - The bigger mesh made the Bay's flow files about 35 MB for the whole window, so the viewer now fetches each reach's days as the time shown needs them (#133).
- **The Bay in depth** (#111). The Bay's currents are published at the surface (the top 2 m) and near the bed, beside the depth mean. What floats rides the surface, what sinks the bed. X2 is also taken near the bed. Eleven bed checks against USGS's near-bed salinity are published each cycle; the largest misfit is +1.8 psu at Mallard Island.
- **Tidal exchange at the Golden Gate** (#110). Each night, parcels on the Bay's fields give each ebb's return fraction, where each flood's water came from, and each bay's water age. In the first run, the median share of an ebb's water back inside after one, two and three floods was 0.81, 0.68 and 0.67. Water traced backward keeps the random walk's drift terms, which corrects the issue's wording.
- **The coast past the Farallones** (#113). NOAA's West Coast model (WCOFS) is a new reach, from Pescadero to Bodega Bay and past the shelf break, joined to the Bay mesh to mesh.
  - Its box is cut on NOAA's server: 1.22 MB a file, against 354 MB for the whole file.
  - The two meshes share 62 of their 65 join edges node for node. The step in temperature across the line fell from 0.46 to 0.03 °C, and in salinity from 0.32 to 0.01 psu.
  - The overlap is published every cycle. On its first day the two models' levels correlated 0.997.
  - It is checked against the buoys, the 2 km HF radar and satellite sea level.
- **Floating spills** (#114, #32).
  - What floats moves with the surface current, plus its windage of NOAA's wind (1 to 4%, as GNOME) and, at sea, the waves' Stokes drift.
  - It strands on 3,098 shore edges typed by NOAA's Environmental Sensitivity Index, and the first arrival at 21 named beaches is reported.
  - Spill sites at sea include the *Jacob Luckenbach* wreck and the Potato Patch. New substances are a ship's bunker fuel (IFO 180) and shipping containers adrift.
  - Checked against OpenDrift on cases with exact answers: the two end within 8.2 m of each other after 12 hours, and ours is within 0.4 m of exact.
- **Substances and bioaccumulation** (#32). There is a library of 12 sourced substances, shared by every region: oils, raw sewage, nitrate and phosphate, copper and mercury, and two pesticides.
  - Each is taken up at its own rate in each kind of place: channel, tidal wetland, flooded island and forebay.
  - The risk to the sturgeon forecast's fish is shown each day. For mercury it is an estimate in the tissue, against the Delta's 0.24 mg/kg objective.
  - A containment boom and skimmers can be added.
- **Seabed and charts** (#105 to #108).
  - The seabed is shown from the Delta to the shelf break, merged, finest first, from the surveys the region lists, on NAVD88 (89.9 MB of tiles). It can be drawn as depth colours, relief shading and labelled contours, with the depth and its survey under the pointer.
  - From NOAA's charts: the shipping lanes, 350 wrecks and obstructions, and the marine sanctuary.
  - There is a light map style beside the dark one.
- **The Rhine-Meuse tidal network** (#23, #152). The delta's tidal branches (20 channels, 284 km) are built from open data and run on our own solver every hour.
  - Judged on a held-out fortnight, the median level RMSE was 0.105 m and Willmott's skill 0.986.
  - Salt shows up the Nieuwe Waterweg on the map. The Meuse and the Boven-Rijn's three-way split were added.
- **Virtual gauges** (#116, #151). Five ungauged catchments put their storm water in where they join. They take a real gauge where one reports, then the National Water Model's storm flow, then the curve number. On held-out storms the median error was 16% for the model's live analysis (19 storms this water year), against 62% for the curve number alone (130 storms).
- **The model editor, the validation page and what-ifs** (#131, #146, #130).
  - Each region has a model editor, where every block's laws, values and sources can be seen and changed in the browser. Edits can be saved as a what-if file or proposed as a patch to the region's data.
  - Only the owner, with a key, can send a what-if to the runner. Dam releases and levee breaches (Jones Tract) run as their own file set, which the map opens.
  - Each region also has a validation page: each day's forecast of each later day, scored against persistence and the source model, with each station hour by hour.
- **Validation** (#103, #31, #25).
  - One set of standard measures for every check, with a report per region and published skill beside ours.
  - The Maryland dye rivers (56 measured curves) run on the engine, one release held out at a time. The result is a recorded misfit, not tuned away (#145).
  - The Rhine dye check runs on the engine's own parcel steps, through the Python bindings, and CI holds it to its results (#127).
  - Green sturgeon are flagged all year. Striped bass, American shad and fall-run Chinook were added, with winter- and spring-run Chinook listed to avoid.
- **Fixes.**
  - The HF-radar fetch no longer holds up the Bay step (#129).
  - The coast's archive asks only once for a time NOAA doesn't hold, which had run a Delta cycle past its time limit. The coast's join to the Bay reads the Bay's depth means, not its surface and bed views, and the coast now publishes its wind.
  - A what-if killed from outside is marked failed, and if the runner runs short of memory the kernel stops a what-if, never a cycle.
  - Breach what-ifs: the breach goes into HYDRO's run only (QUAL had refused its own grid), the breached island starts 0.15 m over its floor (QUAL had stopped on a negative depth), a what-if sent again keeps nothing from its failed attempt, and a what-if may use 6.2 GB (the Jones Tract breach was stopped at 4.5).
  - The experiments' transport driver names every field it hands our block, and the block takes its optional fields by name only, so one per-node array can't go in for another.
  - Map popups stay clear of the bottom panel, and a shared `#view=` link holds (#141, #142).
  - Each region's legend says what its own layers show (#155).
- **The website.** [Architecture](https://tripofisch.com/sturgeon/architecture/) is a new page, with diagrams at every level from the whole system down to one law, and how to change the maths: in the editor, in a region's settings, or as your own plug-in. The maths pages match the code. The [history](https://tripofisch.com/sturgeon/history/) of Hugo B. Fischer and his model is written out in full. A [change log](https://tripofisch.com/sturgeon/changelog/) lists what changed in each release.
- **Documents.** The documents were checked against the code on main. The data-flow diagram shows the coast, the tidal network and the what-ifs. Version strings are 1.1.0.

## Known misfits / next

These are filed in [milestone 3.0](https://github.com/TripoFisch/FischerDeltaModelReturns/milestone/4):

- **Switching HYDRO off** waits on Old and Middle River's split (#143), a tidefile written without HYDRO (#144) and a double time-weighting in our tidefile (#138).
- **Misfits recorded, not tuned:**
  - dye clouds on small streams (#145);
  - the Rhine-Meuse network's storage, its Manning's n and its salt wedge (#153);
  - our transport block reads saltier than QUAL in the interior Delta (#156).
- **The coast:** its radar check is weak past the shelf break (#150), and its depth views and WCOFS's full 40 levels are not yet kept (#149).
- **The exchange:** water age needs a longer record than 14 days (#167). The exchange should run on the Bay and the coast together (#161). "Come into the Bay" can count a round trip twice (#162).
- **What-ifs:** more breach sites (#157); a hindcast of the 2004 Jones Tract flood (#158); river breaches and a menu for visitors (#159); outfalls large against their channel (#160).
- **Virtual gauges:** match the National Water Model's forecast to its analysis where they join (#166).
- **Flooded ground and land units:** flooded ground in salinity and particles (#174), the level at Benson's Ferry (#175), banks from levee surveys (#164), and the drain laws on the fixed block (#173).
- **From Hugo B. Fischer's own record:** his 1977 Dutch Slough barrier as an experiment (#170), his model's 2005 Mossdale tracer releases as a cross-check (#169), and Little Franks Tract's 2020 survey (#168).
- **Model version selection** (#172), so that later updates can run beside the one people rely on.
- **Salt wedges:** a flag where a depth-averaged block's well-mixed assumption breaks (#181), and a two-layer or 2DV block where it does (#179).
- **The viewer's memory** over the 28-day window (#182).
- **Also next:** full 3D parcel tracking on a compute server (#109, #112).

Full list: [the 2.0 milestone](https://github.com/TripoFisch/FischerDeltaModelReturns/milestone/3?closed=1).

## Licence

The software is GPL-3.0-or-later, the written content is CC BY 4.0, and data keep their own terms ([references](https://github.com/TripoFisch/FischerDeltaModelReturns/blob/v1.1.0/docs/references.md)).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
