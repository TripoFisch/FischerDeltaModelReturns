# After Sturgeon 2.1.1

The [2.1.1 release](release-2.1.1.md) includes the maintenance changes. The [code review](quality/code-review-2.1.md) covers packaging, routing, browser playback, dependencies and performance. These changes remain separate from the field results and release tag.

[Release 2.1.0](release-2.1.0.md) remains the field-validation checkpoint. The outstanding research questions concern December salt supply at Rotterdam, pre-peak and returning deep flow west of Benicia, and the cross-bay difference in crest heights during Hurricane Sandy. The [selection record](../tools/validation/scorecard_20261225/eighteenth/selection.md) lists the failed tests and accepted controls.

## December 26–27, 2026 · live changes after the tag

The [channel and timing checks](../tools/validation/scorecard_20261225/twentieth/)
covered ten loops and eight field publishers. The Atchafalaya changes include
the [high-flow fork](../tools/validation/scorecard_20261225/twentythird/)
and [Morganza](../tools/validation/scorecard_20261225/twentysecond/).
The map now displays Sturgeon in the Delta. DSM2 remains a comparison,
warm-up and boundary source. Both calculations use the same corrected main
channel for the Montezuma gauge.

The [development record](https://tripofisch.com/sturgeon/release-notes/#post-211)
compares all seven salt configurations on the same 23,192 pairs. They cover
the Railroad Cut split, marsh mixing, returning salt, connected starts,
Grizzly Bay and the Old River approach. The [issued record](../tools/validation/forecast_horizons/README.md)
checks actual predictions over days 1–14. The [reconstruction audit](quality/experiment-audit-20261227.md)
lists the experiments, evidence and open questions. All changes here retain
the 2.1.1 release label. They do not rewrite the release archive.

## December 27, 2026 · fish habitat reports

The [field and reader checks](../tools/validation/humboldt_habitat_20261227/README.md)
found that the Bay fish report read the DSM2 comparison. It now requests
Sturgeon's own output and identifies missing fields by reach. A missing
habitat estimate on an open day gives a null `bite_score` and
`habitat_unavailable` state in new reports. Numeric zeros, closures
and protections keep their meanings. Previously issued files keep their
original values. Neither tested temperature shortcut qualified for use
in Humboldt Bay. These changes leave habitat weights unchanged.

## December 27, 2026 · tidal salinity correction

The [nine-region audit and paired tests](../tools/validation/network_salt_units_20261227/README.md)
identified incorrect salt units in Humboldt Bay, the Bosporus and the
Mississippi–Atchafalaya network. Earlier tidal salinities there were
much too low and are unreliable for habitat analysis. The correction
converts fixed salinities to chloride on entry and retains 32-bit
salinity in those three map files. It reproduced the same flows and
depths on the historical drivers. The assumed inlet values still need
checks against measurements. Previous issues remain archived as sent.

## December 27, 2026 · weather-driven freshwater

The [river input checks](../tools/validation/network_weather_20261227/README.md)
found six rivers at zero flow. The Golden Horn now reads the runoff
that Sturgeon already calculates from rainfall. The value is modelled
and its agreement with actual flow remains unknown. The five Venice
changes affected barrier operations and stayed out of the release.
The earlier files remain available exactly as issued.

## Archived planning notes for 2.0

These notes describe development before the [2.0.0 release](release-2.0.0.md).

**Live:** [San Francisco Bay-Delta](https://tripofisch.com/sturgeon/bay-delta/), [Rhine-Meuse](https://tripofisch.com/sturgeon/rhine-meuse/) and [Columbia River](https://tripofisch.com/sturgeon/columbia/).

## Model rule and default changes (old → new)

- **Days 2–14 Bay and coastal velocity extension & Delta horizon alignment** (#236, #267):
  - Old: beyond NOAA's 48 h (SFBOFS) and 72 h (WCOFS) native forecasts, currents jumped immediately to the harmonic + wind/outflow regression, dropping the last observed subtidal eddy/plume anomaly; and operational Delta runs starting after Pacific midnight could fall up to 19 hours short of a full 336-hour horizon.
  - New: `fdmr_plugins.fvcom.extend.carry_anomaly` spins down the final native 25-hour subtidal velocity residual over Csanady's frictional-slab memory (`+4.51%` coastal and `+3.58%` Bay–Gate vector RMSE improvement across 723,714 held-out pairs), while `pst_end_after` and `assess_forcing` extend future Delta cycles past the requested UTC end with explicit per-source native-horizon provenance.
- **Columbia River tidal roughness aligned to the Rhine–Meuse's current fit** (#201):
  - Old: `regions/columbia/tidal.toml` still carried the Rhine–Meuse's pre-#153 `manning = 0.038`.
  - New: updated to the Rhine–Meuse's three-fortnight `manning = 0.026`, keeping **zero** parameters fitted on the Columbia while lowering 7-gauge mean tidal RMSE from `0.0888` to `0.0837 m` (Astoria/Tongue Point `0.1593 → 0.1456 m`; upriver Wauna damping moves `+6.8 mm`).
- **60 fps `<canvas>` particle layer and cleaner map defaults** (#272): flow and spill particles render on a direct 2D `<canvas>` overlay above MapLibre instead of per-frame GeoJSON source serialization, and bathymetry/nautical chart layers default off for legibility until toggled on.
- **Pluggable `BioSideCar` ("the biocar") with seasonal, lunar and flow-relative clocks** (#276, #288):
  - Swept all habitat suitability (`fishing`), harmful algal bloom (`blooms`), and biogeomorphic feedback math into `crates/fdmr-math/src/biology.rs` and `python/fdmr_plugins/biology` (`contract/x-biology.toml`), keeping core hydraulic, sediment and fate solvers 100% species-, vegetation- and calendar-blind.
  - Added hemisphere-aware `Season`, `month`, synodic `lunar_phase`, fortnightly `spring_neap_index` (14.77-day sediment-clarity and marsh-inundation beats), tidal/nocturnal Selective Tidal Stream Transport (`vertical_migration_m_s`), inundated floodplain canopy drag and leaf-litter oxygen demand (`benthic_do_demand_mg_l_day`), and `scale_flooded_vegetation_drag` for 2D `Flooded` cells.
- **Zero-allocation Saint-Venant `Workspace`, Anderson `AA(m)` and bank-gated river storage** (#285, #284):
  - `saint_venant::Workspace` and `Banded::solve_interleaved` remove per-step heap allocations in `SaintVenant` / `saint_venant_run` with exact `0.0` bitwise parity at default settings, plus optional multi-threaded channel sweeps, Newton damping and `AndersonAccelerator` (`2.83×` fewer coupled baroclinic strait iterations).
  - `parcel::reach_arrivals_bank_storage` gates dead-zone trapping to near-bank groyne strips (`|y| >= 1 - f_b`) under detailed balance.
- **Strait numerics, confluences, cold-region ice, bar wave breaking, two-speed sediment and anoxic `Hg → MeHg` fate** (#271, #282, #279, #273, #274, #275, #263, #277, #278):
  - Closed 154/154 native `hydraulic-midpoint` verification runs (`#271`), added `PortSplitMinmod` (`#282`, 423/423 coupled runs) and Munk–Anderson density-braked parallel-lane confluences (`#279`, `x-confluence.toml`).
  - Added 4-state floating-roof ice hydraulics (`#273`, `x-ice.toml`), frazil oil encapsulation & dissolved solute exclusion (`#275`), and 2-layer under-ice coastal plumes with upside-down Ekman drift, *stamukhi* keel barriers and breakup form-drag mixing (`#274`).
  - Added linear dispersion wave shoaling + Battjes–Janssen depth-limited breaking (`#263`, `gamma_b = 0.55`, `-25.8%` blind 709-h `H_s` RMSE at Clatsop Spit NDBC 46243), two-speed dam-removal washload/MPM coarse bedload (`#277`, `x-sediment.toml`), and hypoxia-triggered anaerobic mercury methylation (`#278`, `Part::Transformed` below `2.0 mg O2/L`).
- **Fishing forecast rules** (#190, approved by the owner 30 Nov and 1 Dec 2026, from the fish surveys only; the anglers' survey is not used):
  - **Green sturgeon:** the flag covered water of 8.8–32.1 psu; it now covers 0–32.1 psu, reaching the Delta's fresh water, where most green sturgeon the surveys catch are found. Salvage at the export pumps meets them in every month (#183).
  - **Striped bass:** every month counted the same; each month is now weighted by how often the surveys catch adult-size fish, highest April–June (May 0.81, June 1), lowest August–October (about 0.1).
  - **American shad:** the season followed the 1970s–80s Clarksburg trap catch, March–June with a May peak; it now follows the surveys: May 0.71, June 1, July and August 0.58, almost nothing in March and April.
  - **Fall-run Chinook:** August–November counted equally; now August 0.1, September 0.55, October 1, November 0.4 and December 0.3 until the season closes on 16 December.
  - **White sturgeon:** unchanged.
  - **Wording:** the forecast speaks of the conditions where these fish are usually found, not of salinity bringing them.
- **Island water use on a drier day** (#170), in every Delta run (the live cycle, its hindcasts and the historical experiments):
  - Old: when the day's measured net channel depletion is above DWR's reference day, the extra was added to every node's diversions in proportion to its diversions. That included nodes whose DWR series take as much as they return: Paradise Cut's braids (nodes 800-815) take 3 cfs and return 3 every day.
  - New: the extra is shared the same way, but only among nodes that use water net (their uses above their returns); a node that returns all it takes gets none. The day's total is unchanged.
  - Why: in the 1977 run, 9 June's extra took about 3.5 cfs net from each of those dead-end braids, and channel 807 ran dry at low tide, stopping both HYDRO and our solver.
- **Little Franks Tract** (#168): its pool held DWR's grid-table volume below 0 m NAVD88 (1,654 acre-ft); it now holds what DWR's 2020 survey found (999 acre-ft), and is drawn on the survey's outline instead of a disc.
- **Delta banks** (#139): no Delta channel had a bank type, and a bank's type set only what strands. Now 72 channels round Suisun Marsh, Sherman and Browns Islands and Big Break are typed by their nearest shoreline, and each bank type's Manning's n (USGS WSP 2339) sets how fast a floating slick mixes to the banks. Sheltered riprap (ESI 8C) now counts as riprap, on the Bay's shores too.
- **Crossing into the Bay** (#162, #197): "come in through the Golden Gate" counted a parcel again each time it left past the coastal join and came back; each parcel is now counted once.
- **A release's time in a Delta reach** (#197):
  - Old: the time a parcel spent in a network reach counted the whole of the step on which it left (up to a minute).
  - New: half of that step, as the Bay's mesh counts it (`fdmr_math::visits`).
- **Nightly exchange** (#161): ran on the Bay alone, so water past the join could not return; now runs on the Bay and the coast together, with the Bay-only figure alongside.
- **Water age** (#167): covered only the 14 published days; now reaches back 180 more days of NOAA's archived nowcasts, with the Delta outflow set to the measured value.
- **Salt through junctions** (#156): our transport block carries the Rhine-Meuse network's published chloride.
  - Old: it fell back to first-order upwind at both ends of every channel, which smeared salt at every junction.
  - New: where a junction only passes water on, salt crosses it as if it were one channel; where waters meet, the junction still mixes them.
  - Each held-out Rhine-Meuse station's error moved by 0.4% or less.
  - In the Bay-Delta experiments, the change brings our block from 5–8% saltier than DWR's QUAL in the interior Delta to 1–2.5%, and to the same verdict as QUAL at 41 of 45 judged stations. The Bay-Delta's published salinity is still QUAL's.
- **Flooded ground and the Cosumnes** (#164, #175):
  - **The ground:** 3DEP's ground was fetched stretched north–south, so banks beside the Delta stood up to 2 km from their levees. It is now fetched true, on 3.3 m cells, and each bank's crest is the lowest way from the ground to the river's mapped water (NHD High Resolution).
  - **New flooded ground:** New Hope Tract and the ground west of Snodgrass Slough join McCormack-Williamson Tract as ground the network can flood. The Cosumnes Preserve's lowlands were tried and taken out: they are the river's floodplain forest, open to Lost Slough, not ground behind banks, and the radar saw almost no water where the model flooded them.
  - **The Cosumnes:** in our solver it now travels from 6.9 km below Michigan Bar to the Delta, instead of entering as Michigan Bar's flow at once. In March 2024 our level at Benson's Ferry, with the Cosumnes carried and the tracts, peaked at 3.33 m against the gauge's 3.31 m, where before it read 4.39 m.
  - **Unchanged:** HYDRO's published flows.
- **McCormack-Williamson Tract** (#164, #163):
  - Old: on 3DEP's lidar, flown in January 2018, its levees were whole (lowest 3.41 m), so the model kept it dry until a flood topped them, where the radar sees 3.4–4.3 km² of water on every pass.
  - New: the levee works since the lidar are set over it, each from DWR's and the water board's documents and placed on a 2025 satellite image. The Mokelumne breached the tract in January 2023, and in 2024 DWR's restoration lowered its south-west levee to 0.76 m on Dead Horse Cut and built a weir in its east levee. The tract now follows the tide, and is water on every radar pass of early 2025.
  - Its tidal pool has the same openings and starts at the tide's mean level, 1.46 m. The tract is counted once: as the pool when pools are on, as flooded ground when they're off.
- **McCormack-Williamson Tract in the published run** (#163):
  - Old: DWR's grid has no water on the tract, so HYDRO's published flows and our solver's shadow ran as if it were dry land.
  - New: the tract is a tidal pool in every Delta run, a reservoir behind always-open weirs as DWR represents its own restored sites, with the works above as its openings. HYDRO's published flows change around the Mokelumne's forks and the Sacramento below them.
  - Tried on the runner, a run with it and one without as of 30 November 2026: the tract's level followed the tide, 1.12 to 2.12 m NAVD88. Tidally filtered flow came closer to the gauges at 6 of 10 stations (mean absolute error, m³/s: Georgiana Slough 7.7 → 4.1, Rio Vista 90 → 80) and moved away at 4 (Delta Cross Channel 6.9 → 15.5, Jersey Point 275 → 315). The Delta Cross Channel's mean flow went from 92.6 to 78.7 m³/s against 93.9 measured, while its flow through each tide came closer (mean absolute error 67.6 → 29.4 m³/s). Salinity was almost unchanged.
- **Flooded areas' step** (#174), in our solver (not the published Delta, whose flows are HYDRO's):
  - Old: each 2D area (flooded ground beside the network, a flooded island) stepped explicitly, held to a Courant number of 0.5 by the fastest gravity wave: about 32 of its own steps in each 5-minute network step on McCormack-Williamson Tract, and its loops ran over its whole grid (139 by 122 cells about 627 that hold ground).
  - New: its free surface is taken semi-implicitly (Casulli 1990), weighted 0.55 at the step's end, so its step is held by the flow's own speed and to five cells' travel of the wave: about 3.6 steps a network step, over the cells and faces that can hold water. A bank's weir is taken implicitly too. The tract alone on Benson's Ferry's stage for 10 days of the February 2025 flood: 23 s against 141 s, the same water (17.2 million m³ at the peak either way). In the 2024 network run (DWR's inputs, the Cosumnes carried, the tracts on their works) the tracts cost 242 s instead of 825 s over 66 days, and Benson's Ferry's level is the same (peak 3.333 m against 3.334 m, RMS 0.330 m both).
- **Salinity and parcels through flooded ground** (#174):
  - Old: our transport block refused a network with a 2D area, and parcels had no way onto one.
  - New: a 2D area's cells are places the water and what it carries go through: our solver counts the water each face passes each step; our transport block carries salt cell by cell (upwind, implicit); parcels cross a bank into the area and back, cell by cell, in the browser's own engine. On DWR's inputs for January to March 2024, the ground changes the daily mean EC by 10 to 24% in the channels beside and below McCormack-Williamson Tract, the channels whose flow it changes, and up to 55–61% of the parcels released at Benson's Ferry are on the tract half a day later. Not yet in the published Delta: the live `ours` version publishes through a tidefile, which has no place for the ground (#227).
- **Tidal marsh and flats beside the Bay mesh** (#134):
  - Old: marsh and flats outside NOAA's mesh held no water: a parcel at a marsh's edge stayed in the Bay's channels.
  - New: 101 km² of marsh and flats (86 units, a prism of 37 million m³ at a mean tide) the tide reaches from the mesh's water are storage beside it, each unit filled and drained through a mouth on the mesh with the tide (its tidal prism, from USGS 3DEP's ground and NOAA's tidal datums). In the viewer, parcels near a marsh's mouth go into it on the flood and come back out on the ebb. Suisun Marsh's managed wetlands are not tidal storage (they are land units, #128), nor yet are restored ponds open to the tide (#228). Live with the next Bay publish after deploy.
- **Clifton Court Forebay guard** (#184):
  - Old: the forebay's intake gates followed only DWR's recorded operations, whatever its level; the live cycle held them open at 5 gates × 7.02 ft. Exports and intake don't balance, a known error of DSM2 runs, and on the surveyed bed the forebay could run dry. The 2019 historical window stopped on 25 August 2019 when it did.
  - New: if the forebay falls below −4.72 ft NAVD88 (half its surveyed bed dry), all 5 gates open to pass at least 12,000 cfs, the gates' design flow, and they return to DWR's own rules once it is back above −1.45 ft.
  - Unchanged: pumping. A run whose forebay stays above −4.72 ft gives the same results as before.
- **Lateral mixing in rivers** (#145): sets how fast a parcel crosses a river, and so how much the cross-channel shear spreads a cloud. Every river reach publishes it.
  - Old: Elder's straight-channel value everywhere, ε = 0.23 d u*.
  - New: Deng, Singh and Bengtsson's law for natural rivers (2001), ε = (0.145 + (U/u*)(W/d)^1.38 / 3520) d u*. It adds the mixing that a channel's bends and irregularities bring, so it is higher in wide rivers: about 4–5 times Elder's on the Waal and the Lek, about the same in a narrow creek.
  - Judged on the measured dye clouds of three Maryland streams, 1967–70 (USGS), with no storage: better on 7 of 9 releases, worse on 2, mean shape error 0.211 → 0.201. On the wider streams the predicted spread was 1.16–1.38 times the measured and is now 0.77–0.96. The two worse are the slowest low-flow releases, where pools between riffles hold water that the model's channel misses; Elder's extra spreading had been standing in for them.
  - Rhine clouds, with the groyne-field storage the model runs there: Waal 0.039 → 0.035, Lek unchanged at 0.049, both peaks nearer the measured.
  - Not changed: the published dispersion coefficient (Fischer's K), and the storage. Clouds on small streams are still less skewed than measured (#145).
- **Land drains** (#191): the drain check scored every day of each experiment; it now scores only the judged days, leaving out the first months while the channels fill with salt. The default land law stays `prescribed`.
- **The Rhine-Meuse tidal network's water and friction** (#153):
  - **Its water.** Old: 20 channels, 284 km, with the port's basins, the Biesbosch's creeks, the Hartelkanaal and the Hollandsche IJssel left out. New: 25 channels, 325 km. The Hartelkanaal joins the sea (the Beerkanaal) to the Oude Maas at Spijkenisse, and the Hollandsche IJssel runs to Gouda's locks. Four pools hold the storage beside the channels, with areas from Kadaster's map: the Rotterdam port's tidal basins (10.7 km²) and the Biesbosch's creeks (21.6 km²).
  - **Manning's n**, one for every channel. Old: 0.038, fitted on one fortnight (30 Oct–13 Nov 2026) and weakly held: the tide's error was 0.062–0.067 m for any n from 0.026 to 0.038. New: 0.026, fitted on three fortnights at high, middling and low flow, with a clear minimum.
  - **The dispersion length** for chloride. Old: 3 km, fitted on one fortnight. New: 2 km, fitted on the same three fortnights.
  - **The effect**, judged on three other fortnights, held out:
    - the tide's error, the median over the stations, falls from 0.074 m to 0.059 m (the old network refitted the same way; 0.096 m in the old notes, judged on one fortnight);
    - the tide arrives at Rotterdam on time, where it came 20 minutes early;
    - chloride's error up the Nieuwe Maas, the Lek and the Oude Maas falls by 4–22% at low flow.
  - **Worse:**
    - the mean level inland stands 5–10 cm low;
    - the tide's range at Schoonhoven, up the Lek, is 1.28 times the measured, where it was 1.17.
- **Sewage defaults** (#137), from local measurements:
  - **Nitrification of a sewage's ammonia.** Old: 0.75/d, the middle of Bowie et al.'s river range. New: 0.16/d at 20 °C, from Parker et al. 2012's measurement in the Sacramento below the Sacramento Regional plant (0.10/d at 14.2 °C). Ammonia's half-life goes from 0.9 to 4.3 days.
  - **Faecal coliform in raw sewage.** Old: 10⁵ per 100 mL, the middle of a textbook range. New: 10⁶ per 100 mL, as measured in untreated sewage at six plants in Arizona, California and Florida (Harwood et al. 2005).
- **Rates along the path** (#137). Old: every substance's rates were fixed by the water where it was released. New: each rate is worked out again from the water around each parcel as it moves, in the rivers, the Delta and the Bay, and held as before where that water isn't known. Bacteria also die faster in sunlight (clear sky, dimmed by the water's mud; in the Delta channels, where the mud is known), and an oil's emulsion takes up water by Mackay's law (taken as calm where no wind is known).
- **What-ifs: a changed release on a joining river** (#159):
  - Old: a changed release on a reach that joins another river (the American, the Feather, the Yuba, the Bear) was refused; only the Sacramento from Keswick, whose last gauge is the Delta's input, could be changed.
  - New: the change is carried past the reach's last gauge to its mouth at the wave's speed, then taken at every gauge of the river it joins below the join, at that river's own wave speed, and on down to the Delta's input at Freeport. The editor offers every reach with a release gauge.
- **What-ifs: spare-time runs** (#159, built and switched off, `[spare] enabled = false`, until the owner agrees to the runner's extra load):
  - Old: the runner ran only what-ifs the owner sent.
  - New, when switched on: when nothing waits, no cycle runs and the host has been quiet (under a quarter of its processors in use for 30 minutes), the runner works through the Bay-Delta's what-if menu (three Keswick releases, a raised Nimbus release, the island breaches), one item per 6-hourly period. The owner's what-ifs still come first. Visitors see the results in the viewer's new "What-ifs" group, but cannot start a run (`visitors_may_ask = false`, by the owner's #131 decision).
- **A region's cycle is built from its reaches** (#180). No model result changes; three settings move or are renamed.
  - **What runs.** Old: `runner/schedule/cycle.sh` ran DSM2, the canals, the Bay, the coast, the exchange and the shadow when the region had `dsm2.toml`, `canals.toml`, `bay.toml`, `coast.toml` or `exchange.toml`, in a fixed order. New: each reach's driver (`fdmr_runner.drivers`, by its `kind` and `flow_source`) runs it, in the order the region's `[[handoffs]]` pass the water on (`fdmr_runner.cycle`). The live regions run the same steps, in the same order, with the same arguments.
  - **The 6-hourly cycle's name.** Old: `delta`. New: `full` (the Bay-Delta's `[schedule]`; its timer becomes `fdmr-cycle-sf-bay-delta-full.timer`, and `cycle.sh delta` still runs it).
  - **Whose flows the Delta publishes.** Old: `dsm2.toml` `flows = "hydro"`. New: the reach's own `flows = "external"` in region.toml, a switch any reach an external model drives can have. Still HYDRO's.
  - **Cycle times.** Old: in UTC only. New: a region may set `local = true` in its `[schedule]` to give its hours in its own time zone. The live regions stay in UTC.
- **A depth-averaged network's well-mixed assumption** (#181):
  - Old: a tidal network's vertical profile (`well-mixed`, in the Delta and the Rhine-Meuse) was listed on the assumptions page, never checked.
  - New: each run checks it against the water it computes. Fischer's estuarine Richardson number, Ri_E = (Δρ/ρ) g Q_f / (W U_t³), is worked out for every channel and step over a lunar day; above 0.8 (strongly stratified, Fischer et al. 1979) the channel is flagged "stratified". Salt above 0.5 psu (the Venice system's fresh-water limit) within one tidal excursion of a junction whose other side carries no salt, or carries it in one layer, is flagged "salt reaching a seam". Published per channel as `ri_e` and per reach as `vertical_checks`, shown on the assumptions page and in the map's new "Mixing" layer. What the model computes is unchanged.
  - U_t is the root-mean-square tidal velocity, as Fischer defines it for these thresholds (the issue said its amplitude, √2 times larger). Δρ is the channel's saltiest water over the lunar day less its freshest (the salt difference the tide carries past it, which is the difference across one tidal excursion), by the EOS-80 equation of state at the water's temperature, or 15 °C where none is published (the Rhine-Meuse). A difference under 0.5 psu counts as none.
  - Δρ, changed after the first Delta check (2 Dec 2026). Old: the channel's saltiest water less the network's freshest (its rivers'). New: the channel's own saltiest less its own freshest over the lunar day. The old Δρ gave a slough that is brackish all through, with no fresher water reaching it, the whole estuary's Δρ over a tidal velocity near nought, so Ri_E ran to millions. Examples are Paradise Cut's dead end at 2 psu and the Suisun Marsh's gated distribution channels. Not adopted: a floor under U_t, which no source gives and which would hide still water that saltier water does reach (the Haringvliet behind its sluices); and the tide's velocity amplitude for U_t, which is not Fischer's and still goes as 1/U_t³.
  - Results on the runs of 2 Dec 2026, recomputed from their published flows and salinity with the new Δρ:
    - Rhine-Meuse (05:30Z): stratified on the Nieuwe Waterweg mouth, the Hartelkanaal, the Oude Maas west and behind the Haringvliet sluices. The Westerschelde is no longer flagged (well mixed, as it is known to be).
    - Delta (06:15Z): stratified channel-steps went from 116,126 to 12,914 and channels from 140 to 69. The interior Delta has none. Suisun Bay and Carquinez are stratified only in short episodes. What remains is in the Suisun Marsh: Montezuma Slough at its salinity control gates, the gated distribution channels and the small sloughs.
  - Not adopted: the outside review's thresholds (0.5 psu at the bed, a layer Richardson number of 0.8).
- **A part's own values** (#178):
  - Old: a network had one Manning's n and one dispersion length for every channel (the Rhine-Meuse), or DWR's per channel (the Delta); a river one dispersion over its whole reach.
  - New: a network's channels can be given their own Manning's n and a dispersion factor, and a river's stretch a dispersion factor, in the region's `parts.toml` or by a what-if. No region sets any, so nothing published changes.
- **Carved blocks** (#178), a new rule of the block contract: a part carved out as a block of its own keeps its parent's laws, has its own values, and meets its parent at each cut as `shares` (one system, one solver). The checker refuses a carve whose laws, parts or cuts don't match its parent's.
- **Rhine-Meuse what-ifs** (#178):
  - Old: a what-if's file set left the tidal network out.
  - New: it links in the live network run, or runs the network again where the what-if edits or carves part of it.

- **The Kier's flood opening** (#195):
  - Old: the Haringvliet sluices stood ajar on the flood at the Kierbesluit table's area whenever Lobith passed 1500 m³/s, and the network carried far too much salt behind them. Stellendam's median was 7977 mg/L against 758 measured, 7–21 March 2026.
  - New: the table's areas are maxima, as the Kierbesluit says. The opening shuts while the chloride the network carries at the Kier's salt limit, the line Spui–Middelharnis, is 150 mg/L or more. That is the norm at the Bernisse intake behind the line; no open text of the protocol gives its own.
  - Held out, Stellendam's error falls from 8884 to 5320 mg/L in March and from 4870 to 567 in November, and Kier 2's from 4955 to 1033 and from 1894 to 47.
  - Still wrong close by the sluices when the Kier is open: one layer cannot let the sea's water sink.
- **Chloride at a station** (#195): old, read at the channel's nearest computational point (for Stellendam, the sluices' junction itself); new, at the station's own distance along the channel.
- **The Volkerak's water** (#195): old, left out (LPH'84 reckons 50 m³/s); new, taken from the Hollandsch Diep as the Volkeraksluizen measure it, a median of 37 m³/s, 20–27 Nov 2026.
- **The Rhine-Meuse network's start** (#195): each set level is now eased in from the start's level over its first 6 hours, inside the spin-up, which is never judged. Set at once, the Western Scheldt's 5 m tide dried a channel.

## New

- **Edit part of a block, and carve a part out** (#178): in the model editor, a picked channel or river element takes values of its own (Manning's n, a dispersion factor), and channels or a river's stretch can be carved out as a block of their own, drawn in their own colour with an interface at each cut, on the map and in the schematic. Both run as what-ifs, on whichever solver runs their block: our own on the Rhine-Meuse network and the rivers, DWR's channel table in the Delta. A carve's own laws wait for a solver that takes them (Franks Tract as a 2D block, a two-layer wedge block).
- **Where did this come from?** (#196): pick a place on the water in the Delta, the Bay or the coast, and the viewer traces the water there at the time shown back on the published flows, up to the 14 days they hold. It shows where that water was 6 hours, 1, 3, 7 and 14 days before, its share in each bay and reach, and the share that came in from each river, the land's drains, the sea and the other inflows, with when. The shares add up to the whole. It traces the water, a conservative tracer: decay and settling are not run backward. The rivers above the Delta are not traced back yet; water the Delta takes in from a river is shown as from that river.
- **A real release traced back** (#196): the USGS's dye, poured into the San Joaquin at Mossdale at noon on 28 April 1997 and sampled hourly downstream (Oltmann 1998), is traced back on that spring's flows (DWR's historical inputs) from Stockton, Turner Cut and Middle River, and scored on when the water passed Mossdale and where it was at noon. The same network engine as the viewer's now runs from Python too, for runs like this on the runner. The scores go on the validation page once the runner has run it (tools/validation/backtrace).
- **Residence time, exposure time and return coefficient** (#197):
  - **For a release:** each place it enters.
  - **Maps by tide:** spring and neap maps for the Bay and the Delta, shown in the viewer under Display, "Time in the water".
  - **How the Delta's are made:** each night on the Delta's published flows (`fdmr_runner.network_timescales`), water is put in at high water along every channel east of Chipps Island. Water that leaves past the line on the ebb and comes back on the flood counts as returning.
  - **First run** (1 Dec 2026's flows, run by hand): of the water put in at spring tide, 45% had left the Delta after 5.9 days and 13% had come back after leaving. The return coefficient was 0.067 at spring tide and 0.045 at neap.
- **The coast's radar check** scores WCOFS's top level and shows a steady offset as one; WCOFS's 40 levels are kept for full-3D runs (#149, #150).
- **The outfall's share of the channel**: the substance panel says when a release's flow is more than 5% of the channel's (#160).
- **Survey water check on DWR's historical inputs**, 2015–2024, with r² beside MacWilliams et al. 2016's benchmark (#184; runner job pending).
- **Land's own salt** for the `soil-store` law: groundwater, fertilizer and peat, each sized from published measurements, not fitted (#191; trial only).
- **McCormack-Williamson Tract** as a tidal pool, built and switched off until its trial (#163).
- **The layered salt-wedge block** (#179), any number of layers, coupled to the Rhine-Meuse network; not published. On a held-out fortnight three layers beat the single-layer network by a fifth (median RMSE 1,632 against 2,047 mg/L chloride); two layers were worse.
- **The Columbia River** (#194), a third region: the tidal Columbia from Bonneville Dam to the bar, the tidal Willamette and Multnomah Channel as one network on our own solver, and the Willamette from Salem to its falls. Built from open data (NHD's lines, NOAA's CUDEM bathymetry), driven by the sea's level at Cape Disappointment, Bonneville's outflow and the gauged rivers. Each cycle checks it against NOAA's levels at Astoria, Skamokawa, Kalama and St Helens, with NOAA's own model of the estuary, SSCOFS (CREOFS's successor), scored beside it on the same readings: in the first week SSCOFS's tide was closer (0.12-0.14 m against 0.20-0.39 m), and ours is damped upriver with the Rhine-Meuse's Manning's n carried over unfitted (#201). Its flood stages are the Weather Service's at Wauna and Oregon City. Live since 2 Dec 2026 at https://tripofisch.com/sturgeon/columbia/: hourly at :35 and nightly at 09:35 UTC.
- **Each region on its own timetable**: cycles staggered by region (Bay-Delta :20, Rhine-Meuse :50).
- **The North Sea off the Rhine-Meuse delta** (#148): Copernicus Marine's North-West Shelf model (the Met Office's, 1.5 km, hourly, a 7-day forecast renewed daily), cut to a box from the Scheldt's mouth to north of IJmuiden. It is published as the coastal reach `sea`: currents, salinity, temperature and sea level, the past 14 days and the forecast. The tidal network's channels hand their parcels to it where they enter its water. It is fetched nightly once the runner's Copernicus Marine account is in (runner job pending).
- **Rhine-Meuse intakes at risk of salt** (#195): each hourly run publishes the modelled chloride at three intakes. They are the Hollandsche IJssel at Gouda, the Brielse Meer's feeding canal off the Oude Maas, and the Lek at Bergambacht. For each, the run gives the mean over the past day and the highest over the forecast. None has a live chloride reading to judge it by.
- **New substances** (#135): selenium, with a white sturgeon tissue estimate from the Bay's food-web factors (Presser & Luoma 2013) against the North Bay TMDL's targets; PFOS and PFOA, judged against EPA's 2024 water and tissue criteria; legacy firefighting foam; zinc and cadmium; and acid mine drainage of Iron Mountain's make-up.
- **Two historical experiments** (#169, #170), defined and scored but not yet run: the Mossdale tracer releases of 2000–01, against the Fischer Delta Model's results (SJRG-24), and the 1977 Dutch Slough drought barrier, forced from what was measured that year, against the surveys' salinity. Each runs on DSM2 and on our own solver and transport.
- **New Rhine-Meuse checks**: Gouda's level, and chloride at the Spijkenisse bridge and at Kier 2 behind the Haringvliet sluices. All three are held out of every fit (#195).
- **The Western Scheldt** (#195):
  - In the Rhine-Meuse network as a water of its own, 57 km from Vlissingen to Bath, its levels set at both ends from Rijkswaterstaat's measured levels and forecasts.
  - It is judged on the network's Manning's n, never refitted there. Across four gauges the tidal range comes within 4% on a 4–5 m tide (Willmott 0.99).
  - Its chloride is too fresh: its sea boundary borrows Hoek van Holland's chloride, as no station at its mouth gives readings.
- **More Rhine-Meuse checks**, all held out of every fit (#195):
  - Kier 1, 3 and 4 and Middelharnis's buoy on the Kier's salt limit;
  - the Western Scheldt's levels at Terneuzen, Hansweert, Ossenisse and Baalhoek, and its chloride at Ossenisse and Terneuzen.
- **What-ifs** (#157-#159): a breach can widen from a starting width over set minutes, and close at a set time (for hindcasts); a river levee breach (`river-breach`, a rough guide: a sink on the river with the floodplain as a pool); one run of each menu item per period, shared by whoever asks. The breach sites from #157 are listed in islands.toml.
- **Starting the salinity from the gauges** (#192; trial only). Our own transport block can start a forecast from the gauges' salinity: the model's state is corrected toward each gauge's tidal-day mean by optimal interpolation along the channels, in log space on the excess over the rivers' own conductance. A hindcast skill check scores forecasts from the gauges against the model's own start. It scores them at eight gauges the analysis never sees: the validation page's five EC checks and three interior stations. Nothing published changes: the Delta's published salinity is DWR's QUAL, which cannot start from the gauges, and the option stays off (`use = false`). The check on the 2 Dec 2026 run passed its rule. Over 30 forecasts, the held-out gauges' mean relative error on the first day halved, from 0.33 to 0.16, or to 0.13 with three daily analyses. It was still 28% lower at day 13. Going live waits on our block publishing the Delta's salinity (#214; tools/validation/assimilation).
- **A hindcast of the 2004 Jones Tract flood** (#158): DWR's historical study run through June 2004 with DWR's own flood switched off and our breach in its place at several weir coefficients, scored against the island's reported fill, DWR's DSM2 inflows, the tide inside and the tides' drop and salinity at five CDEC stations (runner job pending). A hindcast that starts before DWR's 2026 input set reaches (October 2006) runs on DWR's 2023.01 historical update, and stops with an error if that set is not installed.
- **Engine pieces made region-neutral** (#180): the rivers read each gauge's forecast through its source's adapter, so a new forecast source is an adapter, not an edit to the publish; the cycle's own scripts are now checked for place names; and a seams list keeps external models' names (DSM2, NOAA's and Copernicus Marine's models) out of new engine code.
- **Our solver's tidefile without HYDRO** (#144), for the Bay-Delta's `flows = "ours"` (still off; the published flows stay HYDRO's). The tidefile's layout is what QUAL and GTM build their grids from: the input tables, the computational points, the virtual cross-sections, and the external flows' order and connections. Old: HYDRO ran over the run's first day only to write it. New: the DSM2 driver writes it from DWR's inputs, as HYDRO writes it, and HYDRO is not run at all. On the live run of 29 November 2026 it matched HYDRO's byte for byte, except the last bits of some virtual cross-sections, which only GTM reads (runner check of QUAL on both pending).

- **A quick look at a what-if** (#193): the editor's "Quick look" answers "roughly what happens to the Delta's salinity and X2 if ..." in seconds, beside "Send to runner", which stays the answer to trust. It comes from an emulator trained only on the model's own DSM2 runs (four experiment years, 2015, 2018, 2021 and 2023, and the recent live and hindcast runs). Per station, its form is Denton's antecedent-outflow salt law (Denton 1993), from the run's own net flow, the exports, the tide and the river and sea waters' salinity, six numbers each. Every answer is a mixture of river and sea water, and more outflow never makes it saltier. The full run's own salinity is moved by the emulator's change. It takes a changed release or a change at the Delta's boundary flows; breaches, gates and barriers go to the full run. Outside the range it was trained on, it says so and defers to the full run. Its error against the full model, each year left out of its training in turn, typical days apart from the extremes, is on the validation page with that range. On the first training X2 is within 1.3 km (RMSE) and the western Delta's stations follow the model closely (Nash-Sutcliffe 0.85 to 0.98 from Port Chicago to Emmaton), but the interior and south Delta do not (0.5 or less, Turner Cut none). The quick look gives no answer at a station below 0.5, and says so: those go to the full run. Not the published forecast.
- **Years, not weeks, of the Delta against its gauges** (#132; tools/validation/long_reruns). DWR's DSM2 on DWR's historical inputs, a water year at a time, from 2015 to 2024: every class in both valleys (critical 2015, 2021 and 2022; dry 2020; below normal 2016 and 2018; above normal 2024; wet 2017, 2019 and 2023), the floods of 2017, 2019 and 2023 and the droughts' summers. Flow at 12 gauges, stage at 11 and salinity (EC) at 23, every 15 minutes, raw and tidally filtered apart, with the tide's timing and phase, the spring-neap range and skill against each gauge's own climatology. The scores go on the validation page once the runner has run the years; 2008, 2011 and 2014 follow on DWR's older input set.
- **More of the validation page from files, not prose** (#132): the channel shapes' held-out check, the Bay's layers against USGS's cruises, the bloom and sturgeon rules against the surveys, and our solver beside DSM2 each cycle now show their numbers there. Each cycle's station checks (the map's stations, the Delta's net flows and sediment) also give the standard measures, raw and tidally filtered apart. The forecasts are scored against climatology too, once the store holds three years at a check point. And NOAA's published skill for its San Francisco Bay forecast system (Peng et al. 2014; NOAA's NOS CS 57, 2023) is set beside ours.

## Fixed

- The old experiments and blocks pages redirect to the validation page and the editor (#154).
- Rhine-Meuse no longer asks for a seabed it doesn't have (#165).
- The seams check no longer skips a checkout under `.claude` (#140).
- The Sacramento's network channels above node 330 are no longer drawn twice (#189).
- The Rhine-Meuse network could no longer be rebuilt (#153). Rijkswaterstaat's bed-level service renamed the value it returns by 1 Dec 2026, so every point read as unsurveyed. Both names are now read.
