# Fischer Delta Model Returns: User and Engineering Specification

For the current implementation see the [architecture](../ARCHITECTURE.md) and [regional inventory](regions/README.md). This specification preserves the original scope and decisions.

Original design: Version 1.0 · 24 November 2026. Implementation reconciliation:
5 December 2026. Dated decisions and planned features below are historical design
context, not evidence they are enabled. See [current model status](current-model.md)
for the audited default/research split and [the lab notebook](https://tripofisch.com/sturgeon/lab-notebook/)
for actual validation outcomes.

## 1. Summary

Fischer Delta Model Returns is a free web app that shows how water is moving between Shasta Dam and the Golden Gate, now, over the last 14 days and over the next 14. It shows the water's temperature and salinity, where a pollutant or a new outfall released anywhere in it will travel, and what a levee breach or a change in dam release would do. Everything plays as a movie of moving particles on a zoomable map.

On tripofisch.com it is called **Sturgeon**. It is available at [tripofisch.com/sturgeon/](https://tripofisch.com/sturgeon/), listed under Utilities, run entirely on hardware we own, and be free software under the GNU General Public License. The code lives in the FischerDeltaModelReturns repository.

**Key decisions**

| Topic | Decision |
| --- | --- |
| Extent | Shasta Dam to the Golden Gate |
| Conditions | One timeline: the last 14 days, now, and a 14-day forecast. The past window rolls forward and is always kept up to date; nothing older is replayed |
| Delta engine | DSM2 HYDRO/QUAL remains the default (`flows = "external"`). Our own solver runs beside it as a shadow and publishes its own water, EC transport and represented flooded-cell geometry as a selectable version. Its transport warms on HYDRO before transfer to the expanded solver grid; research assimilation stays off. Earlier switch criteria and comparisons below are dated experiments, not proof of superior current forecast skill |
| River above Sacramento | Our own routing model using Hugo Fischer's dispersion method |
| Bay below Chipps Island | NOAA's Bay current forecast, fetched as data; our own tracking on top. The Delta hands off to the Bay at Chipps Island, with Martinez as the fallback if Phase 0 rules Chipps out. Past the Bay, NOAA's West Coast forecast carries the water on to the shelf break (#113) |
| Release times | Now, any time in the forecast, or any time in the last 14 days |
| Data and compute | Fetch public data freely; all modelling and display on our hardware |
| Server | Live publishing stays in the capped model-runner container on `webserver`, separate from the web edge. The owner-authorized Bay compute container on the new shared Proxmox host runs isolated research and weather collection within its 8 logical CPU / 32 GiB allocation; see [compute operations](../runner/compute/README.md). Other workloads and the web edge are outside its scope |
| Movie length | 14 days back and 14 days forward. The colour fades as certainty fades into the forecast |
| Engine and regions | One engine for any geography: a shared math library, and model kinds picked reach by reach in each region's package. Launch ships one region; a second, the Rhine-Meuse delta, runs live with six river reaches and its tidal branches on our own solver (#23, #152); the Mississippi, the Thames, the Nile and others are later candidates |
| Display | Moving particles show the water's direction and speed everywhere, always; particles carrying a pollutant take its colour |
| Map layers | Toggles choose what colours the water (plain, contaminant, speed, temperature, salinity, sediment, water level, depth), whether flow is shown moment by moment or net over the tides, and which overlays are drawn, including the X2 line and measured station readings |
| Temperature and salinity | Computed on the server for every reach and shown as layers in version 1 |
| Releases | All at once, continuous for a set time, or an ongoing outfall such as a sewage plant discharge; optional steady breakdown by half-life |
| What-if scenarios | Changed dam releases and levee breaches, picked from a menu and run on the server when a visitor asks. The visitor is told it takes a few minutes; the result is kept until the next cycle, so the next person gets it at once. When the whole server has been quiet for a sustained stretch, the model runner also works through the menu in spare time. Built in 2.0 for the owner only, from the model editor (sections 3.7, 7.6; #130, #131) |
| UI and compute | The UI only displays; the compute only computes. They talk through one interface and could run on separate machines. In version 1 the compute engine runs on the visitor's device |
| Plug-ins | Model kinds and math components are plug-ins behind fixed interfaces; the format and parcels carry a depth axis from the start, so 3D mixing models can be added later |
| Release locations | Anywhere in the modelled network, including the San Joaquin side of the Delta up to Vernalis |
| History | A simple text History page, written by the owner and added to over time. No historic layers and no outside sources. This is a visualization project |
| Original FORTRAN | Not used; ownership not pursued |
| License | GNU GPL version 3 or later for code (since 28 Nov 2026; PolyForm Noncommercial 1.0.0 before), CC BY 4.0 for written content |
| Commercial use | None |

**Not yet verified.** Each item below is a Phase 0 task in section 10.

- DSM2's forecast mode, driven by our live inputs. The native build already runs DWR's historical study: HYDRO does 14 days in 13 seconds and QUAL in 4 (section 9.3). Answered: it now runs on our live inputs in every Delta cycle (section 7.2).
- The exact live feed for every DSM2 boundary input.
- Whether NOAA's Bay mesh resolves Suisun Bay up to Chipps Island well enough for the handoff there (section 7.4). Answered 25 November 2026: it does, and the line has since moved east (section 7.4).
- Enough USGS field measurements and conductance records on the river to calibrate water velocity and dispersion.
- How long one DSM2 run takes, which sets how long a visitor waits for a what-if.
- A public source for levee locations and island floor elevations in the Delta.

This is version 1.0, the agreed specification for the build. Everything in it is decided unless marked *to confirm*; those items are checked in Phase 0. The decisions log in section 10 records what was decided and when. The build plan, with notes on how each piece was built, is kept as a record in [history.md](history.md); the remaining work is in the repository's issues, by milestone.

## 2. Method lineage

This is a visualization project. Hugo B. Fischer's two main methods are its working core, and they are used because they are the right methods, not for their history.

| His method | Where it runs in the app |
| --- | --- |
| Longitudinal dispersion in natural streams ([Caltech thesis, 1966](https://thesis.library.caltech.edu/9180)) | The river from Keswick to Sacramento: how a slug of pollutant stretches as it travels |
| Lagrangian parcel tracking, from the Fischer Delta Model | The tracer engine everywhere: the pollutant is carried as parcels of water |
| The Fischer Delta Model | The ancestor of DWR's DSM2, which supplies the Delta flows |

The app is built from published methods only. The original code, papers and studies are not used in the models. There is a simple text History page, which the owner writes and adds to over time from his own originals; it needs nothing from outside sources. There are no historic layers.

## 3. User specification

A visitor watches the water move: as it is now, over the last two weeks, or over the next two. They choose what the map shows, such as temperature or salinity. They can pick a point on the water, describe what was released or what a new outfall would discharge, and watch where it goes, or ask what a levee breach would do.

### 3.1 Who it is for

Curious members of the public, students, boaters and anglers, and people who know the Delta. It is an educational tool. It is not for emergency response, permitting or legal use, and every screen says so.

### 3.2 The map

- Opens on the whole system, Shasta Dam to the Golden Gate, with the modelled waterways highlighted.
- Zooms smoothly from the whole system down to a single slough.
- Shows place names, towns, bridges, dams, pumping plants and gauging stations.
- Shows current conditions before any pollutant is added: particles drifting with the water in every reach, showing its direction and speed, and the state of the tide. In the Delta and the Bay the particles visibly turn around with the tide.
- States when the conditions were last updated.

### 3.3 Adding a pollutant or an outfall

The user presses "Add pollutant" and clicks or taps the water. The point snaps to the nearest modelled channel. A short form then asks:

| Question | Choices | Default |
| --- | --- | --- |
| How is it released? | All at once; continuously for a set duration; or as an ongoing outfall (#130) | All at once |
| How much? | All at once: a mass, or a volume with a concentration. Continuous or outfall: a flow rate with a concentration, such as millions of gallons a day at milligrams per litre | None; required |
| When? | Now, a chosen time in the forecast, or a chosen time in the last 14 days | Now |
| Does it break down? | No, or a half-life | No |

Version 1 treats the pollutant as dissolved: it moves with the water and does not float or sink. In the Delta it may instead stick to the mud, by its partition coefficient (section 3.12). It can break down at a steady rate, given as a half-life, which covers, for example, the die-off of bacteria from sewage.

**The substance library (#32).** The form also offers real substances, each with its sourced properties in `substances/substances.toml`, shared by every region: oils (crude, diesel, gasoline, a ship's bunker fuel), shipping containers adrift, raw sewage (its oxygen demand, ammonia and bacteria), nitrate and phosphate, copper and mercury, and two pesticides (bifenthrin and chlorpyrifos). An oil evaporates and strands on banks by their type; a sewage's breakdown sags the oxygen; metals and pesticides partition to the mud; each is taken up at its own rate in each kind of place (channel, tidal wetland, flooded island, forebay). The mass balance shows where it ends up, and the panel offers a containment boom and skimmers. A release floats, dissolves or sinks (section 3.5). Up to five releases and outfalls can be on the map at once. The contaminant layer shows them combined, or one at a time if the user picks one.

**Outfalls (#130).** An outfall is a new continuous discharge, such as a new or enlarged sewage treatment plant outfall. It runs from its start time to the end of the timeline. Started at the beginning of the past window, it shows the steady plume the outfall settles into, and how each tide works it back and forth. Its amount is given per hour. The outfall's own flow is not added to the channel's flow. The app says so where the outfall's flow is more than 5% of the channel's (#160): the outfall's flow is its volume over its run, and the channel's is the mean of speed × depth × width where it enters, ebb and flood alike, over the outfall's first 25 hours (a tidal day) or its whole run if shorter. It does this for any substance released as a volume over a time; it cannot where the channel's width is not published, or in open water (a mesh reach), which has no channel.

A release in the past answers "if something went in three days ago, where is it now, and where is it going?" It plays forward from the past release time through now and on into the forecast.

### 3.4 The timeline and the movie

There is one timeline, from 14 days ago through now to 14 days ahead, and three ways to use it.

| Mode | What it shows | Time |
| --- | --- | --- |
| **Now** (the default on opening) | The water as it is moving at this moment | Stands still at now. The particles keep moving over the current flow, sped up so the motion is visible |
| **Last 14 days** | Model reconstruction of tides, release changes, storms and pumping | Model history, informed by observations but still subject to model and input error; its display weight is one, not a probability of correctness |
| **Next 14 days** | The forecast | Plays forward from now, fading as certainty fades |

- The past window rolls: each day the oldest day drops off and the newest is added, so it is always the last 14 days.
- Particles show the flow in every mode, with or without a pollutant (section 8.4).
- The movie can run straight through, from 14 days ago to 14 days ahead. A "Now" button jumps back to the present at any time.
- With a pollutant, the movie plays forward from the release time.
- Controls: play, pause, speed, and a time slider with the date, the tide state and a "now" mark.
- The plume is drawn as the particles carrying it: the same moving particles that show the flow, coloured by concentration, with a legend. Zoomed out to the whole system, where particles are too small to see, the channels and Bay are coloured instead (section 8.4).
- The leading edge and the peak are marked.
- The forecast runs 14 days. The further ahead, the less certain, and the display shows that: as certainty fades, so does the plume's colour, until a plume far into the forecast is a pale wash over the map. The time slider is shaded the same way, so the user can see where each reach passes from solid forecast into assumption. Section 8 gives the limits for each reach and how certainty is worked out.
- Read-off answers use three display labels: "model history" in the past window, "forecast" at higher display weight, and "rough guide" below one half. These thresholds are interface settings, not calibrated skill probabilities. Station readings are separately identified as observations.

### 3.5 What the map shows: layers and toggles

The particles always move with the water. The user chooses what colours them and what else is drawn.

**Colour the water by** (one at a time)

| Choice | What it shows | Computed by |
| --- | --- | --- |
| Plain water (the default) | Neutral particles: direction and speed only | The flow field |
| Contaminant | Concentration of the user's releases and outfalls. Chosen automatically when a release is added | The compute engine (section 4.2) |
| Speed | How fast the water is moving | The flow field |
| Temperature | Water temperature | The server (section 7.5) |
| Salinity | Salt content, from fresh river water to the ocean | The server (section 7.5) |
| Sediment | Suspended mud, in the Delta only (section 3.12) | The server (section 3.12) |
| Water level | Height of the water surface against its own mean level at each place: tides, flood rises, a filling island | The flow field |
| Depth | The water's depth over the bed: the Delta's over DWR's cross-sections, the Bay's over NOAA's model bathymetry (issue #48) | The server |

When the water is coloured by something other than contaminant, any active plume is drawn as an outline, so it is not lost.

With temperature or salinity chosen, an "In the Bay, at" control picks the Bay's whole depth (its mean, the default) or its top, middle or bottom third (issue #122). Outside the Bay the map shows the whole depth.

A spill at sea (issue #114): placing a release offers, beside a click on the water, the region's places at sea (a wreck, the bar's channel, where the lanes meet). A place no published mesh holds in the cycle shown (the coastal reach's water, when that reach is not in it) is greyed and says so, rather than placing nothing. What floats there rides the surface current, plus its windage of the wind (1-4%, as NOAA's GNOME) and the waves' Stokes drift on the open coast; it evaporates as its oil does, and strands where it meets a shore NOAA's Environmental Sensitivity Index types, refloating at that shore type's rate; the mass balance shows what is ashore by shore type. How it is carried is checked against OpenDrift's OceanDrift on cases with exact answers (a current with wind, an eddy, Stokes drift alone), with OpenDrift run as its own program: the two end within 10 m of each other after 12 hours, on the check page (`tools/validation/spill_crosscheck`).

"Where the flood comes from" shows where the water each flood carries in through the Golden Gate was 6, 12 or 24 hours before (issue #110): parcel runs on the Bay's published fields, traced back in time each night (`fdmr_runner.exchange`), with how much of it was out past the model's open sea. The same runs give each ebb's return fraction (the share of its water back inside after one, two and three floods), each bay's water age, and the ocean's share of each bay from its salinity beside the parcels' share, on the check page.

A "Currents in the Bay, at" control moves the flow particles on the Bay's surface currents (the top 2 m), its depth mean (the default) or its currents near the bed (issue #111). A release in the Bay floats, dissolves or sinks: a floating one rides the surface currents, a sinking one the near-bed currents, a dissolved one the depth mean; by default it does what its substance does. These views exist for NOAA's own forecast hours; past them every parcel moves on the depth mean. On a phone the Bay's currents are its depth mean only, and the control says so.

**Show the flow as** (one at a time)

| Choice | What it shows |
| --- | --- |
| Moment by moment (the default) | The flow at each instant. Tidal water sloshes back and forth |
| Net flow ("Averaged over the tides" in the menu) | The flow averaged over the tides: where the water is actually going over a day. It shows, for example, Old and Middle rivers running backwards toward the pumps |

**Overlays** (any combination)

- Gauges and stations, with their latest readings. These include measured values the model does not compute, such as dissolved oxygen and turbidity.
- Dams, pumping plants, gates and barriers, with their current state and pumping rates.
- Levees and breach sites, used by the what-if tool (section 3.7).
- Landmarks used for arrival times, and place names.
- Flood stages (issue #48): each published flood stage's gauge, and the shore of the stretch it stands for coloured by the water against it (below, at action stage, minor, moderate or major flood); the water itself shows red in the plain and water-level colourings where it is over flood stage; and, beside a stretch over flood stage, the land lower than the water, labelled as a map of ground height, not a flood forecast.
- The X2 line ("Where fresh water meets salt (X2)" in the menu): a standard Delta measure of how far the sea reaches inland. Jassby et al. (1995, ref:jassby1995) define it at 2 psu near the bed; the line drawn follows DWR's daily X2, where the Delta model's tidally averaged conductance along the estuary's axis first falls below 2.64 mS/cm, walking up from the sea (`fdmr_runner.isohaline`). X2 near the bed, from the Bay model's bottom layer, is published beside it.
- The seabed (issue #107): the bottom from the Delta to past the shelf break, from the surveys a region lists (tools/seabed.py), as depth colours, relief shading and labelled depth contours, each a toggle; the depth and its survey under the pointer; and where the Bay model's own bed differs from the survey. Water only, as the basemap maps it.
- Chart overlays (issue #108): from NOAA's electronic navigational charts (tools/enc.py), the shipping lanes and precautionary area, anchorages and the main channel; wrecks and obstructions, each with what its chart says of it; and the marine sanctuary's boundary. Each feature names its chart's edition. Not for navigation.
- Map style: dark, or light (issue #107), the visitor's choice, kept between visits. Aerial imagery is not built.

**Where the controls sit** (issue #176). The map takes the screen. A slim strip at the foot holds the time (Now, Last 14 days, Next 14 days, the slider, and play and speed when playing), "Add pollutant" and a Display button. The Display button opens the display menu and hides it again; Escape closes it too. The menu is a drawer at the side on a desktop and a sheet from the foot on a phone. Its groups each fold: the pollutant's account (once one is released), Model (where the region publishes more than one model version, #172), Water (colour by, currents at, the depth shown, flow as), Show (X2, stations, landmarks, dams, flood stages, where the incoming tide was), Seabed, Nautical charts and Map style. Whether the menu is open, and which groups are folded, are kept between visits. It starts open on a desktop and hidden on a phone. A legend shows only while its layer is on. A longer explanation sits behind an "i" beside it. The menu's names are plain words, with the expert's term in brackets where there is one ("Where fresh water meets salt (X2)", "How close to flooding (flood stages)"), and every control and choice has a one-sentence tooltip saying what it shows and why to turn it on.

**Help on settings** (release 1.2). A button at the top of the menu opens a key to every setting in a new tab (`/sturgeon/<region>/help/`), grouped as the menu is, with the time strip after it: for each, what it is, what the map shows (with the map's own colours, taken from the modules that draw them), when it helps, and the science words in plain ones (salinity in psu, conductance, turbidity and suspended sediment, flood stage, the tide against the net flow, the depth views, X2 and how it is worked out). The words are the app's (`text/en.json`); where a setting differs by region they are the region's own (`regions/<id>/text/en.json`, as the legends are, #155). The page leaves out the settings the region's map does not have, by the region's published files, and names them. The "i" notes link to their entry. Placing a release opens its form above the strip. The map's header names the release that made the cycle and its build (issue #171), as do the two pages below.

**Model versions** (issue #172, 3.0). A forecast can come from more than one model, published side by side as model versions, so that a newer model can be seen and scored before it replaces the one in use. The region names its versions and its default. The Display menu's Model group chooses one: each choice's tooltip says what it is, and under it the menu says which parts of the water the version works out itself ("the Delta: flow, water level, saltiness") and that everything else is the default's. The choice is kept between visits, and the address can ask for one (`?version=`). The whole map follows it: the water, its colours, the stations' model readings and the forecasts made from them. The header names the version shown beside the release. A version the forecast does not hold falls back to the default, and the map says so. The validation page scores each version's forecasts on its own. A region with one version, such as the Rhine-Meuse, shows no choice. For the Bay-Delta, the default is DSM2 and the other is our own solver (a trial): the owner decided on 1 December 2026 that our solver ships first as a version beside DSM2, and becomes the default once it is no worse than DSM2 at the gauges for flow and salinity, within 5% (#179). docs/format.md, "Model versions", gives the layout.

Two pages per region, beside its map and linked from the map's header (issue #131; decided by the owner 29 Nov 2026). Each loads only its own region's files.
- **How the forecasts did** (`/sturgeon/<region>/validation/`). Each night's scores of every day's forecast of every later day, at every check point (`validation/forecasts.json`), are drawn as a matrix of the day made against the day forecast. Each square is coloured by skill against persistence, or against the source model where the reach publishes one, or by bias or RMS error. The page also shows skill by how far ahead, station by station, and which model version made each day's forecasts. A station picked is drawn hour by hour over the 30 days (issue #146, `validation/series.json`): what it measured, beside each day's forecast, persistence and the source model's own forecast. Below these are the experiments, each station run as it was and without the intervention against the measurements, and the region's other checks, its dye clouds among them.
- **The model editor** (`/sturgeon/<region>/editor/`). The model alone, with no basemap and no water moving. Its layout is geographic, the lines, junctions and meshes where they are; a toggle switches it to a schematic graph, pushed apart where it crowds (the Delta's interior). Picking a block opens its descriptor:
  - For each process, the law it uses, which can be changed to another the maths register allows for that kind of water.
  - Every value, shown with its source; editing one marks it as a departure.
  - Where each port's inputs come from.
  Below the block (#177), any part can be picked, in either layout or by a search box (a name, "channel 121", "node 330"), and shows what it is and its own values, read-only: a network's channel (its number, length, width, Manning's n, dispersion length, bed at each end, and its two junctions), a junction (the channels it joins, its pools, exports and gates), a pool (its area and bottom), a river's element (its place along the river, width and shape). Every interface between blocks (region.toml `[[handoffs]]`) is drawn as its own mark, labelled with its kind and place, and picking one shows what crosses it, by the block contract's ports on each side. A join whose two reaches' drawn ends lie more than 2 km apart, or where one runs on past the other, is flagged. Editing a part, and carving one out as a block of its own, is #178.
  Beside the blocks are events, which change no block and run only as a what-if (#130): a dam's release set to a flow over a time, and an island's levee breached.
  What anyone can do with the edits, all in their own browser:
  - save them as a what-if file (docs/format.md, "Model edits");
  - propose them as a change: a patch to the region's data, ready for a pull request, every changed value noted with its old value and sources.
  Only the owner, with a key kept in their browser, can send a what-if to the runner, which runs it as its own file set beside the live forecast (#130). The public puts no load on the runner. The editor follows the what-if it sent until it is done:
  - it says which edits the runner made, and how or why not;
  - it links to the map showing the result (`?whatif=<id>`);
  - it lists the region's what-ifs run so far.

The legend follows the choice of colour. Everything in the forecast fades as certainty fades, whatever it is coloured by.

### 3.6 Answers the user can read off

- When the pollutant first arrives at a chosen place, when it peaks, and at what concentration.
- A graph of concentration over time at any point the user clicks.
- Arrival times at a fixed list of landmarks, such as the Delta pumping plants, Rio Vista, Martinez and the Golden Gate.

### 3.7 What-if scenarios: dam releases and levee breaches

**Built in 2.0 (#130), for the owner.** By the owner's decision (#131), anyone can make a what-if in the model editor and save it as a file, but only the owner can send one to the runner, with a key kept in their browser: the public puts no load on the runner. A dam release and a levee breach are kinds of what-if the runner takes (docs/format.md, "Model edits"), beside the editor's changed values and laws. The visitors' menu, spare-time runs and shared runs below are built too (#159; `fdmr_runner.whatif_menu`): the menu is the region's `whatif_menu.toml`, one run per item per 6-hourly period is shared by whoever asks, and the runner works through it in spare time. By the owner's #131 decision a visitor cannot yet start a run (`visitors_may_ask` is off): visitors see the spare-time runs.

Some questions change the water itself, not only what is in it. Each what-if changes the flow field, so it is computed on the server (section 7.6). Every screen showing one says plainly that it is a what-if, not the forecast.

**Dam releases.** The user sees the current Keswick release and can try a different one. The tool shows the expected change in water level and when it reaches the downstream gauges. It also shows that the change in water level arrives before the water released with it, since a wave travels faster than the water carrying it (section 7.1).

**Levee breaches.** Most Delta islands are farmland below sea level, held dry by levees. The user picks a breach site and sees what follows:

- water pouring through the breach and the island filling;
- once full, the island filling and draining with every tide, like a new bay;
- tidal flows across the Delta pulled toward it;
- salinity pushed further inland;
- the changes reaching the pumps.

This is what happened when Jones Tract flooded in 2004. A breach on the river's levees above Sacramento instead spills flow onto the floodplain. A pollutant or outfall can be added on top of a breach, to see how the breach changes where it goes.

**How they are offered.** The user picks from a menu: a few release levels, and a set of breach sites, each with a standard breach opening now.

- What-ifs are run on request. When a user picks one, the server runs it then.
- In spare time, too: when the whole server has been quiet for a sustained stretch, the model runner works through the menu, so some what-ifs are ready before anyone asks (section 7.6). A visitor's request always comes first.
- The app says plainly that a what-if takes a few minutes, shows that it is running, and loads it when it is done. What-ifs are never instant, and the app does not pretend otherwise.
- A finished what-if is kept until the next 6-hourly cycle. Anyone who picks the same one before then gets it at once.
- If two people pick the same what-if, they share one run.
- Custom what-ifs, with any release, any levee, any breach width and any time, come after launch.

### 3.8 Privacy and operation

- No account and no tracking. What the user enters never leaves their device, with one exception: asking for a what-if sends the menu choice, such as "Jones Tract breach", to our server. Nothing else is sent, and nothing that identifies the visitor is kept.
- Works on a phone, tablet or desktop browser.
- If the live data is stale, the app says how old it is and still runs.

### 3.9 Out of scope for version 1

- Oil and other floating spills; sinking material; sediment-bound material outside the Delta. Floating spills in floods are planned in section 3.11, and sediment in section 3.12. Built in 2.0: floating spills in the Bay and on the coast, with wind, waves and stranding (#114), what sinks moving on the Bay's near-bed currents (#111), and the substance library's weathering (#32, section 3.3).
- Chemical reactions other than a steady half-life.
- The heat or salt a release itself carries: a release does not change the water's temperature or salinity.
- Wind effects on the Bay beyond NOAA's own forecast.
- Custom what-ifs: any release, levee, breach width or time.
- The San Joaquin River above Vernalis.
- Any replay older than the rolling 14-day window.
- Bioaccumulation, planned for after launch (section 3.10). Built in 2.0: uptake by kind of place, and the risk to the forecast's fish (#32).
- Flood zones and water out of the channel (section 3.11; #125, 2.0). Levels against flood stage are built (issue #48).

### 3.10 Planned after launch: bioaccumulation

Filter feeders such as oysters, mussels and clams concentrate some pollutants far above the level in the water around them, and stay contaminated long after the water is clean. A dye released at a sewage outfall can turn nearby oysters red for the same reason.

- The user places a virtual shellfish bed: clicks the water, picks a species, and picks a substance from a short menu.
- The app shows the tissue concentration over time beside the water concentration at that spot. It rises while the plume passes and falls slowly afterwards.
- Substances come from a menu of real ones with published uptake and loss rates for each species, such as common metals and some organic chemicals in mussels, oysters and clams. A made-up pollutant has no such rates, so it cannot be used.
- It runs in the compute engine on the concentration history the tracer already produces at that spot. It costs almost nothing, and nothing the user enters leaves their device.
- Like the rest of the app, it is illustrative, not a seafood-safety tool, and every screen showing it says so.

**Later steps.** Many pollutants are taken in with food rather than straight from the water. One famous case in this region is selenium in Suisun Bay clams, passed on to the sturgeon and diving ducks that eat them. Modelling that needs the dissolved pollutant to move onto particles first, which version 1 does not do (section 3.9). Food-web models that carry a chemical from plankton up through shellfish, fish and birds have been applied to San Francisco Bay for PCBs and mercury, and could follow after that.

**Built in 2.0 (#32), as risk to fish, not yet as a shellfish bed.** Each substance is taken up at its own areal rate in each kind of place, at the water's temperature, and what is bound to the mud settles in the pools. For each species of the sturgeon forecast, the release panel shows each day the highest dissolved concentration where the forecast puts that fish. For mercury it also shows an estimate in the tissue: EPA's trophic-level-4 bioaccumulation factor times the region's methylated share, against the Delta's objective of 0.24 mg/kg (or EPA's 0.3 where a region gives none). That is the most a fish living long in that water would reach: no uptake rates for sturgeon were found. Copper and the pesticides are compared with EPA's criteria and fish benchmarks. Since #135, selenium is taken up the food web to a white sturgeon (the region's chain: Presser and Luoma 2013's particulate partition and transfer factors), PFOS and PFOA (and a legacy firefighting foam's PFOS) build up by EPA's 2024 field factors, and zinc, cadmium and an acid mine drainage's cadmium are compared with EPA's criteria. Since #137 every rate is worked out again where each parcel is as it travels, a sewage's bacteria die faster in sunlight, and an oil's emulsion takes up water by Mackay's law. The virtual shellfish bed, with uptake and loss over time, is still to come: no loss rates for sturgeon were found.

**Planned for now, built later.** Like other geographies, bioaccumulation is coming but not first. Version 1 leaves room for it, so it needs no engine changes later:

- The tracer engine can produce the concentration history at any point, which the read-off graph in section 3.6 already needs.
- Each parcel carries the identity of its substance and its phase. In version 1 a parcel is dissolved, or, in the Delta, bound to the suspended mud (`bound` in `crates/fdmr-compute/src/network`, section 3.12). Other phases come with the pollution model (#32).
- A receptor, such as a shellfish bed, is a plug-in kind (section 4.1). It reads concentration histories and writes its own results, without touching the tracer engine.
- The substance and species rates are a data file shared by every region, with a source recorded for each rate.

### 3.11 River levels and floods

Version 1 shows where the water goes while it stays in its channels. This module adds how high it is, where it would leave them, and what that does to everything downstream. It covers:

- spring snowmelt floods;
- extreme rain, such as an atmospheric river;
- a very large dam release, when Shasta, Oroville or Folsom has to let go;
- a dam or spillway failure;
- levee breaches large enough to flood land, not only Delta islands.

The winters of 2017 and 2023 are the kind of events it is for. In 2017 Oroville's spillway failed. In 2023 snowmelt and rain refilled Tulare Lake, a "bonus lake" on long-dry farmland.

**What the user sees.**

- *River level and flood stage.* The water level at each gauge, past, now and forecast, drawn against that point's flood categories (action, minor, moderate and major flood). Along the river the level is shaded by how close it is to flood stage.
- *Where the water would go.* On the map, the land the water would cover at the forecast level, or in a what-if, and how deep. Shading is faded by certainty in the same way as the rest of the app.
- *What it does elsewhere.* Water leaving the river is taken out of the flow downstream, and water returning from the bypasses enters the Delta. A big outflow pushes salt back toward the Bay; when the flood recedes, the salt returns. A pollutant released during a flood follows the water onto the floodplain.
- *How much the land holds.* When a levee breaks, the land behind it fills to a volume set by the terrain: area times depth, read from the land surface height. Water spread on a floodplain is held back and let go slowly. This is floodplain storage: the flood peak downstream arrives lower and later. Some water also soaks into the ground (infiltration) or stays in low spots until pumped out. The user sees how much water left the river, how much the land is holding, and how much has returned.
- *What the flood carries.* A spill during a flood, such as a fuel or oil tank struck by floodwater, is followed across the flooded land and back into the river, the Delta and the Bay. Oil floats and spreads on the surface, unlike the dissolved pollutants of version 1 (section 3.9). So this needs a floating-spill kind of release: it moves with the surface water and the wind, spreads into a thin film, evaporates in part, and strands on banks and fields.
- *New what-ifs.* Big releases from Shasta, Oroville or Folsom; a dam or spillway failure; a storm or snowmelt made larger than forecast; a river levee breach. Each runs on request, like the version 1 what-ifs (section 3.7).

**Built for 1.0 (issue #48, 29 Nov 2026):** the water's depth; the published flood stages of every gauge on the model's water, set against the model's level (a network on a stated datum) or its flow through the gauge's rating (a river), shown on the shore and as red water; and, as a map overlay only, the land lower than the water beside a stretch over flood stage (USGS 3DEP). The default DSM2 publication does not route water onto that terrain overlay. In 2.0, ground beside the network became a flooded-area block of our own solver that takes water only over its bank, built and tested on McCormack-Williamson Tract in our solver's network run of the March 2024 flood (15 January to 21 March 2024), the radar's water maps of February 2025 finding no flooding over the banks to check it against (#125, `tools/validation/flooded_ground`). As of 5 December, represented flooded cells and their water/EC are published in the selectable own-solver version; that does not validate an inundation forecast for all terrain.

- The stages come from each region's `flood_stages.toml`: the Weather Service's gauges (NWPS) on the rivers and in the Delta; in the Bay, the Weather Service's coastal flood level at San Francisco and NOAA's derived high-tide-flooding thresholds (Sweet et al. 2018, ref:sweet2018htf) at Alameda, Port Chicago and Point Reyes; on the Rhine-Meuse, Rijkswaterstaat's stated level at Lobith.
- The Bay's levels are compared with each station's measured level only, as the datum of NOAA's modelled level is not verified. Where no stage is compared, the region's file says why.
- Each cycle publishes `flood.json`, and `flood_land.json` holds the land overlay (`fdmr_runner.flood`, `flood_build`; docs/format.md).

**How it would be built, in steps.** Each step is useful on its own.

1. *Levels at gauges.* Stage from routed flow through each gauge's rating curve (already in section 7.1), with the River Forecast Center's stage forecasts and flood categories for its forecast points. This costs almost nothing.
2. *A rough flood map.* The forecast water surface is carried across the land surface from the river, and connected land below it is marked as wet. Levees count as walls until overtopped. It is quick, and labelled as a rough guide.
3. *Water moving on the floodplain.* A two-dimensional floodplain model is added as a model kind (section 4.1). It is joined to the river and the Delta through the same weir and pool connections used for breaches (section 7.6), so flow spills out, travels across the land and comes back. This also models the Sutter and Yolo bypasses, which version 1 only warns about (section 7.1).
4. *Storage and loss on the land.* Volume on the floodplain from the terrain, with soaking into the ground taken from published soil rates, so the water returned to the river and the Delta is right.
5. *Floating spills.* Oil and fuel as a release kind that rides the surface water, built on the tracer engine with a surface layer (the depth axis already allows it).
6. *Upstream of the dams.* For snowmelt and storm scenarios, the River Forecast Center's longer-range and ensemble forecasts, and the snowpack, set how much water the reservoirs must pass.

Validation targets include FEMA flood zones, the state's dam inundation maps and independently observed floods. This target list is not a claim that those comparisons have all been completed or passed. Gauge flood categories, terrain-based exposure, simulated flooded cells and satellite water classifications have different meanings; current evidence and gaps are in the lab notebook.

**Data it needs** (*to confirm* each one when the module starts):

| Need | Likely public source |
|---|---|
| Land surface height (the key input: it sets where water goes and how much the land holds) | USGS 3D Elevation Program lidar; DWR's Central Valley floodplain lidar |
| Soil soaking rates | USDA soil survey (SSURGO) |
| Fuel and oil storage sites | State and federal facility listings for oil and hazardous material storage |
| Channel and Delta bottom | DWR's Bay–Delta bathymetry surface; USGS San Francisco Bay elevation model |
| Levees, crest heights | USACE National Levee Database; DWR levee data |
| Flood categories, stage forecasts | National Weather Service and CNRFC forecast points |
| Official flood zones, as a check | FEMA National Flood Hazard Layer |
| Dam failure inundation, as a check | California Division of Safety of Dams inundation maps |
| Snowpack and reservoir state | CDEC snow sensors and reservoir data; NOAA's national snow analysis |
| Rain and longer-range flow | CNRFC precipitation and ensemble forecasts |

**Open questions for later.** Which two-dimensional floodplain model to use: an open-source one, USACE's free HEC-RAS (which has a Linux compute engine, *to confirm*), or our own in the math library. How fine the land grid can be on the webserver. Tulare Lake lies south of the launch region, in a separate basin, so modelling it means a new region (section 4.1), not this one.

**Planned for now, built later.** Version 1 leaves room for it:

- The published format already has a water level field slot (section 8.3) and a depth axis.
- Weir connections and pools exist in our own solver (section 4.1), so floodplain spills can reuse them, as the what-ifs will (section 7.6).
- The floodplain is a model kind, like any other, so the tracer engine and display need no changes to draw water on land.

### 3.12 Sediment transport

*A placeholder, to be filled in much more.* Rivers move sand, silt and clay as well as water. Sediment clouds the water, settles in quiet places, is scoured out again in floods, and builds or starves the Delta's marshes and the Bay's mudflats. Much of a pollutant can ride on it instead of dissolving.

**What the user might see.**

- Where sediment is carried, settles and is scoured out along the river, through the Delta and into the Bay.
- How cloudy the water is, compared with measured turbidity.
- A pollutant that sticks to particles, such as some metals and organic chemicals, carried and settled with the sediment rather than with the water.
- In a flood (section 3.11), the large loads a storm carries, and where they settle as the water spreads and slows.

**People.** Catherine (Cathy) Van Ingen was a professor at UC Berkeley, a colleague of the owner's father, and worked in this area. Her published work is to be found and, where it fits, built in and credited, as with Fischer's (section 2).

**Likely data** (*to confirm*): USGS suspended sediment concentration and turbidity at river and Delta gauges; CDEC turbidity stations; USGS sediment studies of the Delta and the Bay.

**Planned for now, built later.** Version 1 leaves room for it:

- Each parcel carries its phase (section 3.10). In the Delta a release is split between dissolved and mud-bound parcels by its partition coefficient; the bound ones settle and resuspend with the sediment.
- The river model already computes shear velocity for every element (section 7.1), which is what sets whether a bed is scoured or settled on.
- Measured turbidity is already a station overlay in version 1 (section 3.5).
- Sediment would be a plug-in, like the other model kinds (section 4.1).

**Built 26 November 2026 in the Delta (issue #16).** DSM2's General Transport Model (GTM) carries one class of mud through the Delta's channels on HYDRO's flows (`fdmr_plugins.dsm2.sediment`). The erosion and deposition are those of Achete et al.'s calibrated Delta model (2015), which needs a patch to GTM (`runner/dsm2/gtm-sediment.patch`).

- Sediment enters at the boundary inflows. Each inflow's concentration is a gauge's own SSC where it measures one; otherwise it comes from the gauge's turbidity, through a published relation for that part of the Delta.
- The Delta reach publishes:
  - `ssc` (suspended sediment);
  - the bed's settled mud and its erosion rate.
- Each cycle checks the modelled SSC against the stations (`sediment_checks`) and against satellite turbidity. The prediction ledger scores it too, each turbidity gauge's reading turned into SSC through its published relation (#40; section 9.2).
- A release may stick to sediment, set by its partition coefficient. Its bound part settles and is scoured back up with the mud (docs/maths.md, partition-settle-scour).
- Not yet built:
  - the rivers and the Bay carry no sediment;
  - Cathy Van Ingen's published work is still to be found.

### 3.13 The rivers from their dams

At launch the river reach runs from Keswick, below Shasta, to Freeport. The Feather and the American join it only as measured inflows at their gauges. After launch, each becomes a river reach of its own, starting at its dam's release, the same way the Sacramento starts at Keswick:

- **The Feather River from Oroville Dam:** Lake Oroville's release, through the Thermalito afterbay, down the Feather to where it joins the Sacramento above Verona. The Yuba joins on the way.
- **The American River from Folsom Dam:** Folsom Lake's release, through Lake Natoma below Nimbus Dam, down the American to where it joins the Sacramento in Sacramento.

What this adds for the user:

- A pollutant or outfall placed anywhere on either river is tracked down it, into the Sacramento, and on through the Delta.
- A changed release from Oroville or Folsom becomes a what-if, as Keswick's is (section 3.7). The big-release and dam-failure what-ifs of section 3.11 can start there too.

**Built 26 November 2026 (issue #4), for every river reaching the Delta.** Each is a river-routing reach (section 7.1) from its first dam, or its first gauge where it has none, to where it joins:

- into the Sacramento: the American from Nimbus Dam, and the Feather from Thermalito, with the Yuba from Englebright Dam and the Bear from below Camp Far West Dam joining it;
- into the Delta, at the junction where DSM2 takes its inflow: the Mokelumne from Camanche Dam, the Cosumnes from Michigan Bar, the Calaveras from New Hogan Dam, and the San Joaquin, with the Tuolumne from La Grange Dam, the Stanislaus from Goodwin Dam and the Merced from Crocker-Huffman Dam joining it;
- Cache Creek from Clear Lake, which stopped above its settling basin while the Yolo Bypass it drains into was not modelled; since #187 it runs on through the basin to the Yolo Bypass reach's top at Woodland.

Each river is drawn to where it hands its water on and no further (#187): the Sacramento is routed on to its Freeport gauge but drawn only to DSM2's node 330 in Sacramento, where DWR's grid begins and takes Freeport's flow, so the Delta's channels below it are not drawn twice.

A dam's release is the reach's upstream flow, as Keswick's is. Where USGS has no live gauge, the dam operator's or DWR's station on CDEC serves: Thermalito's total release, Englebright's, Camanche's and New Hogan's outflows, and DWR's river stations. Each such station is placed on the river by the USGS site at the same place, whose field measurements give the channel's shape, or by its own coordinates, checked to lie on the river. The San Joaquin starts above the Merced, not at Friant: below Friant the river is diverted at Mendota Pool and Sack Dam and runs nearly dry, so the water reaching the Merced is not Friant's. Putah Creek waits for a live gauge below the Putah Diversion Dam. A tributary's water joins the river it flows into part way along it (section 7.4).

## 4. Engineering: architecture

The model runner computes where the water is going and what it is like. The compute engine works out where a pollutant goes in that water. The UI only shows the results.

The flow field and the temperature and salinity are the same for every visitor, so the model runner computes them once per cycle and publishes them as static files. A what-if is run only when a visitor asks for one. A pollutant release is different for every visitor, so the compute engine works it out from those files. In version 1 the compute engine runs on the visitor's own device, which keeps the app interactive and private. Section 4.2 explains how the UI and the compute engine are kept apart.

```mermaid
flowchart TB
  subgraph SRC["Public data sources, fetched on a schedule"]
    A1["USGS river gauges"]
    A2["DWR releases, gates"]
    A3["River forecasts"]
    A4["NOAA tides, currents"]
  end
  subgraph RUN["Model runner (our server): all modelling"]
    B1["Fetch, store and build model inputs"]
    B2["River model: ours, Fischer dispersion"]
    B3["Delta: DSM2 flow, salinity, temperature"]
    B4["Bay: NOAA currents, temperature, salinity"]
    B6["What-ifs: run on request, kept until next cycle"]
    B5["Publish flow-field files and status"]
    B1 --> B2 --> B5
    B1 --> B3 --> B5
    B1 --> B4 --> B5
    B6 --> B5
  end
  subgraph WEB["Web guest: serves static files only"]
    C1["Pages, map tiles, flow-field files"]
  end
  subgraph CMP["Compute engine: browser background thread in v1, or its own box"]
    D2["Tracer: Fischer parcel method"]
    D3["Answers: arrival, peak, histories"]
    D2 --> D3
  end
  subgraph UI["UI: display only"]
    D1["Map, particles, layers, controls"]
  end
  SRC --> B1
  B5 --> C1
  C1 -- "flow-field files" --> D2
  C1 -- "pages, map tiles" --> D1
  D1 -. "requests" .-> D2
  D1 -. "what-if request" .-> B6
  D3 -- "snapshots, answers" --> D1
```

Data flows one way, from the sources down to the UI. The only thing that crosses from the server to a visitor is a set of static files. The UI sends the compute engine requests, and the compute engine sends back results.

**Server side, on a schedule**

1. Fetch public measurements and forecasts.
2. Build model inputs for the forecast window, and refresh the recent past from the latest measurements.
3. Run the river model and DSM2, for flow, temperature and salinity; read in the NOAA Bay forecast.
4. Convert all three reaches to one compact published format.
5. Publish the files and a small status file to the web server, and roll the 14-day past window forward.

**Compute engine and UI, on demand**

1. The UI loads the map. The compute engine loads the flow-field files for the time being shown, starting with now.
2. The UI passes on the user's releases, outfalls and choices.
3. The compute engine moves the parcels and flow particles and works out the answers.
4. The UI draws what the compute engine sends: particles, colours, graphs and answers.

**On request**

- A what-if: the UI sends the menu choice; the model runner reruns the models with that one change and publishes the result like any other files; the UI then loads it. The web edge passes the request through to the model runner and does nothing else.

Apart from what-if requests, nothing a visitor does requires a call back to the server beyond fetching static files, and no third-party server is contacted at all.

### 4.1 One engine, many geographies

Launch has one region, Shasta Dam to the Golden Gate. The engine is built from the start for many: later the Mississippi, the Thames, the Nile and other rivers, estuaries and bays. Two things make that possible: a shared library of math components, and a region package that picks which kind of model runs where.

Sections 5 to 9 describe the launch region. This section says which parts of it are general.

#### Three layers

| Layer | What it is | Changes per region? |
| --- | --- | --- |
| Math library | The equations, each written and tested once | Never |
| Model kinds | Ready-made models built from the library, one for each kind of water | Never; a region picks among them |
| Region package | The network, a model kind for each reach, data feeds, settings and written content | Yes. This is all a new region writes |

#### The math library

The library is pure calculation, with nothing about any place in it. Each component is tested against textbook cases and, where possible, against the launch region.

| Component | Used by |
| --- | --- |
| Longitudinal dispersion, from Fischer's estimate | River routing; 1D tidal network |
| Flood-wave routing, with travel time and attenuation that depend on flow | River routing |
| Hydraulic geometry: fitting area, width, depth and velocity against flow | River calibration |
| Lag and change of shape of a signal between two gauges | Calibrating wave speed, water speed and dispersion |
| Parcel movement: carried by the flow plus a random step for dispersion, in 1D channels and on 2D meshes | Tracer engine, every reach |
| Junction splitting by share of outflow; mixing in pools; capture by sinks | Tracer engine |
| Handing parcels across a line between two reaches | Tracer engine, every join |
| Tidal fit with a river-outflow drift term | Extending a 2D forecast past its end; tide predictions where no official ones exist |
| Transport of heat and salt along 1D channels, with heat exchange at the surface driven by weather | River temperature; any 1D reach without its own water-quality model |
| Weir flow through an opening between a channel and a pool | Levee breaches; spills into bypasses |
| Unsteady flow in a channel network: the Saint-Venant equations by Preissmann's implicit scheme, with pools and gates as blocks (`saint_venant`, #118, #120) | Our own 1D tidal network solver |
| Shallow water in two dimensions, with wind stress and vegetation drag (`shallow2d`, #121) | Flooded areas |
| Tidal averaging of velocity | The net-flow display |
| First-order decay by half-life | Tracer engine |
| Uptake and loss in a living receptor: a one-compartment model driven by the water's concentration history (after launch) | Bioaccumulation (section 3.10) |
| Split between dissolved and particle-bound pollutant | Sediment-bound pollutants in the Delta (#16); metals and pesticides by their partition coefficients (#32); uptake with food, later |
| Weathering: breakdown with temperature, the evaporation of oils, the oxygen sag, bacteria die-off, skimming and burial (`fate`, #32) | Tracer engine, the substance library |
| What floats: windage and the waves' Stokes drift on the surface current, stranding on typed shores (#114) | Tracer engine on a mesh |
| Parcels traced backward in time, the random walk's drift kept (#110); through the networks and meshes and across their joins, junctions taken by the flow coming in, to the sea and each inflow (#196) | The exchange at the Golden Gate; "Where did this come from?" in the viewer |
| Certainty: horizons and fade per reach | Every reach; the display |
| Quantising and packing fields into the published format | Publisher |

#### Model kinds

Each reach of a region is one of these kinds. The kind is chosen by the water's physics and by what data exists there.

| Kind | Water it suits | Flow comes from | At launch |
| --- | --- | --- | --- |
| River routing | One-way rivers with flow gauges | Our model, driven by gauges and river forecasts | Shasta Dam to Sacramento |
| 1D tidal network | Tidal rivers and branching channels | A one-dimensional hydrodynamic model we run | The Delta, with DSM2; our own solver beside it as a shadow (#120). The Rhine-Meuse's tidal branches on our own solver, built from open data (#23, #152) |
| 2D field | Wide estuaries, bays and lagoons | A fetched forecast, or a two-dimensional model we run | San Francisco Bay, with NOAA's forecast |
| Coastal field | The open coast past a bay, out over the shelf break: water a coastal ocean model covers | A fetched coastal ocean forecast on a curvilinear grid (ROMS), each water cell split into two triangles; the current of the upper water; joined to the bay's mesh inside the bay model's own open boundary (`fdmr_plugins.roms`, `fdmr_plugins.meshjoin`, #113) | The coast from Pescadero to Bodega Bay, with NOAA's West Coast forecast (WCOFS) |
| Well-mixed pool | Lakes, reservoirs, forebays, flooded islands | A water balance of inflows and outflows | Keswick Reservoir; DSM2's reservoirs |
| Flooded area | Flooded islands, marshes and forebays, where water circulates and is stirred by the wind | A two-dimensional block in our own solver, joined to the network at its breaches, with a measured bed, wind and mapped weed (`fdmr_plugins.flooded`, #121) | Built and tested for Franks Tract and represented ground beside the network (#125); represented flooded-cell geometry and water/EC are now published in the selectable own-solver version, while DSM2 remains the default |
| Ocean boundary | Where water leaves the region | Nothing. Parcels past it are counted out | The coastal reach's box, from Pescadero to Bodega Bay and out past the shelf break |
| 3D field (future plug-in) | Deep or stratified water, where fresh water rides over salt and the two flow in different directions | A fetched three-dimensional forecast, or a 3D mixing model we run | Not at launch. NOAA's Bay forecast is already three-dimensional; we average it over depth, with its temperature and salinity in thirds (#122) and its currents at the surface and near the bed (#111) beside the mean |

Every kind writes the same published format (section 8.3), so the tracer engine and the display never know which kind produced a reach. Every kind can also carry temperature and salinity. A flooded island is a pool joined to a channel by a breach, so what-ifs need no new kind. Within a kind the flow source can be swapped. The launch region's 1D tidal network is DSM2, but nothing outside its adapter assumes that.

#### Plug-ins

Model kinds and math components are plug-ins behind fixed interfaces, so new ones, such as 3D mixing models, can be added later without changing the engine.

- **A model-kind plug-in** takes the region's settings, the local data store and the shared clock. It writes its reaches in the published format. It declares what it provides: its dimensions (1D, 2D or 3D), the fields it carries (velocity, volume, level, temperature, salinity, mixing), its forecast horizon and its certainty settings.
- **A math-component plug-in** replaces or adds one calculation behind the same inputs and outputs. Examples are another dispersion estimate, a turbulence or vertical-mixing scheme, or a heat-exchange formula.
- **Conformance tests.** Every plug-in must pass the engine's tests before a region can use it: mass balance, the published format, and textbook cases for its kind.
- **Versioned format.** The published format carries a version number, so a file from an older format is refused clearly rather than misread. The other interfaces live in the one repository and change together, in the same change as everything that uses them.
- **Outside programs.** A plug-in can wrap an outside program, as the DSM2 adapter does. A GPL model is run as a separate program, never linked into our code (section 9.4).

**Ready for 3D from the start.** So that a 3D plug-in does not mean a rewrite, version 1 builds in the depth axis even though nothing uses it yet:

- The published format allows a depth dimension, in layers. 1D and 2D reaches have one layer; the Bay's temperature and salinity are also published in three layers, the thirds of the depth, as a 3D field file beside its 2D ones (`<day>.layers.fdf`, format 1.2, issue #122), and its currents in two views, the surface and the near bed (`<day>.views.fdf`, format 1.3, issue #111). A parcel moves in its own view; mixing between views waits for #112.
- A parcel has a depth coordinate. In 1D and 2D reaches it stays undefined and is ignored.
- The math library separates horizontal movement from vertical mixing, so a vertical-mixing component can be added on its own.
- The display can show a depth-averaged view, which is all version 1 needs, and later the surface, the bed or a chosen depth, or a slice through the water. The Bay's temperature and salinity can be shown in its top, middle or bottom third, by the viewer's "In the Bay, at" control (issue #122), and its currents at the surface, the depth mean or near the bed, by "Currents in the Bay, at" (issue #111).

Moving parcels in 3D is heavier work, and may be too much for a phone. A 3D plug-in may therefore have its tracking done by a compute engine on a server (section 4.2), or publish depth-averaged fields for phones and full 3D for desktops. That choice is made when the first 3D plug-in is built.

**The gap for other regions: a general 1D tidal model.** DSM2 is set up, calibrated and maintained for the Delta. The tidal Thames, the Mississippi below Baton Rouge or another delta would each need a 1D tidal model of its own. There are two routes, to be decided before the second region:

- Set up DSM2, or another open 1D model, on the new network.
- Write our own 1D tidal solver into the math library from the published equations. Fischer's DELFLO was exactly this kind of model, so this would bring back his flow half as well as his transport half. It would be checked against DSM2 in the Delta, where DSM2 is the reference. It is to be written from published equations, so that it is ours to shape into the model's blocks (section 9.4).

Either way, a new region needs its own channel survey and calibration data, and that is usually the harder part.

**Built: the second route (#118, #120).** Our own solver, `fdmr_math::saint_venant`, is written from the published equations (Cunge, Holly and Verwey 1980, ref:cunge1980). It runs DWR's Delta network with DWR's gates and its 87 operating rules. The original 1.0 shadow ran beside HYDRO; the current shadow also publishes a selectable own-water/EC version (section 7.2). HYDRO/QUAL stays the default.

**Drivers (2.0, #126).** Each source's inputs reach our solver through a driver of its own, which builds the same network types (`fdmr_plugins.tidal_network`, which names no source) in SI and UTC:
- **DSM2's** (`fdmr_plugins.dsm2.driver`) reads a DSM2 study as HYDRO reads it. Every table matches HYDRO's own echo row for row, and all 243,915 virtual cross-section rows are within 6e-11 ft (section 7.2).
- **The Rhine-Meuse's** (`fdmr_plugins.open_network`) builds its tidal branches from open data: Rijkswaterstaat's waterway lines, measured bed levels, gauges and sluice rules (`regions/rhine-meuse/tidal.toml`). It runs and is published every hour (#152).

#### Picking model kinds for a region

A region package lists its reaches. For each one it names a model kind, a flow source, the data adapters that feed it and its handoffs to neighbouring reaches. It also lists its what-if sites: dams whose releases can be changed, and levee breach sites with the pool behind each. A new region is set up by writing that list and gathering its data, not by changing the engine.

The rows below are sketches to show that the same kinds recur. They are not researched; each region would start with its own Phase 0.

| Region | Reaches and kinds |
| --- | --- |
| San Francisco Bay-Delta (launch) | River routing from Shasta Dam to Sacramento; 1D tidal network for the Delta, with DSM2; 2D field for the Bay, from NOAA; pools for Keswick and DSM2's reservoirs; coastal field past the Bay, from NOAA's West Coast model (#113) |
| Rhine-Meuse delta (built, #23) | River routing for the Rhine's branches from Lobith and the Meuse from Eijsden; 1D tidal network for the tidal branches, on our own solver |
| Columbia River estuary (#194; built, its timetable not yet switched on) | River routing for the Willamette from Salem to its falls; 1D tidal network on our own solver from Bonneville Dam and Willamette Falls to the bar, built from NHD's lines and NOAA's CUDEM; NOAA's SSCOFS (FVCOM) beside it as the shadow at four stations, its fields not yet read (#215) (`docs/regions/columbia.md`) |
| Lower Mississippi | River routing above the reach of the tide; 1D tidal network to the passes; 2D field at the mouth, if a NOAA Gulf forecast resolves it |
| Thames | River routing down to Teddington Lock, the tidal limit; 1D tidal network from Teddington through London to the estuary; 2D field for the outer estuary, if a European shelf forecast is fine enough |
| Nile | River routing from the Aswan High Dam through the barrage-controlled delta branches to the Mediterranean, driven by global river forecasts where gauges are sparse |
| Humboldt Bay | 2D field for the bay: a NOAA forecast if one covers it (to check), otherwise a 2D model we run as a plug-in. |

#### Data adapters, in tiers

| Tier | Examples | Serves |
| --- | --- | --- |
| Regional | CDEC and DWR operations data, California | One region |
| National | USGS gauges, NOAA tides and forecast systems, National Weather Service River Forecast Centers and weather forecasts, in the US; the Environment Agency's real-time river and tide data, in England | Every region in that country |
| Global | Copernicus global river-flow forecasts (GloFAS); Copernicus Marine ocean and shelf forecasts; global tide models; global weather forecasts | Anywhere, as a fallback where national data is thin |

- A region uses the most local tier available for each input. Its certainty settings reflect which tier that is: a reach driven by global forecasts starts less certain than one driven by local gauges.
- Each adapter records its source's license and the attribution it requires, and the region's credits show them.
- A source whose terms forbid our use is not adapted. The global sources' terms are to be checked one by one.
- The fetch-only rule (section 1) holds everywhere: we fetch data, and all modelling runs on our hardware.

#### Place-neutral basics

- **Time:** UTC inside the engine. Each region sets the time zone for display.
- **Units:** SI inside. Each region sets display units: cubic feet per second and miles in the US, cubic metres per second and kilometres elsewhere. The user can switch.
- **Coordinates:** longitude and latitude in published files. Each region names a local projection for its own geometry work.
- **Tides:** tide datums and the names of tide states differ by country; each region supplies its own.
- **Language:** interface text is kept apart from code, so a region can be translated later (section 4.2).

**Keeping it honest.** Nothing place-specific may appear in the engine's code: no station numbers, channel numbers, place names or coordinates. To test this, a second, small region is built alongside the first: a single gauged river outside California, with no tide, using only the river model and national adapters. It runs in the test suite from Phase 1. If the engine needs changing to run it, something regional leaked into the engine. This is why it matters: with only one region, Delta assumptions creep into the engine unnoticed, and the Mississippi or the Thames would later mean a rewrite. A second, deliberately plain region catches that on the day it happens, while it is cheap to fix. The river is chosen at the start of Phase 1.

**Serving several regions** (*after version 1*). Each region publishes its own flow-field set. The UI loads a short list of regions and opens the one chosen. A region can run on its own model runner, so adding one does not slow another.

**Built (#23).** Each region publishes its own set under `data/<region>/`, and the viewer opens the one its address names (`?region=`, set by each region's path, section 9.3). There is no list of regions in the viewer yet. The Bay-Delta, the Rhine-Meuse delta and the test region all run on the one model runner, one after another in each cycle.

### 4.2 UI and compute kept apart

The UI only displays, and the compute only computes. They talk through one defined interface, so they can run on different machines. In version 1 they share the visitor's device, but nothing in either assumes that.

| Part | Does | Never does |
| --- | --- | --- |
| Model runner, on the server | Flow, temperature and salinity every cycle; what-ifs on request; publishes files | Draw anything |
| Compute engine | Moves parcels and flow particles; works out concentrations, arrival times, peaks, histories, certainty and, later, bioaccumulation | Draw anything or know about the screen |
| UI | Map, particles, colours, legend, controls, words on screen | Any modelling or calculation of results |

- **The interface.** The UI sends requests: load this stretch of time, add this release, show this layer, give the history at this point. The compute engine replies with snapshots of particle positions and values at each time step, and with answers. The UI only smooths between snapshots so the motion looks continuous; that is drawing, not modelling.
- **Where the compute engine runs.** In version 1 it runs in a background thread of the visitor's browser: instant and private. The same engine can instead run on its own machine and serve a UI over the network. A visitor's releases would then travel to that machine, and section 3.8 would change to say so.
- **One compute codebase.** The compute engine is written once and runs in both places, so moving it is a deployment change, not a rewrite. The compute engine and the math library are written in Rust, compiled to WebAssembly for the browser and natively for a server. The model runner is written in Python and calls the same Rust math through bindings, so the math exists once.
- **Words on screen.** All text the UI shows is kept in separate files, not in code: the app's own in `text/en.json`, and what belongs to one region (such as what each layer of its legend shows there) with the region's data, in `regions/<id>/text/en.json` (#155). A region with no word for something shows none, never another region's. Version 1 is in English only; another language is a new set of files.
- **Testing apart.** The compute engine is tested without any UI. The UI is tested against a recorded stream of compute results.

### 4.3 Code structure and standards

The code is built from small, separate modules, with every seam between them explicit. Compute and UI are never mixed.

**The seams.** Each of these is its own module, or set of modules, with its own interface:

| Module | Code | Depends only on |
| --- | --- | --- |
| Math library | `crates/fdmr-math` | Nothing else in the project |
| Published format: reading and writing | `crates/fdmr-format` | Nothing else in the project |
| Local data store | `python/fdmr_store` | Nothing else in the project |
| Geography helpers | `python/fdmr_geo` | Nothing else in the project |
| Data adapters | `python/fdmr_adapters` | Geography helpers, local data store |
| Python bindings to the maths and format | `crates/fdmr-py` | Math library, published format |
| Model-kind plug-ins | `python/fdmr_plugins` | Geography helpers, Python bindings, local data store |
| Model runner: scheduling and publishing | `python/fdmr_runner` | Geography helpers, local data store, data adapters, Python bindings, plug-ins |
| Region packages | `regions/` | Data only; no code beyond what the plug-ins already provide |
| Compute engine | `crates/fdmr-compute` | Math library, published format |
| Compute engine for the browser | `crates/fdmr-wasm` | Compute engine |
| Compute interface: requests, replies and the published format's JSON | `ui/src/compute-interface` | Nothing else in the project |
| Compute host: the engine's web worker | `ui/src/compute` | Compute interface (and the browser build of the engine) |
| UI | `ui/src/ui` | Compute interface, text files |
| Text and style files | `text/` | Nothing; data only |

`seams.toml` holds this table for the build's check, with the folders the check leaves out and why (the reading pages, the runner's own deployment, the tools).

**Rules**

- Modules talk only through their published interfaces: typed messages, defined file formats or declared function signatures. No module reaches into another's internals.
- Dependencies run one way, as in the table. Nothing depends on the UI, and the math library depends on nothing.
- No state is shared across a seam except through its interface.
- The UI holds no modelling or calculation of results; the compute engine and model runner hold no drawing code. Section 4.2 sets this out.
- Nothing place-specific in the engine (section 4.1); nothing language-specific in code (section 4.2).
- Every module builds and is tested on its own, against its interface, with stand-ins for its neighbours.
- Only the published format carries a version number. A change to any other interface updates everything that uses it in the same change.
- The build checks these rules automatically: a dependency check fails the build if any module imports something its row in the table does not allow.

## 5. Engineering: the map

The map is OpenStreetMap data served from our own server as a single file, drawn in the browser by an open-source renderer, with our own waterway geometry on top.

### 5.1 Base map

| Piece | Choice | Why |
| --- | --- | --- |
| Renderer | [MapLibre GL JS](https://maplibre.org/) | Open source, smooth zoom, runs entirely in the browser |
| Map data | [Protomaps](https://protomaps.com/) basemap built from OpenStreetMap | Free, and one file with no tile server to run |
| Delivery | A regional extract in PMTiles format on our web server | The browser reads only the byte ranges it needs |
| Fonts and icons | Copied to our server | The default examples load these from third parties, which we do not allow |
| Seabed | Terrarium elevation tiles and vector isobaths, each a PMTiles file beside the basemap, built off-cycle by tools/seabed.py (#107) | MapLibre draws its hillshade and depth colours from them in the browser; no tile server, and nothing from a third party |

The extract covers Northern California from Shasta Lake to the coast. The whole-planet file is about 100 GB; a regional cut should be a small fraction of that, to be measured.

An aerial imagery option is deferred. Free imagery exists but is large to self-host.

### 5.2 Waterway geometry

The modelled waterways are drawn as our own layer, because the plume must follow the model's channels exactly.

| Reach | Geometry source | Status |
| --- | --- | --- |
| Shasta to Sacramento | USGS national hydrography river centreline, measured in river miles | Source to confirm |
| Delta | DSM2 channel centrelines, nodes, reservoirs, gates and stations, from DWR's public georeferenced grid shapefiles (DSM2 Grid 2026-04-16) | In hand |
| Bay | The NOAA Bay model's mesh (54,120 nodes), cut east of Chipps Island and kept out to NOAA's own open boundary near the Farallones, coarsened to 8,429 nodes (`fdmr_plugins.fvcom.mesh`). Narrow water the coarsening would lose (the Oakland Estuary and Tidal Canal, the tidal Petaluma, the marsh and South Bay sloughs) keeps NOAA's own nodes; every island in NOAA's mesh stays a hole, and three islands NOAA's mesh floods are cut out by their OpenStreetMap outlines. NOAA's water the coarse mesh misses: 2 km², in shoreline slivers. OpenStreetMap shoreline for drawing | Mesh figures record the November build (#106, #117, #47). The current Bay/coast ownership starts from a 7.5 km inward cut but retains source-supported Bay triangles until every shared edge has a connected coastal receiver; the published boundary is not a fixed-offset line (#113; section 7.4) |
| Coast | NOAA's West Coast model's curvilinear grid in the region's box, Pescadero to Bodega Bay and past the shelf break, each water cell split into two triangles: 1,213 nodes, joined node for node to the Bay's (`fdmr_plugins.roms`, `fdmr_plugins.meshjoin`) | Done 29 Nov 2026 (#113) |

Each Delta channel on the map carries its DSM2 channel number, so a click maps directly to a model location.

### 5.3 Reference layers

Gauging stations with live readings, dams, pumping plants, gates and barriers with their current state, levees and breach sites, and named landmarks used for arrival times. Section 3.5 lists which the user can switch on and off.

## 6. Engineering: live data feeds

Every input comes from a free public source; the last column says which have been checked.

| Input | Source | Used by | Status |
| --- | --- | --- | --- |
| River flow and stage at gauges, Keswick to Freeport | [USGS Water Data APIs](https://api.waterdata.usgs.gov/docs/ogcapi/migration/) | River model, calibration | Checked. Build on the new API only: the old WaterServices shuts down in February 2027 |
| Field measurements at river gauges: area, width, mean velocity | USGS Water Data APIs | River velocity and channel shape (section 9.1) | To confirm the new API serves them, and how often each gauge is measured |
| Specific conductance and water temperature at river gauges | USGS Water Data APIs | River tracer calibration (section 9.1) | To confirm which gauges record them continuously |
| Keswick and Shasta releases, Delta exports, gate positions | California Data Exchange Center (DWR) | River model, DSM2 | Delta checked 25 Nov 2026 against DWR's own DSM2 inputs for October 2024. Exports: Banks (HRO), Jones (TRP), North Bay (BKS) and Rock Slough (INB) daily pumping all match. The Delta Cross Channel's position is inferred from its measured flow (DLC). The Mokelumne and Calaveras have no gauge at the Delta, so the Camanche (CMN) and New Hogan (NHG) dam releases stand in, roughly. Contra Costa's Old River and Victoria intakes, Clifton Court's gate schedule and island water use take DWR's values for the same calendar days of 2024. See `regions/sf-bay-delta/dsm2.toml` |
| River flow forecasts | [River Forecast Center hourly CSV files](https://www.cnrfc.noaa.gov/deterministicHourlyProductCSV.php), by forecast group | River model, DSM2 inflows | Checked. Upper and Lower Sacramento groups are published; about 5 days ahead |
| Tide at Martinez, observed and predicted | CDEC (MRZ) observed; NOAA tide predictions at Martinez-Amorco Pier (9415102) for the forecast | DSM2 seaward boundary | Checked 25 Nov 2026. CDEC's Martinez stage is on DWR's datum, within 1 cm. NOAA's 15-minute predictions are fitted each run to the last week at MRZ for timing, size and level (first fit: 8 minutes, x1.038, +0.615 m) |
| Bay currents, nowcast and forecast | [NOAA San Francisco Bay Operational Forecast System](https://tidesandcurrents.noaa.gov/ofs/sfbofs/sfbofs_info.html) (FVCOM), NetCDF files in NOAA's open bucket on AWS | Bay reach | Checked 25 Nov 2026: four cycles a day (03, 09, 15 and 21 UTC); each has hourly nowcasts for the 6 hours before it and hourly forecasts for the 48 after; 56.6 MB per hourly file, uncompressed and laid out identically, so only the 25.7 MB holding the variables needed is fetched (HTTP byte ranges); the archive runs back to September 2024. Currents come in 20 evenly spaced sigma layers and no depth average, so the depth average is their mean. The mesh (54,120 nodes) reaches past Chipps Island to Rio Vista and Antioch |
| Bay temperature and salinity | The same NOAA files as the currents | Bay layers | Checked 25 Nov 2026: `temp` and `salinity` at every node and layer, depth-averaged for the 2D reach |
| Temperature, conductance, dissolved oxygen and turbidity at river, Delta and Bay stations | CDEC and USGS | Checking temperature and salinity; station overlay; river tracer calibration | River checked 25 Nov 2026: hourly water temperature for the past year at five CDEC stations from Keswick to Red Bluff (KWK, CCR, BSF, BND, RDB), and USGS temperature at Wilkins Slough and Freeport. CDEC times are Pacific Standard Time all year. Delta and Bay still to confirm |
| Keswick release temperature | CDEC (KWK, hourly) | River temperature model | Checked. The other dams' release temperatures are each named in `regions/sf-bay-delta/region.toml` (section 7.5) |
| Surface currents in the Central Bay, Golden Gate and offshore | US IOOS high-frequency radar's hourly 500 m and 2 km products; NDBC NCSS is the configured primary provider, with an explicit CoastWatch ERDDAP fallback | Checks on the Bay's and coast's currents, on the radar's finite paired-vector support | Restored and checked 5 Dec 2026 after the configured ERDDAP dataset failed. Bounded NCSS chunks request the full configured history and report returned coverage, provider-specific caches retain provenance, and stale or failed refreshes are reported rather than counted as new observations. Freshness requires a recent finite u/v pair; it does not mean every map cell is current. San Pablo coverage remains absent. Radar measures surface currents, and WCOFS can assimilate related radar, so operator mismatch and independence limits remain. See [current model status](current-model.md) and the [restoration experiment](https://tripofisch.com/sturgeon/lab-notebook/radar-validation-restoration-20261205.html) |
| Coastal currents, temperature and salinity, nowcast and forecast | NOAA's West Coast Operational Forecast System (ROMS; ref:wcofs), the region's box cut on CO-OPS's OPeNDAP server for the last 30 days (ref:wcofs_thredds), NCEI's archive before (ref:wcofs_ncei) | Coastal reach (section 7.3a) | Checked 29 Nov 2026 (#105, #113): one cycle a day, its 3D fields every 3 hours to 72 hours ahead; 1.22 MB a file for the box, against 354 MB whole |
| Waves | NDBC buoys 46237 (the Bar) and 46026 (offshore), measured (ref:ndbc); NOAA's WaveWatch III global forecast through PacIOOS's ERDDAP (ref:ww3_global_erddap) | The Stokes drift for what floats (#114) | Read 29 Nov 2026. The forecast gives the peak period, so the drift from it is understated, and the file says so |
| Storm flow at ungauged catchments | NOAA's National Water Model, analysis and 18-hour forecast (ref:nwm), through the Weather Service's NWPS (ref:nwps); the Weather Service's daily precipitation analysis (ref:nws_precip) and forecast rain | Virtual gauges (#116, #151) | Judged on held-out storms (tools/validation/virtual_gauges/results.md) |
| Shore types and charts | NOAA's Environmental Sensitivity Index shoreline classes, CDFW's statewide layer (ref:cdfw_ds3115); NOAA's electronic navigational charts (ref:noaa_enc) | Stranding (#114); chart overlays (#108) | Fetched off-cycle into region data (tools/esi_shoreline.py, tools/enc.py) |
| Flood stages | The Weather Service's gauges (NWPS); NOAA CO-OPS's coastal flood levels and derived high-tide-flooding thresholds in the Bay; Rijkswaterstaat's stated level at Lobith | Flood stages (section 3.11) | Read 29 Nov 2026, each with its source, in each region's `flood_stages.toml` |
| Land surface height beside the water | USGS 3D Elevation Program | The land lower than the water (section 3.11) | Read into `regions/sf-bay-delta/flood_land.json` (`fdmr_runner.flood_build`) |
| Weather: air temperature, humidity, wind, cloud and air pressure | Past: [NOAA's hourly airport archive (GHCNh)](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly), a file per station and year. Recent: the [Weather Service's station observations](https://www.weather.gov/documentation/services-web-api). Ahead: the Weather Service's gridded forecast for one 2.5 km cell | Delta temperature (QUAL); river temperature later | Checked 25 Nov 2026. GHCNh runs about four days behind (NOAA's older ISD archive stops in 2025); the Weather Service keeps about a week of observations, so the two overlap. The forecast reaches about 7 days and has no air pressure. Airport sky reports reach about 3.7 km up, so higher cloud is missed. The Delta takes the mean of Sacramento Executive, Stockton and Travis airports |
| Levee locations and island floor elevations | DWR Delta levee and island data | Breach what-ifs | To confirm a public source |

### 6.1 What DSM2 needs

DSM2 has a documented forecasting mode that fits this job. It uses recent field data for current conditions, extends the Martinez tide with an astronomical forecast, and projects the Delta one to ten weeks ahead.

Its boundary inputs, from DWR's own checklist, are:

- Sacramento River inflow, with the Yolo Bypass
- San Joaquin River inflow
- Smaller eastside inflows
- Banks and Jones export pumping, and smaller diversions
- Delta island consumptive use, taken as DWR's average values
- Gate and barrier operations
- Stage at Martinez

For salinity and temperature, DSM2's QUAL module also needs salinity at Martinez and at each inflow, inflow temperatures, and weather.

DSM2 reads these from the Army Corps' DSS time-series format. Converting our fetched data into that format is the main piece of glue code on the server.

### 6.2 Fetching rules

- Fetch hourly for gauges, and on each new cycle for forecasts.
- Keep every fetched value in a local store, so a source outage degrades the forecast instead of stopping it.
- Record the time and source of every value, and publish the age of the data with the flow field.
- Be a polite client: identify ourselves, cache, and never fetch more often than the source updates.

## 7. Engineering: the reach models

Each reach produces the same things, water velocity along its waterways over time, with temperature and salinity, by the method that suits its physics. Sections 7.5 and 7.6 cover temperature, salinity and what-ifs across all three reaches.

| | River | Delta | Bay |
| --- | --- | --- | --- |
| Extent | Shasta Dam to Sacramento | Sacramento and Vernalis to Chipps Island, with Suisun Marsh | Chipps Island to the Golden Gate, with Suisun Bay |
| Character | One-way river flow | Tidal, branching channels | Wide tidal bays |
| Flow source | Our routing model | DSM2 HYDRO, forecast mode; our own solver beside it (section 7.2) | NOAA Bay forecast, fetched |
| Who does the math | Us | Us, running DWR's code | NOAA for currents, us for tracking |
| Calibration | Automated, ours | Done by DWR | Not needed |

### 7.1 River: Shasta Dam to Sacramento

**Structure.** The river is a chain of segments between gauges. Keswick Reservoir, between Shasta and Keswick dams, is a single mixed pool. The Keswick release drives everything below it. Tributary inflows are added where they join, taken from gauges; the largest, the Feather and the American, join just above Sacramento.

**Two speeds.** The river carries two different things at two different speeds, and the model keeps them apart.

| | A change in flow | A pollutant |
| --- | --- | --- |
| Travels as | A wave | Part of the water |
| Speed | Wave speed (celerity) | Mean water velocity: flow divided by cross-section area |
| Drives | Flow and stage at the gauges; the dam-release tool | The movie |
| Calibrated from | Release changes arriving at gauges | USGS field measurements and natural tracers (section 9.1) |

The wave is faster than the water. In a wide channel, theory puts it at about one and a half to one and two-thirds times the water velocity; each segment's ratio is measured, not assumed. A pollutant released at the same moment as a change in release arrives downstream later than the change in water level. Using one speed for both would make every pollutant arrival time too early.

**Flow routing.** Changes in release travel downstream as a wave. Each segment has a wave travel time and an attenuation that depend on flow.

**Water velocity and channel shape.** Each segment has a relation between flow and its cross-section area, width and depth, and so its mean water velocity. These start from the measurements USGS makes at each gauge, and are corrected toward the reach average by the tracer checks in section 9.1, because a gauge site is not a typical cross-section.

**Pollutant transport.** Within each segment the pollutant moves at the mean water velocity and spreads along the river by longitudinal dispersion. The dispersion coefficient starts from Fischer's estimate, K = 0.011 U²W² / (d u\*), where U is mean velocity, W width, d mean depth and u\* shear velocity, all taken from the segment's channel shape at the current flow. The estimate is known to be good only to within a factor of several, which is why section 9.1 checks it against the river's own tracers.

**Water levels from releases.** Routed flow at each gauge is converted to stage with that gauge's published rating curve. This gives the dam-release tool in the user specification.

**Known complications.**

- In floods the river spills over weirs into the Sutter and Yolo bypasses. Version 1 detects this from gauges and warns that the forecast is unreliable. After launch, the spill is modelled with the weir and pool components built for levee breaches (section 7.6), as part of the river levels and floods module (section 3.11).
- Large diversions remove water and pollutant in irrigation season. They are represented where gauged.
- Pools, eddies and backwaters hold some water back and let it go slowly, which gives a real plume a longer tail than the dispersion model produces. Version 1 does not model this; the tracer checks in section 9.1 show how large the error is.

### 7.2 Delta: Sacramento to Chipps Island

DSM2's HYDRO module runs on our server in forecast mode and writes flow and stage for every channel through the forecast window. Its QUAL module runs after it, on the server, for salinity and temperature, which are the same for every visitor (section 7.5). A visitor's own releases are tracked in the compute engine, not in QUAL, and QUAL doubles as a check on our tracer engine.

The whole DSM2 network is open for releases, including the San Joaquin side and the south Delta up to Vernalis, and the Suisun Marsh sloughs. That makes the San Joaquin inflow and its forecast a required feed, not an optional one.

DSM2 still runs its full network to Martinez, because its seaward boundary is the Martinez tide. Its channels seaward of Chipps Island are not used for tracking; they are kept as an overlap with the Bay model, to check one against the other (section 7.4).

A run covers a warm-up period of recent days, so the model starts from realistic conditions, followed by the forecast.

**Our own solver beside HYDRO: the shadow (#120), current behavior reviewed 5 December 2026.** After the default Delta run is published, our own 1D solver (section 4.1) runs the configured last 21 days, including the forecast, from HYDRO's state at the window's start (`fdmr_runner.shadow`). The preceding week is model history informed by observations, not measured water movement.

- DWR's gates are operated by DWR's own 87 operating rules, read from DSM2's rule language (`fdmr_plugins.dsm2.oprule`, `operate`).
- Our transport warms on HYDRO before the shadow window, transfers common-channel and pool EC-volume by identity onto the expanded solver grid, then advances on our solver's own water, including represented carried rivers and flooded ground.
- Hydraulics are compared with HYDRO at configured flow/net-flow checks and common channel ends; EC is compared with QUAL at matching times. `shadow.json` records those comparisons, initialization assumptions and transport budgets.
- With the configured version enabled, our water, EC/salinity and represented flooded-cell geometry are published directly as a selectable alternative. This shadow publication uses no QUAL run or tidefile and does not splice pre-window HYDRO output into the version.
- In the first live cycle (29 Nov 2026), at the median channel end, the level's RMS difference from HYDRO's was 0.8 mm and the flow's 1.7% of the tidal spread.

HYDRO/QUAL stays the default published model. Neither shadow agreement nor successful publication establishes better forecasts against independent observations.

**The DSM2 driver and the switch (#126, 29 Nov 2026).** DWR's own inputs now reach our solver through a driver of ours (`fdmr_plugins.dsm2.driver`), with no tidefile. Over the whole live run of 20261129T1825Z (1 August to 13 December 2026, 38,592 steps), our solver from DWR's inputs matched our solver from HYDRO's tidefile to a median 0.1 mm in level and 0.01% of the tidal spread in flow. At the cycle's 24 checks against the gauges, 22 are within 5% of HYDRO's fit; Middle River's net flow is 7% better, but Old River's at Bacon Island is 5.6% worse, past the 5% the switch allows. At that milestone the switch was `dsm2.toml` `flows = "ours"` (`fdmr_plugins.dsm2.ours`): the tidefile's layout QUAL and GTM read is written from the same inputs, as HYDRO writes it, with no HYDRO run (#144, 1 Dec 2026; before, HYDRO ran over the first day for it), and if our solver failed HYDRO's whole run would be published instead. That milestone kept the then-current flow switch on HYDRO pending the Old and Middle River split (#143). The current setting is the reach's `region.toml` `flows = "external"`; the selectable shadow version described above is published alongside it. Table: `tools/validation/solver/README.md`.

**The split's cause (#143, 30 Nov 2026).** HYDRO computes at every other one of its virtual cross-sections. It integrates each reach between two points at its two ends and its middle, where it uses the virtual section between them at the ends' mean level and flow (FOURPT's three-point quadrature). Our solver had made every virtual section a point of its own. It is now given HYDRO's grid and integrates each reach as HYDRO does (`fdmr_math::saint_venant::Channel::midpoints`, `fdmr_plugins.tidal_network.hydro_grid`). Over a week of the live run, with the gates replayed:
- Old and Middle River's net flows came within 0.1 m³/s of HYDRO's, where they had differed by 1.4 and 2.8 m³/s.
- Every gauged channel's net flow is within 0.1 m³/s of HYDRO's.
- At the median channel end, the flow differs from HYDRO's by 0.6% of the tidal spread, where it differed by 1.1%.

External flows are now kept at each record's time and weighted once in the tidefile (#138). The switch now waits on the check against the gauges over a whole live run.

**Earlier transport experiments (#124, #128; `tools/validation/transport`).** The following comparisons describe the earlier experimental transport block, before own-solver publication; they are not a current forecast scorecard. QUAL remains the default, while our transport now supplies the selectable solver version. Our block read 5 to 8% saltier than QUAL in the interior Delta (#156). Part of that was its own: its advection fell back to upwind at both ends of every channel, so it smeared salt at every junction. It is now limited through the junctions where a junction only passes water on. In the four experiments at its 200 m cells that takes the interior from 5.2 to 7.7% above QUAL to 0.9 to 2.5%, Rio Vista and Sherman Island to under 1%, and leaves it the same as QUAL at 41 of 45 judged stations (it had been worse at 7 and better at 18, by being saltier where QUAL is too fresh). What is left goes with the cell length: at 100 m the block is within 0.5% of QUAL at the live run's stations, at about six times the cost, so 200 m stays the default. The block also runs on our solver's own water with no tidefile between them (`fdmr_plugins.transport.state`), and now supplies EC and converted salinity directly to the `ours` model version (#172). Its supported warm-up, state transfer and publication behavior is described above.

### 7.3 Bay: Chipps Island to the Golden Gate

NOAA's forecast gives currents on a triangular mesh at hourly steps. The server reduces these to depth-averaged currents on a lighter mesh for the compute engine. The mesh runs out past the Golden Gate toward NOAA's own open boundary, an arc from Point Reyes to the coast near Pacifica about 45 km out, just inside the Farallones. Bay/coast ownership starts from a line 7.5 km inside that arc, then retains source-supported Bay triangles wherever the coastal receiver would otherwise be disconnected or unsupported (section 7.4). The final join is therefore not a fixed-offset line. Offshore the mesh's level is checked against the tide gauge at Point Reyes and its sea temperature against the buoys 46026 and 46237, every cycle, on NOAA's whole mesh.

Beside the depth-averaged currents, the Bay publishes two views (#111): the surface (NOAA's layers within the top 2 m) and the near bed (NOAA's bottom layer), each corrected at the joins by the same added flow. With them go NOAA's own forcing wind at the mesh's nodes and the waves' Stokes drift on the sea's side of the Gate, for what floats (#114). The views exist for NOAA's forecast hours only; past them every parcel moves on the depth mean. The surface view is scored against the radar beside the depth mean, and the bed layer against the stations' bottom sensors.

Beyond the end of NOAA's forecast, the server extends the currents with a fit made from the archive of past NOAA fields. At each mesh point the fit has three parts: the tides, a net seaward drift that grows with Delta outflow, and a drift that follows the wind. The extension uses DSM2's forecast outflow at Chipps Island, so the Bay and the Delta agree on how much river water is leaving. In Suisun Bay that drift matters as much as the tide, which is why a tides-only extension is not enough. Offshore most of the current that is not tide is the wind's: the wind term regresses each node's current on the wind's stress at one place off the Gate (buoy 46026's), remembered over the past hours as a slab of water with friction would remember it. Past NOAA's own wind it is driven by the Weather Service's forecast for that place, about a week, then by the year's mean. Every refit scores the wind term on the last four weeks, held out of the fit. The extension is our own calculation.

A tidal fit needs at least a month of past fields to separate the main tides, and a year to do it well. NOAA's public archive on AWS has kept every cycle continuously since at least August 2024, so Phase 3 draws the fit's year from it directly. Nothing is saved ahead of time.

### 7.3a Coast: Pescadero to Bodega Bay, past the shelf break

The coastal reach (#113) is NOAA's West Coast Operational Forecast System (WCOFS), a ROMS model that assimilates satellite sea temperature, satellite sea level and HF-radar currents. It runs once a day: a 24-hour nowcast and a 72-hour forecast, its 3D fields every 3 hours on cells 3.9 km across with 40 levels. The server cuts the region's box from each file on NOAA's own servers (OPeNDAP), about 1 MB a file where the whole file is 354 MB.

- **Mesh.** The nodes are the grid's water points; each water cell is split into two triangles, and the triangles meet the Bay mesh's nodes along the join line (section 7.4).
- **The water carried.** Over the slope the water is thousands of metres deep, and a mean over all of it is the deep ocean's slow current, not that of the water a plume from the shore travels in. The reach carries the current, temperature and salinity of the top 100 m, or of the whole depth where it is shallower, as on the shelf and all along the join: there it is the depth mean, as the Bay's.
- **What floats (#114).** A spill at the wreck or by the Farallones starts in this reach's water, past the Bay mesh's line. So the reach carries what floats needs, as the Bay does: the current near the surface (the top 2 m of WCOFS's levels) and near the bed (its bottom level), corrected at the join as the depth mean is; WCOFS's own wind at 10 m; the waves' Stokes drift from the San Francisco buoy 18 nmi out (NDBC 46026), then WaveWatch III's forecast; and its shores typed by NOAA's ESI classes from Pescadero to Bodega Bay. A floating parcel crossing the line keeps its own windage.
- **Time steps.** The 3-hourly fields are filled to every hour: the current and the level by a cubic spline through the output times, which follows the tide, temperature and salinity by straight lines. Checked on 29 Nov 2026 against the model's own hourly level: 2.2 cm mean miss against a tide of 0.59 m (straight lines: 8.4 cm).
- **Past 72 hours.** As the Bay's extension, without the outflow term: at each node the tides the record can tell apart and a drift that follows the wind, fitted to a year of the model's own past fields. Its certainty falls to its floor by day 7, sooner than the Bay's.
- **Checks, every cycle.** The sea's surface temperature at the buoys 46026, 46012 and 46013; the currents against HF radar (the 2 km product), by region; the level over the satellites' box against their daily sea level anomaly. WCOFS assimilates radar and satellite sea level, so the last two show how closely it holds to them rather than an independent test.

### 7.4 Joining the reaches

- **River to Delta** at the Sacramento River inflow point of DSM2. The river model's outflow and pollutant load become the Delta's inflow.
- **Delta to Bay** where the rivers narrow just east of Chipps Island, detailed below.
- **Bay to coast**, mesh to mesh, along a checked ownership boundary initialized from a 7.5 km inward cut and adjusted to retain a connected coastal receiver, detailed at the end of this section.
- All three share one clock and one published time step.

**Why Chipps Island and not Martinez.** Both DSM2 and NOAA cover Suisun Bay, so one has to govern it.

- Suisun Bay is a wide, shallow bay with side bays and shoals. DSM2 represents it as a few one-dimensional channels, so a plume there could not spread sideways across the shoals into Grizzly and Honker bays. NOAA's two-dimensional mesh can show that.
- A model is least reliable near its own boundary. Martinez is DSM2's seaward boundary, where its water simply arrives from or leaves to "the ocean". At Chipps Island, DSM2 is well inside its network.
- Chipps Island is already the Delta's standard reference point: Delta outflow and the salinity line known as X2 are both reckoned there.

**The handoff line.** A line across the estuary at Chipps Island, from the Suisun Marsh shore to Mallard Island, split into segments, one for each DSM2 channel it crosses. The Suisun Marsh sloughs stay with DSM2, because DSM2 models the Montezuma Slough salinity control gates, so the line also takes in each point where a marsh slough opens into Suisun Bay. The exact points are set from both grids in Phase 3.

**Crossing the line.**

- Each parcel belongs to exactly one engine at a time, so nothing is counted twice.
- A parcel leaving a DSM2 channel seaward enters the Bay mesh on that channel's segment of the line, placed across it in proportion to the local flow.
- A Bay parcel crossing the line landward enters the DSM2 channel that owns that segment.
- Parcels cross in both directions with every tide. The method conserves mass whatever the two models do.

**The overlap.** The two models are forced separately, so their flows across the line will not match exactly. Between the line and Martinez both run, and the server compares their tidal and net flows each cycle and publishes the difference. A persistent mismatch shows up as parcels piling up or thinning out at the line.

**The join as a general component (25 November 2026).** Every map built later joins its models the same way, so the join keeps four promises wherever two reaches meet, each checked and published every cycle:

1. *One owner for all water.* The join is a line, the mesh's edge. A channel wholly in the mesh's water is the mesh's; a channel with one end in it is cut where it enters, the network keeping only its own part. Nothing is drawn or tracked by both, and no water by neither.
2. *The same flow at every crossing.* The mesh's flow through its edges by each cut equals the network's flow in that channel at the cut, hour by hour, tide and net. A circulation through the line (in by one channel, out by another), which a total alone would hide, cannot survive. At the Bay–Delta join it removed about 5,000 m3/s that NOAA's field ran in by the south channels and out by the Sacramento, an artefact of NOAA's own eastern boundary nearby.
3. *The same water either side.* The mesh's salinity and temperature meet the network's at each crossing, the difference fading out along the water over 2 km (the mean step across the crossings fell from 3.0 psu to 0.1).
4. *Things cross one for one.* Parcels and flow particles change hands at the line, never dropped or duplicated, so what leaves one reach carries on in the other.

**Moved east, 25 November 2026.** The line now crosses each river where it has narrowed to one channel: the Sacramento past Collinsville, the San Joaquin at Antioch, and the south channel by Pittsburg. At Chipps Island the open water east of the line (around Browns Island, Winter Island and New York Slough) was DSM2's, so it was drawn and tracked as channel lines through open water, with empty water between them. Now every stretch of open water is the mesh's and DSM2 keeps only channels; the Suisun Marsh sloughs stay DSM2's as before. The reasons for Chipps Island still hold for the line's flow, because the mesh's flow across the line is made DSM2's at every hour, tide and net alike (`fdmr_runner.bay.correct_outflow`): the same water crosses from both sides, so nothing piles up or thins out at the line. The line being nearer NOAA's eastern boundary therefore does not set the flow there. Flow particles cross the line too: one leaving a reach carries on in the other.

**Into the export canals, 26 November 2026 (issue #5).** What the pumps take no longer vanishes. Each canal is a reach of its own, joined to the Delta at the export that feeds it: the California Aqueduct from Clifton Court Forebay through Banks to O'Neill Forebay (107.5 km), the Delta-Mendota Canal from Jones to O'Neill (107.5 km), the Contra Costa Canal from Rock Slough past Pumping Plant No. 1 to the Neroly Blending Facility (11.2 km), and the North Bay Aqueduct from Barker Slough to Napa (44.4 km). Each ends where the Delta's pumping alone stops describing its water: where it is stored (San Luis), or where other water joins it (Los Vaqueros water at Neroly). Its flow is DSM2's own export there, the same along it; its speed that flow over the cross-section DWR's and Reclamation's documents give (regions/sf-bay-delta/canals.toml, each figure with its source; the Delta-Mendota Canal's water depth, not published, is derived from its grade and design flow and marked so). The aqueduct's checks hold each pool within a foot of its design depth, so this is the real speed, not an estimate of one. The canals' water quality is the intake's, carried down at the water's travel time. Parcels and flow particles cross one for one at the pumps, as at every join, and the mass balance shows what is in the canals and what has gone on down them.

**Bay to coast, mesh to mesh (#113).** The Bay mesh and the coastal mesh are both 2D fields, so this join is of a new kind, and keeps the same four promises (`fdmr_plugins.meshjoin`, `fdmr_runner.coast`):

1. *One owner for represented water.* The initial cut lies 7.5 km inside NOAA's Bay model's open boundary. The current ownership repair retains source-supported Bay triangles until every shared edge has a connected coastal receiver; publication rejects an incompatible pair rather than leave a gap. The coastal mesh uses its own grid points and the Bay's join nodes together, so the two meet node for node. This geometric ownership check does not establish conservative water/salt exchange or accurate coastal currents.
2. *The same flow across the line.* The coastal mesh's flow across each part of the line is made the Bay's, hour by hour, by a potential flow added from the line to its open sea (as `correct_outflow` does for the Delta): the Bay's own flow there is held by its other joins and its tide. The line is matched in parts of equal cross-section, so the shallow water by the shore joins deeper water.
3. *The same water either side.* The coastal reach's temperature and salinity meet the Bay's along the line, the difference fading out over 5 km.
4. *Things cross one for one.* What crosses an edge on the line enters the other mesh at the same point (the meshes share one plane), parcels and flow particles alike.

The two models both cover the water between the line and NOAA's boundary. Their disagreement along the line is published every cycle (`overlap`: level, temperature and salinity; the join correction's summary for the flow), as the Delta–Bay overlap is.

**Fallback.** If Phase 0 finds NOAA's mesh too coarse in Suisun Bay, or not reaching Chipps Island, the handoff moves to Martinez, and Suisun Bay is tracked in DSM2's channels with the sideways-spreading limit above noted on screen.

### 7.5 Temperature and salinity

Temperature and salinity are the same for every visitor, so the server computes them alongside the flow and publishes them with it. The compute engine's tracer does not carry them.

| Reach | Temperature | Salinity |
| --- | --- | --- |
| Rivers | Our own 1D heat model (`fdmr_plugins.river_routing.heat`, built 26 Nov 2026): each dam's measured release temperature carried downstream, warming and cooling with the weather of the nearest airport (Chapra 1997's heat budget, with QUAL2K's cloud term on the sky's long-wave), tributaries mixing in, then corrected toward every CDEC and USGS station on the river that measures it. Each cycle publishes every station's misfit before correction and its miss when left out (`temperature_checks`). Where no release temperature is measured (the Yuba, Bear, Mokelumne, Cosumnes, Merced, Cache Creek), it is not modelled | Fresh water, shown in the fresh class (below 0.5 psu), not measured |
| Delta | DSM2 QUAL, driven by weather and inflow temperatures | DSM2 QUAL, which DWR calibrates for salinity; sea salt enters at Martinez |
| Bay | NOAA's forecast | NOAA's forecast |

- **Beyond each forecast.** Past the end of NOAA's forecast, Bay temperature and salinity are held at their last forecast values, averaged over a tide, and fade in certainty like the currents. Salinity changes slowly, so this stays a fair guide for days; temperature less so. River and Delta temperature beyond the weather forecast are held the same way.
- **The past window** uses the same models driven by measured inputs. Where a station measures temperature or conductance, the station overlay shows the measured value beside the model's.
- **Units.** Temperature in °C or °F, by region setting. Salinity in parts per thousand, with electrical conductivity alongside in the Delta, where it is the usual measure.
- **Water source** (removed 29 Nov 2026). QUAL can carry a tracer for each inflow, which DWR calls fingerprinting. The model no longer does: no measurement can check where water came from, so the layer could not be audited.
- **X2** is estimated from the salinity field: DWR's surface conductance along its axis, and, since 2.0, the 2 psu near-bed isohaline from the Bay mesh's bed layer wherever the axis runs in the mesh, published beside it with the mean difference between the two (`overlays.toml` `x2_bed`, #111).

### 7.6 What-if scenarios

Built in 2.0 for the owner (#130; `fdmr_runner.whatif`, docs/format.md "Model edits" and "What-ifs"). What differs from the design below:

- **Who asks.** Only the owner, with their key (#131). The request service takes the editor's what-if specification, checked against its schema, not free input.
- **A changed release** is any flow on a river reach's release, from one time to another. The difference is carried down the river at the wave's speed, past any join into the river below (#159), and from the gauge the Delta reads into the Delta's run (`fdmr_runner.scenario`).
- **A breach** is one of the region's islands (`regions/<id>/islands.toml`), added to DSM2's inputs as DWR adds its own restoration breaches: a reservoir behind a weir gate opened by a dated operating rule (Decker Island and Tule Red in DWR's historical inputs; `fdmr_plugins.dsm2.breach`). It runs on our own solver. It opens over the given minutes, and widens from a starting width where the island or the what-if gives one (#159): the rule ramps the weir's width. A hindcast's breach is also shut at its closing time (#158).
- **The run** is the cycle's own steps on a copy of the region's data: the rivers always, the Delta where the what-if reaches it. The whole past window is rerun, not only from now. The Bay, the coast and the canals are the live ones.
- **Keeping.** The newest ten what-ifs are kept per region, not discarded at the next cycle.
- **River breaches** (#159) are a sink on the river at the site (`regions/<id>/river_breaches.toml`), by the same weir law, the floodplain a pool; marked a rough guide.
- **The visitors' menu, spare-time runs and shared runs** (#159): as section 3.7 says; visitors cannot start a run while the owner's #131 decision stands, and a run is kept for its 6-hourly period rather than discarded at the next cycle. Whether the runner's container sees the whole host's processor use is checked on the runner (`whatif quiet`).

Each what-if is a full model run with one thing changed, run when a visitor asks for it and published as its own set of files (section 8.3). It starts at now and runs to the end of the forecast; the past is shared with the main run. Temperature and salinity are rerun with it, so a breach shows salinity moving inland.

**Dam releases.** The river model reruns with a changed Keswick release. For a few release levels, DSM2 reruns too, so the change reaches the Delta.

**Levee breaches in the Delta.**

- The flooded island is a pool joined to its channel by the breach. DSM2 represents this with a reservoir and a connection to it, the way breaches such as Jones Tract in 2004 have been studied with it (*to confirm*).
- Flow through the breach follows the weir equation, for its width and the difference in water level across it. While the island fills, water pours in on every tide. Once full, the island fills and drains with each tide.
- Each breach site in the region package names the island's area and floor elevation, the channel it opens to, and a standard breach width. The breach widens to that width over a few hours.

**Levee breaches on the river.** A breach on the river above Sacramento takes flow out onto the floodplain. In the river routing model it is a sink using the same weir equation, with the floodplain as a pool. The routing model is not a flood model, so river breaches are marked as a rough guide.

**Running on request.**

- A small request service on the model runner accepts only menu choices, never free input.
- It runs one what-if at a time, at the same low priority as the rest of the model runner. Further requests wait their turn, and the app shows their place in the queue.
- A finished what-if is kept until the next 6-hourly cycle, then discarded, because the forecast it was built on has moved on.
- **Spare-time runs.** When the server is idle, the model runner works through the menu so that some what-ifs are ready before anyone asks.
  - It starts only when the whole host has been quiet for a sustained stretch: to start with, under a quarter of its processor in use for 30 minutes.
  - It runs one what-if at a time, at the same low priority and on the same efficiency cores as the rest of the model runner.
  - It checks again before each run, and stops starting new ones the moment the host gets busy. A run already going is allowed to finish.
  - A visitor's request always goes ahead of spare-time runs.
  - It skips what-ifs already done this cycle, and its results are discarded at the next cycle like any other.
  - The thresholds are settings, adjusted by hand. Phase 0 confirms the model runner can read the whole host's load from inside its container.
- The menu starts with six Delta breach sites, two river breach sites and four release levels, chosen with an eye to the islands most often discussed. Phase 0's timing of a DSM2 run tells the app what wait to quote.

**After launch:** custom what-ifs (section 3.7), more breach sites, changed gate or pumping operations, and flood spills into the bypasses, all using the same machinery.

## 8. Engineering: tracer engine, forecast and display

The pollutant is carried as thousands of parcels, each holding a share of the released mass, moved through the published flow field by the compute engine.

### 8.1 Tracer engine

- **Release.** An instant release creates all parcels at once. A continuous release creates them steadily over its duration. An outfall creates them steadily from its start to the end of the timeline.
- **Decay.** If the release has a half-life, each parcel's mass falls by it every step.
- **Movement.** Each time step, a parcel moves with the local velocity plus a random step that represents dispersion.
- **Junctions.** At a channel junction a parcel takes an outgoing channel with probability proportional to that channel's share of the outflow.
- **Losses.** A parcel drawn into an export pump or diversion leaves the system and is counted.
- **Concentration.** Mass in the parcels within a stretch of channel, divided by the water volume of that stretch.
- **Mass balance.** The conservative-dye ledger accounts for released mass in the water, exports, open-domain exits and decay; substance-specific fate adds the appropriate evaporation, uptake, bed, shore and removal terms. Unsupported phase transfers have an explicit unknown-fate account. Some displayed categories, such as afloat and inside the Golden Gate, are subsets of mass in the water and must not be added again. The Gate's separate `entered` counter records each parcel's mass at its first presence inside, including releases initially there. It means "has been inside," not cumulative inflow through the Gate or current undecayed mass. Current presence, first exit and return are separate diagnostics.
- **What floats** (#114). A floating parcel on a mesh moves with the surface view's current, plus its own windage of the wind at 10 m (drawn from 1 to 4%, as NOAA's GNOME does; shipping containers 0.9 to 1.8%) and, on the open sea, the waves' Stokes drift. It strands where it meets a typed shore, with its substance's share for that shore type, and refloats at that type's rate. A parcel keeps its windage across a join.
- **Its own view** (#111). Each parcel moves in a view of the currents: what floats in the surface view, what dissolves in the depth mean, what sinks near the bed.

The engine runs in a background worker apart from the UI (section 4.2); drawing, serialization and map rendering can still limit responsiveness. The December audit reduces exact-output color/geometry preparation and redraws zoom-dependent particles while paused, without changing solver steps or particle weights.

The default mesh advection uses a spatial midpoint step and a maximum 60-second internal clock, with well-mixed diffusion drift `grad K + K grad H / H`. Research adaptive stepping refines only supported forward mean-view deterministic dye motion; it is off by default. Shoreline contact, marsh capture/drainage, river dead-zone probabilities, fallbacks and remaining timestep limitations are specified in [current-model.md](current-model.md).

The engine fetches each reach's day files a day at a time, not the whole cycle (#133):
- **On opening:** the days around the time shown come first, so the map draws once they are in.
- **As the time moves:** the days just ahead are fetched, then the day before. Playing waits at a day that has not come in yet.
- **Only a window is held** (#182): the files of three days either side of the time shown, fetched again when the time comes back to them; the engines' own copies only from just before the time shown. This holds whether the time moves by playing or by a jump.
- **Every day of a reach:** fetched and held only where what is shown needs them all. These are net flow (the tide filtered out over every day, for the Delta and the Bay) and the water level less its mean.
- **A release:** brings in the days from its start, since it is replayed from there. Those days' files stay until it is cleared.

Parcel count is set by device capability: about 20,000 on a phone to start, more on a desktop. The parcel count and the number of flow particles are tuned in Phase 4 by measured frame rate.

### 8.2 Forecast horizon

| Reach | Solid forecast | Beyond that |
| --- | --- | --- |
| River | About 5 days, from published flow forecasts | Assume the last forecast flow persists |
| Delta | Tides for all 14 days. Inflows as far as the river forecasts, about 5 days; exports and gates as far as their published schedules. DSM2 can run ten weeks, but its inputs cannot | Inflows, exports and gates held at their last known values |
| Bay | To the end of NOAA's forecast | Our extension: tides plus outflow drift and wind drift (section 7.3) |
| Coast | To the end of NOAA's West Coast forecast, 72 hours | Our extension: tides plus wind drift (section 7.3a); certainty at its floor by day 7 |

Displayed horizon: 14 days, with a hand-set weight fading along the timeline. This is not measured uncertainty or verified skill through day 14. Water from Keswick takes several days to reach the Delta, so upstream releases need most of that window.

**Display weight (legacy field name `certainty`).** Every reach has a value at each published time step. It is a rendering heuristic, not the probability a prediction is correct.

- Inside a reach's solid forecast, certainty is 1.
- Past it, certainty falls steadily to a floor at day 14. The rate and floor are set per reach; to start, every reach falls to 0.2.
- The rates and floors are fixed settings, adjusted by hand if the forecasts turn out better or worse than they suggest.
- Each parcel carries its own certainty: the lowest value it has passed through. A parcel moved by assumed flow stays uncertain, even if it later enters a reach that is still inside its solid forecast.
- The colour of a stretch of channel or patch of Bay is faded by the certainty of the parcels in it, weighted by their mass.

Temperature and salinity in the forecast fade by the same certainty as the flow in their reach.

A value of one is not certainty about the flow. The weight is not calibrated statistical confidence and does not quantify source-model, geometry, operations, initial-state or user-input errors. Historical fields can be wrong too.

**Ensemble research.** HEFS river and GEFS weather collection/experiments exist, but a jointly coherent, calibrated river/weather/operations/state ensemble is not the live default. Spread alone is not calibrated uncertainty. Independent issued-forecast tests must assess coverage, reliability, sharpness and strong baselines before a probabilistic 14-day claim.

### 8.3 Published flow-field format

- One small index file: time range, time step, data age per source, model status, and each reach's certainty at each time step.
- Binary files per reach per day, holding velocity and water volume per channel segment or mesh node per time step, quantised to keep them small. The compute engine fetches only the days it is about to play, so opening on "Now" loads one day, not 28.
- Optional fields per reach per day, beside velocity and volume: water level, temperature, salinity, sediment and depth. A mesh reach may also publish its fields in layers over the depth (`<day>.layers.fdf`, format 1.2): the Bay's temperature and salinity in thirds (issue #122); its currents in views, the surface and the near bed (`<day>.views.fdf`, format 1.3, issue #111); and its forcing wind (`<day>.wind.fdf`, issue #114).
- Beside the index, a cycle may publish `flood.json`, the water against its flood stages (issue #48), `shadow.json`, our own solver against HYDRO (issue #120), `charts.json`, the chart overlays (#108), `places.json`, the kind of place each channel and pool is (#32), and `unmodelled_water.json`, water no reach carries (#117). A mesh reach's folder may hold `exchange.json` (#110) and `waves.json` (#114). docs/format.md gives every file.
- A tidally averaged velocity per reach for the net-flow display. Averaging over the tides needs data on both sides, so the first and last half-day of the timeline use a shorter average.
- **What-ifs.** A what-if, once run, is a full set of forecast days under its own name (`whatif/<id>/`), sharing the main run's past days. The newest ten are kept per region (section 7.6).
- **Model versions** (#172). A cycle may publish more than one model version of its water. The region's default stays at the cycle's own paths, so a reader that knows nothing of versions reads it as before. Each other version is a whole cycle in `versions/<id>/` beside it: the reaches it works out itself, the default's files for the rest (the same files, hard-linked), and its own overlays and forecasts made from its water. The index lists every version with its name, a sentence on what it is, its release, and which reaches and fields are its own (section 3.5).
- The timeline holds 28 days: 14 past, 14 forecast.
- **Past days** are model history: river calculations informed by gauges, DSM2 warm-up on the available inputs and NOAA nowcasts. Observations may arrive late or be revised, and input gaps and model errors remain. The rolling publication's rebuild/reuse policy does not turn these fields into measurements or an immutable as-issued forecast archive; retrospective forecast claims require archived issue times and enforced availability cutoffs.
- **Forecast days** are rebuilt every cycle.
- Each day ends with the river and DSM2 states needed to start the next, so the past and forecast join without a jump at "now".
- Rough sizes, to be measured: the Delta is a few megabytes for two weeks; the Bay is the largest and may need coarsening. The past window doubles the total held, but not what a visitor downloads. Measured: the Bay's flow files for the whole window came to about 35 MB before gzip on the rebuilt mesh (#106), which is why the engine fetches them a day at a time (#133); the coast is about 0.7 MB a day (#113).
- The index file and the forecast days are replaced as a set, so a browser never mixes two cycles.

### 8.4 Display

The water is always shown moving: particles drift along every river, channel and slough and across the Bay, showing which way the water is going and how fast. When a pollutant is added, the particles carrying it take on its colour, and that colour fades as certainty fades.

**Flow particles, always on.**

- Small dots with short trailing streaks, moving with the water in the published flow field. Direction is the direction of travel; speed shows as how fast they move and how long their streaks are.
- In the channels they move along the channel and spread across its width when zoomed in far enough to see it. In the Bay they move in two dimensions.
- They are a neutral colour by default, so they read as "water" and leave every colour free for the pollutant. When the user colours the water by speed, temperature, salinity, sediment, water level or depth (section 3.5), the flow particles take that colour from the field where they are.
- In net-flow mode they move with the tidally averaged velocity instead of the instant one.
- The tide is visible: in the Delta and the Bay the particles slow, stop and turn around with each tide.
- They run before any release, so the map always shows current conditions (section 3.2), and they keep running through the movie at the movie's speed.
- They are spread evenly through the water and kept at a steady density, so empty or crowded patches mean nothing. They are for showing the flow only and carry no mass.

**Pollutant particles.**

- The tracer engine's parcels (section 8.1) are drawn as particles in the same style, so the pollutant is visibly carried by the same water the flow particles show.
- Each is coloured by the concentration where it is, the stretch of channel or patch of Bay around it, not by its own share of mass. This keeps the colour smooth across the plume.
- Concentration uses a logarithmic scale, since concentrations span many orders of magnitude.
- Certainty fades the colour back toward the neutral flow-particle colour. Far into the forecast the plume becomes a pale tint on the moving water rather than a bright cloud.
- The palette is chosen so that its low end is still a strong colour and never pale. A faded high concentration must not look like a low concentration, so fading and concentration stay distinguishable.
- The legend shows both: concentration across, certainty down.
- When the water is coloured by something else, the pollutant particles are drawn as rings in a single strong colour, so the plume stays visible over the field.

**Colour scales.** Each layer has its own scale: concentration and speed on logarithmic scales; temperature, salinity and sediment on sequential scales; water level on a scale that runs either side of mean level; depth on a logarithmic scale. Water over its flood stage is red, and the shore is coloured by flood category (section 3.11). All are chosen to work for colour-blind users, and all fade toward neutral with certainty. These scales live in `ui/src/ui/layers.ts` and `flood.ts`; every other colour of the app and its pages comes from one palette, `ui/public/palette.css`.

**Zoom.**

- At the whole-system view, Shasta to the Golden Gate, particles would be smaller than a pixel. There, each channel is drawn as a line coloured by the chosen layer and faded by certainty, and the Bay as a shaded field, with the particles faded out.
- Zooming in hands over smoothly from lines to particles. The zoom level where this happens is tuned in Phase 4.

**Rendering and other details.**

- Particle positions come from the compute engine, as snapshots at each time step (section 4.2). The UI smooths between snapshots and draws the particles with the graphics hardware through a custom map layer, so tens of thousands of particles stay smooth on a phone.
- The number of flow particles drawn is set by device capability, like the parcel count.
- The time slider drives the particles, the plume and the tide indicator together.
- Colours are chosen to work for colour-blind users and against the dark basemap. The light basemap draws plain water's particles in a deep blue, and the seabed and chart layers have their own colours for it; the data scales stay as they are.

## 9. Engineering: calibration, validation, deployment, licensing

Only the river model needs calibrating, and it calibrates itself from data the river already produces.

### 9.1 Automated river calibration

The river model has three sets of parameters, each calibrated from a different kind of evidence. Keeping them apart is the point: the wave outruns the water (section 7.1), so evidence about one says nothing direct about the other.

| Parameters | Used for | Calibrated from |
| --- | --- | --- |
| Wave travel time and attenuation | Flow and stage forecasts; the dam-release tool | Keswick release changes arriving at downstream gauges |
| Water velocity and channel shape | Pollutant travel time; the inputs to Fischer's estimate | USGS field measurements at each gauge, corrected by natural tracers |
| Dispersion | How fast the plume spreads | Fischer's estimate, checked against natural tracers |

- **Wave travel time.** Every change in Keswick release is a natural experiment. The server detects the change, finds its arrival at each downstream gauge, and updates the flow-to-wave-travel-time relation for each segment. How a sharp release change smooths out on the way down calibrates the wave's attenuation. Neither is used for pollutant travel or spreading.
- **Water velocity and channel shape.** Several times a year USGS measures each gauge's flow by hand, recording cross-section area, width and mean velocity. Fitting these against flow gives velocity, width and depth at any flow, at each gauge. New measurements are picked up as USGS publishes them.
- **Natural tracers.** Specific conductance and water temperature, where gauges record them, carry signals that move with the water: a pulse of tributary or drainage water, or a step in release temperature from Shasta's temperature control. When a signal passes two gauges, the lag between them gives the reach-average water travel time, which corrects the gauge-site velocity toward the reach average. The change in the signal's shape gives dispersion. Conductance is the better tracer; temperature is not conserved, since the river warms and cools along the way, so it is used for timing only.
- **Published studies.** Look for past time-of-travel or dye studies on the Sacramento below Keswick, and use any found as a one-off check on velocity and dispersion.
- **Schedule.** Recalibration runs nightly. Parameters change slowly and are logged, so a bad night's data cannot swing the model.
- **Skill scores.** Two, kept separate and logged for us, not shown in the app: predicted against observed arrival of flow changes, which scores the wave; and predicted against observed lag of tracer signals, which scores pollutant travel.

### 9.2 Validation

| What | Checked against |
| --- | --- |
| River flow and stage forecasts | Observed flow and stage at the gauges |
| River pollutant travel time and spreading | Natural tracer signals between gauges; any published time-of-travel studies |
| DSM2 flows from our run | Observed flows at DWR's check stations, such as Rio Vista |
| Our own solver in the Delta | HYDRO, at every check and every channel end, in every live Delta cycle (`shadow.json`, section 7.2) |
| Our tracer engine in the Delta | DSM2's own transport modules on the same flow field |
| Our tracer engine overall | Measured conductivity, which is a natural tracer of seawater |
| Bay extension, tides and outflow drift | Later NOAA forecasts for the same hours |
| Delta to Bay handoff | DSM2 against NOAA flows across the Chipps Island line, and through the overlap to Martinez, every cycle |
| River temperature | USGS gauge temperatures |
| Delta and Bay temperature and salinity | Measured temperature and conductance at CDEC and USGS stations |
| Bay currents | High-frequency radar's measured surface currents in the Central Bay and the Golden Gate, every Bay cycle |
| Delta sediment | Turbidity gauges, turned into SSC through each one's published relation, and satellite turbidity (section 3.12) |
| Forecasts, after the fact | The prediction ledger: each cycle's predictions at the check points, scored against what was measured once the time has come, and against persistence |
| Net flow | Tidally filtered flows that USGS publishes at Delta stations |
| Levee breach what-ifs | Offline only, not in the app: a rerun of the 2004 Jones Tract breach against what was measured then |
| Mass balance | Exact, every run, including decay |
| Every check, in standard measures (#103) | Bias, RMSE, centred RMSE, correlation, Nash-Sutcliffe, Kling-Gupta, Willmott, NOAA's central frequency and skill against a baseline (`fdmr_plugins.measures`), raw and tidally filtered apart; one report per region (`docs/validation/`), each check saying whether its data were held out, beside DSM2's, SCHISM's and SFBOFS's published skill |
| Each day's forecast of each later day (#103, #131, #146) | The prediction ledger, against persistence and against the source model before our correction, written nightly and drawn on the validation page, station by station and hour by hour |
| Each model version (#172) | The prediction ledger, each version other than the default kept as its own kind of forecast at the stations on its own reaches, and scored beside the default's on the validation page |
| The coast (#113) | Sea temperature at the buoys 46026, 46012 and 46013; the 2 km HF radar; satellite sea level. WCOFS assimilates the radar and the satellites, so those two are not independent |
| The Bay's surface and bed (#111) | The surface view against the radar; the bed layer against the stations' bottom sensors |
| The exchange at the Golden Gate (#110) | Each bay's ocean share from its corrected salinity, beside the parcels' share traced to the sea |
| What floats (#114) | OpenDrift's OceanDrift on cases with exact answers, run as its own program (`tools/validation/spill_crosscheck`) |
| Virtual gauges (#116, #151) | Held-out storms on gauged, unregulated, rain-fed creeks (`tools/validation/virtual_gauges`) |
| The Rhine-Meuse tidal network (#23, #152) | Rijkswaterstaat's level and chloride stations, held out, and every cycle over its last week |
| Dispersion on small streams (#31) | Maryland's measured dye clouds (Nordin and Sabol 1974), one release held out at a time |

**Known misfits.** Where a check misses and a thorough search finds no sourced cause to fix, the misfit is narrowed, documented and closed as a known misfit. Nothing is tuned to hide it. The experiments page lists each one beside its station. Five are recorded for 1.0: Old River's net flow and the central Delta's salt with the False River barrier in (#41, #42), Suisun Slough's salt (#43), the Sacramento below Rio Vista (#44) and Ryer Island (#45). 2.0 records more, each filed to 3.0: dye clouds on small streams spread at the wrong rate and are half as skewed as measured (#145); our solver splits Old and Middle River's net flow differently from HYDRO (#143); our transport block reads saltier than QUAL in the interior Delta (#156: its own junction smearing, most of it, fixed in 3.0; what is left at its 200 m cells, 1 to 2.5% in the interior, goes with the cell length); and the Rhine-Meuse network's storage, its weakly held Manning's n and its salt wedge (#153).

### 9.3 Deployment

- **Authorized compute offload (December 2026).** Live cycles and publication remain on `webserver`. A separately capped Bay model container on the owner's new shared Proxmox host runs frozen-input research jobs and weather collection. This supersedes the original one-machine restriction for that container only. The deployed research queue uses authenticated SSH submission and verified artifacts; it does not make successful research jobs live forecasts. See [compute operations](../runner/compute/README.md) and [weather collection](../runner/compute/GEFS.md). Nightly published Bay tracer output remains an outstanding #109 acceptance item.
- **Sharing the host with Electric Eel.** The same host runs Electric Eel's containers and the shared web edge, so this app always gives way:
  - the model runner has a fixed cap on cores and memory;
  - it runs at lower CPU and disk priority than every Electric Eel container;
  - it is pinned to the processor's efficiency cores, leaving the performance cores to Electric Eel.
- **Model runner**: its own Debian container on that host, holding the data fetchers, DSM2, the compilers and the scheduled jobs. Starting size: 8 efficiency cores, 8 GB of memory (12 at most), and its own 1 TB disk from the host's storage. Modelling and serving stay separate: the web edge serves pages and files and passes what-if requests through to the model runner, and no model code is installed on it.
- **Web**: served at `tripofisch.com/sturgeon/`. Each region's viewer is at `tripofisch.com/sturgeon/<region>/`, such as `bay-delta/` and `rhine-meuse/`. The model runner serves the viewer and the published files itself, with its own Caddy (`runner/web`). The existing web edge (container 703) forwards those paths to it through a Caddy route, the way Lux is served at `/play/`, so no new hostname or Cloudflare tunnel change is needed. This was approved on 25 November 2026.
  - Each cycle is published into a new folder, and one link switch makes it live. Files already published are never rewritten in place. A new viewer build goes live the same way (`runner/web/deploy_app.sh`).
  - The web edge also carries Electric Eel's traffic. Any change to it is checked before Caddy reloads, made through the Caddyfile's master copy, and made only with the owner's OK.
- **Cadence**: gauges hourly; river model hourly, and the Rhine-Meuse's tidal network with it; DSM2, the Bay and the coast every 6 hours, matching NOAA's four Bay cycles a day, with our own solver run beside DSM2 after each run is published (section 7.2); the exchange at the Golden Gate nightly. What-ifs (#130) run when the owner asks for one, one at a time, between cycles, and the menu's in spare time (section 7.6, #159).
- **The cycle is built from the region's reaches** (#180, 1 Dec 2026). Each region runs at its own times (its `[schedule]`, in UTC or in its own hours). Each reach's driver (`fdmr_runner.drivers`), found by the reach's `kind` and `flow_source`, runs it, in the order the region's handoffs pass the water on (`fdmr_runner.cycle`). The kinds of cycle are `hourly`, `full` (every reach an external model's forecast drives; `delta` before) and `nightly`. A reach driven by an external model has one switch for whose flows are published, `flows = "external"` or `"ours"`, and where its driver has a shadow, ours runs beside the external model's while it is `"external"`. A new region whose reaches are of kinds and sources already driven needs data files only. Still shaped by the Bay-Delta, each a 3.0 issue: the experiments (#207) and what-ifs (#208) rerun DSM2 only, trials run the rivers only (#209), the gate and flooded-area descriptors exist only inside the DSM2 run (#210), and some runner modules, config files and data folders are named for places (`delta`, `bay`, `coast`; #211).
- **Failure behaviour**: if a run fails, the last good flow field stays published and the status file says how old it is.
- **DSM2 is built natively on Linux** in the model runner, by `runner/dsm2/build_dsm2.sh`. There is no Windows and no emulation.
  - DSM2's Linux build needs HEClib v6, its DSS file library, which DWR does not publish on its own. Its source is, however, in DWR's public DSM2 8.1.2 source package, in a Windows edition.
  - That edition compiles on Linux once its Windows file layer and seven Windows-only routines are replaced by standard POSIX and Fortran versions (`runner/dsm2/heclib-linux/`).
  - DSM2 itself is built from DWR's GitHub release, with Intel's oneAPI 2023.2 compilers, and two published patches to GTM: its sediment code (`runner/dsm2/gtm-sediment.patch`, issue #16) and a speed-up that changes no result (`runner/dsm2/gtm-speed.patch`, issue #38).

### 9.4 Licensing and credit

- **Our code**: the GNU General Public License, version 3 or later, for all the software, in `LICENSE` (decided 28 Nov 2026, in place of PolyForm Noncommercial 1.0.0). It is the most widely understood free licence, and it can take in code under GPL, LGPL, Apache, MIT and BSD licences alike. Anyone may use, change and sell it, provided they pass on the same freedoms.
- **Written content** (the documents and the site's text): Creative Commons Attribution 4.0.
- **DSM2**: GNU GPL version 3 or later, as our code now is. We run it as a separate program and do not redistribute it. Our two changes to its source, `runner/dsm2/gtm-sediment.patch` and `runner/dsm2/gtm-speed.patch`, are GPL like the rest. Our own 1D solver (#118) is still written from the published method, not from DSM2's code, so that it is ours to shape into the model's blocks. Three parts follow DSM2 v8.5.1's own code, as the GPL allows, so that DWR's gates, rules and QUAL work as with HYDRO: its gate laws (`saint_venant/gate.rs`), its rule language (`fdmr_plugins.dsm2.oprule`) and its tidefile (`fdmr_plugins.dsm2.tidefile`, #120).
- **Published model output** is made from the data below, so it carries their terms; no licence of ours loosens them.
- **DWR data**: credited as the source; DWR's terms bar commercial redistribution.
- **USGS and NOAA data**: US government public data, credited.
- **Map**: OpenStreetMap data under the Open Database License, with the required attribution on the map.
- **Disclaimer** on every screen: educational model, not for emergency or regulatory use.

This section is not legal advice; the license choice deserves a second look before launch.

## 10. Build phases and open questions

The build runs in six phases, each ending in something that can be seen working; Phase 0 retires the risks before any map is drawn. The detailed plan, with workstreams, exit tests and risks, is kept as a record in [history.md](history.md).

1. **Phase 0, proof.** Build DSM2 natively in the model runner (section 9.3). Feed it today's conditions and get a forecast flow field out, with QUAL salinity. Time one run, to set the wait quoted for a what-if, and confirm the model runner can read the whole host's load from inside its container. Confirm every data feed in section 6.
2. **Phase 1, foundations and the river.** The module structure and its build checks (section 4.3); the published format, with its depth axis; the compute engine and UI kept apart from the first line (section 4.2). River routing model with automated calibration of both speeds, wave and water, shown on the map from Shasta Dam to Sacramento. First working pollutant movie. This phase is entirely our own code and Fischer's method. The math library, the model kinds and the region package (section 4.1) are set up here, with the small test region beside the real one.
3. **Phase 2, the Delta.** DSM2 on a schedule, with QUAL salinity and temperature; flow-field publishing; parcel tracking through the channel network. River and Delta joined.
4. **Phase 3, the Bay.** NOAA currents, temperature and salinity; two-dimensional tracking; the extension with outflow drift; the handoff at Chipps Island.
5. **Phase 4, product.** Layers and toggles; the river temperature model; outfalls and decay; read-off answers and landmarks; what-ifs of dam releases and levee breaches, run on request; a simple text History page; phone layout; and the Utilities page on tripofisch.com.
6. **Phase 5, hardening.** Native Linux DSM2, validation checks as automated tests, a notice when a run fails, and license and credits review. Launch follows this phase.

### Decisions log, 24 November 2026

- License: PolyForm Noncommercial 1.0.0 for code, CC BY-NC 4.0 for content. See section 9.4.
- The model runner is its own Proxmox guest; the web guest only serves. See section 9.3.
- Movie length is 14 days, with growing uncertainty shown. See sections 3.4 and 8.2.
- The app does not depend on the original code or on any claim to it.
- History is a simple text page the owner writes and adds to later, with no outside sources and no historic layers: this is a visualization project. See section 2.
- The San Joaquin side of the Delta is in scope as a release location, up to DSM2's boundary at Vernalis. The river above Vernalis stays out.
- This document is kept in the repository's docs folder.
- River calibration keeps wave speed and water speed apart. Release changes calibrate flow routing only; pollutant travel and spreading come from USGS field measurements and natural tracers. See sections 7.1 and 9.1.
- One timeline: the last 14 days, now, and the next 14 days. The past window rolls forward and is kept up to date. "Now" is the opening view. See section 3.4.
- Moving particles show the flow everywhere, always. Particles carrying a pollutant take its colour, and the colour fades as certainty fades. See sections 3.4, 8.2 and 8.4.
- Model kinds and math components are plug-ins behind fixed interfaces, with conformance tests; only the published format carries a version number. The published format and the parcels carry a depth axis from version 1, so 3D mixing models can be added later without a rewrite. See section 4.1.
- The engine is built to serve any geography. Its math is a shared library written once; each region's package picks a model kind for each reach (river routing, 1D tidal network, 2D field, pool, ocean boundary) and its data feeds. Launch ships Shasta Dam to the Golden Gate; other estuaries and rivers follow. See section 4.1.
- The Delta hands off to the Bay at Chipps Island rather than Martinez. Martinez is the fallback if Phase 0 finds NOAA's mesh cannot support the handoff at Chipps. See section 7.4.
- 25 November 2026: the handoff line moved east, to where the rivers narrow (past Collinsville on the Sacramento, at Antioch on the San Joaquin), so that all open water is the two-dimensional mesh's. The mesh's flow across the line is DSM2's at every hour. See section 7.4.
- A pollutant can be released at any time in the last 14 days as well as now or in the forecast; it plays forward through now into the forecast. See section 3.3.
- Confirmed: the Bay extension of tides plus outflow drift (section 7.3), the search for published river dye studies (section 9.1), and the certainty method (section 8.2).
- Map layers: toggles choose what colours the water (plain, contaminant, speed, temperature, salinity, sediment, water level), whether the flow is shown moment by moment or net over the tides, and which overlays are drawn, including the X2 line and measured readings such as dissolved oxygen and turbidity. All four are in version 1. See section 3.5.
- Temperature and salinity are in version 1, computed on the server for every reach. See section 7.5.
- Releases include ongoing outfalls, such as a new sewage plant discharge, and an optional half-life. See section 3.3.
- What-ifs, changed dam releases and levee breaches, are picked from a menu and run on the server only when a visitor asks. The visitor is told it takes a few minutes; the result is kept until the next cycle. When the whole server has been quiet for a sustained stretch, the model runner also works through the menu in spare time; visitors always come first. Only the menu choice is sent to the server. See sections 3.7 and 7.6.
- Bioaccumulation in shellfish is planned for after launch: a virtual shellfish bed, with a menu of real substances and species. See section 3.10.
- The Feather River from Oroville Dam and the American River from Folsom Dam are planned as river reaches of their own after launch. Each starts at its dam's release and is handed on into the Sacramento. See section 3.13.
- Sediment transport is planned for after launch: carried, settled and scoured sediment, turbidity, and particle-bound pollutants. It is to include Cathy Van Ingen's work, as described in section 3.12.
- River levels and floods are planned for after launch, not version 1. That means level against flood stage, flood maps, and water on the floodplain, for snowmelt, extreme rain, big dam releases and dam or levee failures, and their effect on flow and Delta salinity. See section 3.11.
- The UI only displays and the compute only computes, through one interface, so they can run on separate machines. In version 1 the compute engine runs in the visitor's browser. All on-screen text is kept out of code; English only at launch. See section 4.2.
- The specification is agreed as version 1.0. The build follows the build plan (now [history.md](history.md)).
- Address: `tripofisch.com/sturgeon/`, the model's launch page, listed under Utilities (changed from `/fischer-delta/` on 25 Nov 2026). See section 9.3.
- Public name on tripofisch.com: **Sturgeon**, with the sturgeon logo (a sturgeon in a ring marked salinity, flow rate, temperature and depth). Fischer Delta Model Returns stays the project and repository name.
- Hardware: the `webserver` host only. No other machine is touched by this app, for any reason; they run Electric Eel. On that host the app gives way to Electric Eel: capped, lower priority, pinned to the efficiency cores. See section 9.3.
- DSM2 is built natively on Linux, with HEClib v6 compiled from the source in DWR's public DSM2 8.1.2 package. No Windows, no Wine, no request to DWR. NOAA's public Bay archive is continuous since August 2024, so nothing is saved ahead. See sections 7.3 and 9.3.
- Languages: Rust for the math library and compute engine; Python for the model runner, data adapters and publisher, calling the Rust math. See section 4.2 and the build plan ([history.md](history.md)).
- Code is built from small modules with explicit seams; compute and UI are never mixed, and the build enforces the allowed dependencies. See section 4.3.
- Swept all remaining proposals into decisions:
  - up to five releases at once;
  - certainty in words in three tiers;
  - a second, plain test region outside California from Phase 1;
  - the self-hosted map stack;
  - a flood-spill warning in version 1, with modelling after launch;
  - a what-if menu of six Delta breaches, two river breaches and four release levels;
  - about 20,000 parcels on a phone to start;
  - the update cadence;
  - custom what-ifs and ensemble spread after launch.

### Decisions log, 25 November 2026

- The Bay's currents are NOAA's tides with DSM2's net outflow. NOAA's San Francisco Bay model draws about 1,200 m3/s inland past Chipps Island on net, set by its open tidal boundary near Rio Vista, where the measured Delta outflow is about 290 m3/s seaward. Each hour of the Bay gets a steady flow from Chipps Island to the sea that makes its tidally filtered net flow across the join DSM2's; the tides are untouched (build plan, Phase 3). From 25 November 2026 the added flow is set hour by hour, so that the Bay's flow across the join is DSM2's at every hour, tide and net alike. DSM2's tide there checks well against USGS's measured tidal flows upstream (correlation 0.955 at Rio Vista, 0.975 at Jersey Point); NOAA's is 13% smaller than DSM2's at the join.
- The Bay's salinity and temperature are NOAA's, corrected each day by the misfit measured at thirteen stations (USGS's Bay network and CDEC), spread over the mesh along the water. NOAA's salinity reads up to 16 psu too salty from Richmond into Suisun Bay (issue #6); its temperature is within half a degree.
- The Bay extension past NOAA's 48 hours is fitted to a year of NOAA's archive every 2 hours (73 GB fetched once), with the recent non-tidal offset carried on, so the Bay runs the Delta's 14 days.
- The viewer is served from the model runner by its own Caddy at `tripofisch.com/sturgeon/bay-delta/`, behind the web edge, which forwards that path to it (approved 25 Nov 2026).

### Decisions log, 28 November 2026

- License: the GNU General Public License, version 3 or later, for all the code, in place of PolyForm Noncommercial 1.0.0; Creative Commons Attribution 4.0 for written content, in place of BY-NC 4.0. The owner's decision, irrevocable for what is released under it. Data keep their own terms, and the published output carries them. See section 9.4.
- Our own 1D tidal network solver in the math library, in place of DSM2's HYDRO over time (#118), built as blocks behind one interface (the flooded-island element, #115, the first). See section 10, before the next region.

### Decisions log, 29 November 2026

- Flood stages and depth for 1.0 (issue #48): the bed under open water from what the model already holds (DSM2's cross-sections, NOAA's mesh bathymetry); the Weather Service's flood categories at every gauge on the model's water, compared only where the gauge's rating or datum checks against the model; the land lower than the water as a labelled overlay, not a flood forecast. Routing water onto land is #125 (2.0).
- Our own solver in 1.0 runs beside HYDRO in every live Delta cycle and is compared on every check: the shadow (#120). HYDRO stays the published model. Switching it off needs DWR's inputs read through a driver of our own, which is 2.0 (#126). See section 7.2.
- The water-source (fingerprint) layer is removed, with its QUAL run: no measurement can check where water came from, so it could not be audited. See section 7.5.
- A misfit that a thorough search cannot trace to a sourced cause is closed once it is narrowed and documented on the experiments page as a known misfit, not tuned (#41 to #45). See section 9.2.
- Land units by island or land group, with land types, are 2.0 (#128). Bank types, each with its own pollutant uptake, go with the pollution model (#32, 2.0).

### Open technical questions, answered in Phase 0

- Does DSM2's forecast mode run cleanly from a script on our live inputs? (A historical run already takes 13 seconds for 14 days.)
- What is the real forecast horizon and file size of NOAA's Bay product?
- Which stations give each export, gate and inflow value in near real time?
- Which river gauges have field measurements, conductance and temperature records long enough to calibrate water velocity and dispersion? Are there published time-of-travel or dye studies on the Sacramento?
- Do NOAA's Bay files carry temperature and salinity, and at what depths?
- How does DSM2's forecast mode set salinity at Martinez, and what weather inputs does QUAL need for temperature?
- Where are public levee locations and island floor elevations for the Delta, and how has DSM2 represented past breaches?

### Before the next region

- A general 1D tidal model: DSM2 or another open model set up on the new network, or our own solver in the math library (section 4.1)? Answered 28-29 November 2026: our own solver (#118), which runs beside HYDRO in the Delta (#120). The Rhine-Meuse delta's tidal branches run on it, through a driver built from open data (`fdmr_plugins.open_network`, #23), every hour since 29 Nov 2026 (#152).
- Answered 26-27 November 2026: the second region is the Rhine-Meuse delta (issue #23), live with three river reaches, then six and its tidal network. The next is to be the river with the richest measured dye studies (issue #31). Answered 29 November 2026: the Monocacy, with Conococheague and Antietam Creeks, as a validation river set with no published map (`docs/validation/validation-rivers.md`).

## Sources

- [DSM2 source, build guide and documentation](https://github.com/CADWRDeltaModeling/dsm2), read 24 November 2026
- [DSM2 at the Department of Water Resources](https://water.ca.gov/Library/Modeling-and-Analysis/Bay-Delta-Region-models-and-tools/Delta-Simulation-Model-II)
- [NOAA San Francisco Bay Operational Forecast System](https://tidesandcurrents.noaa.gov/ofs/sfbofs/sfbofs_info.html)
- [NOAA forecast system data on AWS](https://docs.opendata.aws/noaa-ofs-pds/readme.html)
- [USGS Water Data APIs migration guide](https://api.waterdata.usgs.gov/docs/ogcapi/migration/)
- [California Nevada River Forecast Center hourly forecast files](https://www.cnrfc.noaa.gov/deterministicHourlyProductCSV.php)
- [NOAA Global Historical Climatology Network hourly (GHCNh)](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly)
- [National Weather Service API](https://www.weather.gov/documentation/services-web-api)
- [Protomaps](https://protomaps.com/)
- Fischer, H. B. (1966). [*Longitudinal Dispersion in Laboratory and Natural Streams*](https://thesis.library.caltech.edu/9180). PhD thesis, California Institute of Technology (advisor Norman H. Brooks); also W. M. Keck Laboratory of Hydraulics and Water Resources Report KH-R-12.
- Fischer, H. B., List, E. J., Koh, R. C. Y., Imberger, J. and Brooks, N. H. (1979). [*Mixing in Inland and Coastal Waters*](https://doi.org/10.1016/C2009-0-22051-4). Academic Press, New York, 483 pp. Chapter 5, mixing in rivers, is the source of the dispersion estimate in section 7.1. Citation checked 25 Nov 2026.

The NOAA, USGS and River Forecast Center entries were checked from search results, not read in full; Phase 0 reads each one properly.
