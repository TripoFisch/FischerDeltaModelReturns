Sturgeon's next release is milestone 2.0. These notes grow as each piece is merged and deployed; the release is not tagged yet. Everything below is live unless it says otherwise.

**Live:** [San Francisco Bay-Delta](https://tripofisch.com/sturgeon/bay-delta/) and [Rhine-Meuse](https://tripofisch.com/sturgeon/rhine-meuse/).

## Model rule and default changes (old → new)

- **Fishing forecast rules** (#190, approved by the owner 30 Nov and 1 Dec 2026, from the fish surveys only; the anglers' survey is not used):
  - **Green sturgeon:** the flag covered water of 8.8–32.1 psu; it now covers 0–32.1 psu, reaching the Delta's fresh water, where most green sturgeon the surveys catch are found. Salvage at the export pumps meets them in every month (#183).
  - **Striped bass:** every month counted the same; each month is now weighted by how often the surveys catch adult-size fish, highest April–June (May 0.81, June 1), lowest August–October (about 0.1).
  - **American shad:** the season followed the 1970s–80s Clarksburg trap catch, March–June with a May peak; it now follows the surveys: May 0.71, June 1, July and August 0.58, almost nothing in March and April.
  - **Fall-run Chinook:** August–November counted equally; now August 0.1, September 0.55, October 1, November 0.4 and December 0.3 until the season closes on 16 December.
  - **White sturgeon:** unchanged.
  - **Wording:** the forecast speaks of the conditions where these fish are usually found, not of salinity bringing them.
- **Little Franks Tract** (#168): its pool held DWR's grid-table volume below 0 m NAVD88 (1,654 acre-ft); it now holds what DWR's 2020 survey found (999 acre-ft), and is drawn on the survey's outline instead of a disc.
- **Delta banks** (#139): no Delta channel had a bank type, and a bank's type set only what strands. Now 72 channels round Suisun Marsh, Sherman and Browns Islands and Big Break are typed by their nearest shoreline, and each bank type's Manning's n (USGS WSP 2339) sets how fast a floating slick mixes to the banks. Sheltered riprap (ESI 8C) now counts as riprap, on the Bay's shores too.
- **Crossing into the Bay** (#162, #197): "come in through the Golden Gate" counted a parcel again each time it left past the coastal join and came back; each parcel is now counted once.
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
  - Its tidal pool (still off) has the same openings and starts at the tide's mean level, 1.46 m. The tract is counted once: as the pool when pools are on, as flooded ground when they're off.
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

## New

- **Where did this come from?** (#196): pick a place on the water in the Delta, the Bay or the coast, and the viewer traces the water there at the time shown back on the published flows, up to the 14 days they hold. It shows where that water was 6 hours, 1, 3, 7 and 14 days before, its share in each bay and reach, and the share that came in from each river, the land's drains, the sea and the other inflows, with when. The shares add up to the whole. It traces the water, a conservative tracer: decay and settling are not run backward. The rivers above the Delta are not traced back yet; water the Delta takes in from a river is shown as from that river.
- **A real release traced back** (#196): the USGS's dye, poured into the San Joaquin at Mossdale at noon on 28 April 1997 and sampled hourly downstream (Oltmann 1998), is traced back on that spring's flows (DWR's historical inputs) from Stockton, Turner Cut and Middle River, and scored on when the water passed Mossdale and where it was at noon. The same network engine as the viewer's now runs from Python too, for runs like this on the runner. The scores go on the validation page once the runner has run it (tools/validation/backtrace).
- **Residence time, exposure time and return coefficient** for each place a release enters, with spring and neap maps for the Bay (#197).
- **The coast's radar check** scores WCOFS's top level and shows a steady offset as one; WCOFS's 40 levels are kept for full-3D runs (#149, #150).
- **The outfall's share of the channel**: the substance panel says when a release's flow is more than 5% of the channel's (#160).
- **Survey water check on DWR's historical inputs**, 2015–2024, with r² beside MacWilliams et al. 2016's benchmark (#184; runner job pending).
- **Land's own salt** for the `soil-store` law: groundwater, fertilizer and peat, each sized from published measurements, not fitted (#191; trial only).
- **McCormack-Williamson Tract** as a tidal pool, built and switched off until its trial (#163).
- **The layered salt-wedge block** (#179), any number of layers, coupled to the Rhine-Meuse network; not published. On a held-out fortnight three layers beat the single-layer network by a fifth (median RMSE 1,632 against 2,047 mg/L chloride); two layers were worse.
- **The Columbia River** (#194), stage 1: built and run by hand, not yet live.
- **Each region on its own timetable**: cycles staggered by region (Bay-Delta :20, Rhine-Meuse :50).
- **The North Sea off the Rhine-Meuse delta** (#148): Copernicus Marine's North-West Shelf model (the Met Office's, 1.5 km, hourly, a 7-day forecast renewed daily), cut to a box from the Scheldt's mouth to north of IJmuiden. It is published as the coastal reach `sea`: currents, salinity, temperature and sea level, the past 14 days and the forecast. The tidal network's channels hand their parcels to it where they enter its water. It is fetched nightly once the runner's Copernicus Marine account is in (runner job pending).
- **Rhine-Meuse intakes at risk of salt** (#195): each hourly run publishes the modelled chloride at three intakes. They are the Hollandsche IJssel at Gouda, the Brielse Meer's feeding canal off the Oude Maas, and the Lek at Bergambacht. For each, the run gives the mean over the past day and the highest over the forecast. None has a live chloride reading to judge it by.
- **New substances** (#135): selenium, with a white sturgeon tissue estimate from the Bay's food-web factors (Presser & Luoma 2013) against the North Bay TMDL's targets; PFOS and PFOA, judged against EPA's 2024 water and tissue criteria; legacy firefighting foam; zinc and cadmium; and acid mine drainage of Iron Mountain's make-up.
- **Two historical experiments** (#169, #170), defined and scored but not yet run: the Mossdale tracer releases of 2000–01, against the Fischer Delta Model's results (SJRG-24), and the 1977 Dutch Slough drought barrier, forced from what was measured that year, against the surveys' salinity. Each runs on DSM2 and on our own solver and transport.
- **New Rhine-Meuse checks**: Gouda's level, and chloride at the Spijkenisse bridge and at Kier 2 behind the Haringvliet sluices. All three are held out of every fit (#195).
- **What-ifs** (#157-#159): a breach can widen from a starting width over set minutes, and close at a set time (for hindcasts); a river levee breach (`river-breach`, a rough guide: a sink on the river with the floodplain as a pool); one run of each menu item per period, shared by whoever asks. The breach sites from #157 are listed in islands.toml.
- **Starting the salinity from the gauges** (#192; trial only, runner job pending). Our own transport block can start a forecast from the gauges' salinity: the model's state is corrected toward each gauge's tidal-day mean by optimal interpolation along the channels, in log space on the excess over the rivers' own conductance. A hindcast skill check scores forecasts from the gauges against the model's own start. It scores them at eight gauges the analysis never sees: the validation page's five EC checks and three interior stations. Nothing published changes: the Delta's published salinity is DWR's QUAL, which cannot start from the gauges, and the option stays off (`use = false`) until the check shows it helps (tools/validation/assimilation).
- **A hindcast of the 2004 Jones Tract flood** (#158): DWR's historical study run through June 2004 with DWR's own flood switched off and our breach in its place at several weir coefficients, scored against the island's reported fill, DWR's DSM2 inflows, the tide inside and the tides' drop and salinity at five CDEC stations (runner job pending).
- **Engine pieces made region-neutral** (#180): the rivers read each gauge's forecast through its source's adapter, so a new forecast source is an adapter, not an edit to the publish; the cycle's own scripts are now checked for place names; and a seams list keeps external models' names (DSM2, NOAA's and Copernicus Marine's models) out of new engine code.

- **A quick look at a what-if** (#193): the editor's "Quick look" answers "roughly what happens to the Delta's salinity and X2 if ..." in seconds, beside "Send to runner", which stays the answer to trust. It comes from an emulator trained only on the model's own DSM2 runs (four experiment years, 2015, 2018, 2021 and 2023, and the recent live and hindcast runs). Per station, its form is Denton's antecedent-outflow salt law (Denton 1993), from the run's own net flow, the exports, the tide and the river and sea waters' salinity, six numbers each. Every answer is a mixture of river and sea water, and more outflow never makes it saltier. The full run's own salinity is moved by the emulator's change. It takes a changed release or a change at the Delta's boundary flows; breaches, gates and barriers go to the full run. Outside the range it was trained on, it says so and defers to the full run. Its error against the full model, each year left out of its training in turn, typical days apart from the extremes, is on the validation page with that range (runner job pending). Not the published forecast.
## Fixed

- The old experiments and blocks pages redirect to the validation page and the editor (#154).
- Rhine-Meuse no longer asks for a seabed it doesn't have (#165).
- The seams check no longer skips a checkout under `.claude` (#140).
- The Sacramento's network channels above node 330 are no longer drawn twice (#189).
- The Rhine-Meuse network could no longer be rebuilt (#153). Rijkswaterstaat's bed-level service renamed the value it returns by 1 Dec 2026, so every point read as unsurveyed. Both names are now read.
