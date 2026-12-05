# The block contract, version 0.1 (draft)

This is an extensible design contract; not every declared quantity is exchanged
by every live join. Section 9 maps it to implementation. See [current model status](current-model.md)
for supported material phases, water/salt/heat limitations and research-only paths.
Descriptor validation is not a proof of coupled physical conservation.

The model is built from blocks, one for each kind of water: a mountain stream, a winding river, a single bend, rapids, a tidal channel network, a flooded island, a gate or weir, a bay, the continental shelf. Each block holds its own physics. Blocks are joined at **ports**, and this contract fixes what crosses a port, so that any two blocks can be joined without either knowing how the other works inside. Someone can then replace one block, or one law inside a block, with their own, and the rest still fits.

The contract will be incomplete: we will meet water this draft does not describe. So it is written to be extended (section 8). The quantities that may cross a port are listed in a machine-readable registry, [`contract/quantities.toml`](../contract/quantities.toml), and this document says what the fields mean.

## 1. Blocks

A block is described by a **block descriptor**:

```toml
[block]
id = "franks_tract"                # unique in the region
type = "pool"                      # a block type (section 6)
contract = "0.1"                   # the contract version it speaks
dims = 0                           # 0 (well mixed), 1 (along a line), 2 (a surface), 3

[block.laws]                       # one named law per process; each in the maths register
storage = "basin-volume-curve"
opening = "orifice-in-out"
mixing = "well-mixed"
vertical = "well-mixed"            # the profile it assumes over depth (section 3)

[block.values]                     # per-instance values, each with its source
basin = { file = "basins/franks_tract.csv", source = "ref:dwr2026dsm2input" }

[[block.port]]
id = "false_river"
joins = "delta:node:103"           # the other side: block:kind:id
role = "takes-level"               # section 4
normal = 230.0                     # degrees from north: the direction counted positive (into this block)
layers = { scheme = "single" }     # section 3
quantities = ["discharge", "level", "salinity", "temperature", "ssc", "parcels"]
```

- **Laws.** A law is named, sourced and tested once, in the maths register (`docs/maths.md`), and used by name. A block type lists the processes it needs a law for. An instance may choose another law for a process, as long as that law is in the register, or is an extension (section 8).
- **Values.** Every number an instance uses is given with its source (`ref:` key) or its record as an empirical value. That is the rule the rest of the model already follows.
- **The assumptions page** is generated from descriptors. It shows, place by place, which blocks are used, which law each uses for each process, and every value with its source.

## 2. Ports

A port is where a block meets another block, or meets the outside world (a tide, a river's inflow, the atmosphere). Each port declares:

| Field | Meaning |
|---|---|
| `id` | Unique within the block. |
| `joins` | The other side: another block's port, or a boundary (`boundary:tide:<site>`, `boundary:inflow:<site>`, `boundary:outflow:<site>` where water leaves the model, `boundary:atmosphere`). |
| `where` | Its place: a point (lon, lat), a line (lon, lat pairs: a cut across a channel or a mesh's edge), or an area (a polygon: the surface, for the atmosphere). |
| `normal` | The direction counted positive, as degrees from north, into this block. A flow or flux into the block is positive. |
| `role` | Which side sets what (section 4). |
| `layers` | The vertical structure of what crosses (section 3). |
| `time` | Its time axis (section 5). |
| `quantities` | What it carries: names from the registry, each with optional per-quantity settings (`representation`, `classes`). |

Two joined ports must agree on `where` (to a tolerance in metres), have opposite `normal`s, take complementary `role`s, and share their quantities. A quantity only one side has is either supplied by a stated default, which is an assumption and listed, or the join is refused.

## 3. Depth: the vertical structure

Water at one place often moves differently at different depths. In a salt wedge, such as the Rhine's Nieuwe Waterweg, fresh water flows out over salt water flowing in. In a stratified bay, the surface and the bed exchange differently, and sediment travels mostly near the bed. So **every port carries a vertical profile, never one number per quantity.**

```toml
layers = { scheme = "sigma", n = 10 }                  # fractions of the local depth, surface to bed
layers = { scheme = "sigma", bounds = [0, 0.4, 1] }    # the same, its interfaces given: here two layers, the top 40% and the rest
layers = { scheme = "z", levels = [0, -2, -5, -10, -20] }   # fixed levels, m on the block's datum
layers = { scheme = "two-layer" }                      # an upper and a lower layer, with the interface's level a quantity
layers = { scheme = "single" }                         # depth-averaged: one layer, the whole depth
```

- **Values per layer.** A quantity is given per layer, surface first, with each layer's thickness (`layer_thickness`, a quantity like any other). Velocity in a layer is that layer's mean; concentration is the layer's flux-weighted mean (flux ÷ discharge), so that flux = discharge × concentration holds per layer.
- **A depth-averaged block** (`single`) must declare in `laws.vertical` the profile it assumes. A joined block that resolves depth then knows how to spread the averaged values, and the assumption is listed. Profiles include:
  - `well-mixed`: uniform;
  - `logarithmic`: the velocity profile over a rough bed, needing a roughness length;
  - `power-law`;
  - `two-layer-exchange`: estuarine circulation from a density difference, needing the salinity difference;
  - `rouse`: suspended sediment concentrated toward the bed, needing settling velocity and shear velocity.
- **Mismatched schemes** are joined by conservative remapping. Each layer's flux is redistributed by overlap of depth, so the total over depth is kept exactly. The remapping is a named law too: a port whose scheme differs from the other side's names it, `layers = { ..., remap = "conservative-overlap" }`, a law of the maths register's `layer-remap` part. A state (a concentration, a temperature) takes the overlap-weighted mean of the layers it covers; one layer meeting several spreads by the single side's `laws.vertical` profile (`well-mixed`: the same value in each).
- **The free surface and the bed** are quantities at every port: `level` (water surface) and `bed_level`. So depth, and the layers' positions, are always known.
- **A declared profile is checked, not only listed** (#181). Where a depth-averaged tidal network's water carries salt, each run works out Fischer's estuarine Richardson number for each channel and step, and flags where the block assumes `well-mixed` but the water it computes is strongly stratified (above 0.8), and where salt reaches a seam: a junction whose other side carries no salt, or carries it in one layer (`fdmr_plugins.stratification`, the maths register's `well-mixed-check`). The flags are the reach's `vertical_checks` (docs/format.md), shown on the assumptions page, and the map's "Mixing" layer shows the number. A flag is where a layered block carved in (section 9) would matter.

## 4. Who sets what: roles

Joined blocks must not both set the same thing. As in every coupled hydraulic model, one side gives the water level and the other answers with the flow (or one gives the flow and the other answers with the level):

| Role | The block | Example |
|---|---|---|
| `takes-level` | is given the level at the port and returns the flow through it | a pool's opening; a channel end at a tide |
| `takes-flow` | is given the flow and returns the level | a channel end fed by a river gauge |
| `shares` | solves the port together with the other side in one system | channels joined at a junction inside one network solver |

What the water carries crosses with it:
- **Upwind.** A tracer's concentration on inflow is the upstream side's.
- **Fluxes are the exchange.** Mass crosses as a flux, not as a concentration copied across, so mass is conserved whichever side's time step is longer.
- **Dispersive exchange** across a port (a tracer moving against the net flow by mixing) is a flux of its own, given by a named law.

## 5. Time

- **Times** are UTC, in seconds since 1970.
- **Representation.** Each quantity on a port's time axis says how it is represented:
  - `instant`: a level at a moment;
  - `interval-mean`: a flow's mean over the step;
  - `interval-total`: the volume or mass that crossed in the step.
- **Fluxes between blocks are exchanged as interval totals.** A block stepping every 5 minutes joined to one stepping hourly then conserves mass exactly. The finer block sums its twelve steps; the coarser one hands its total out over them by a stated law.
- **Each port's values carry a certainty** (0 to 1), as the published format does (specification 8.2), so certainty follows the water from block to block.

## 6. Block types

A block type is a kind of water with a fixed set of processes it needs laws for. The starting list follows; it will grow.

| Type | Dims | Processes needing a law | Notes |
|---|---|---|---|
| `stream` | 1 | routing, friction, dispersion, heat exchange, aeration, sediment, storage | steep, shallow; pools and riffles; the gauge network is sparse |
| `river-reach` | 1 | routing or dynamic flow, friction, dispersion, lateral mixing, heat, sediment, dead-zone storage | subtypes by form (#27): `winding` (high sinuosity), `bend` (one strong bend: secondary flow), `rapids` (steep: aeration, energy loss), `groyne-field` (dead zones) |
| `tidal-network` | 1 | dynamic flow (Saint-Venant), friction, junctions, dispersion, salt intrusion | DSM2 today in the Delta; our solver (#118) runs beside it in every live Delta cycle (#120), reading DWR's inputs through its driver (#126). The Rhine-Meuse's tidal branches run on our solver, published every hour (#152) |
| `pool` | 0 | storage, openings (in and out), mixing, wind stirring, settling | flooded islands, forebays, polders (#115) |
| `flooded-area` | 2 | shallow flow (with momentum: jets in, sinks out), bed friction, vegetation drag, wind stress and set-up, wind-wave stirring, settling, uptake by what lives there | flooded islands, marshes, polders (#121): slow, shallow, weedy water that holds water long, so it is very sensitive to weather and a hotbed of uptake. Per instance: its outline, bed, breaches (each face with its bank's crest where it stands on a bank, so ground beside the water floods only over it, #125), and a vegetation type and cover per cell (see below). Its free surface is stepped semi-implicitly, so deep or still water takes long steps (#174). What it carries goes through its cells, each well mixed, and parcels cross its bank faces into it and back (#174). Tidal marsh and flats beside the Bay mesh are the same block in its level-pool form (#134): no flow solved in it, its water standing at the mesh's level at its mouth over its own ground, filled and drained through the mouth with the tide; per instance its ground's water against level and its mouth |
| `land-unit` | 0 | what it takes and returns (diversion, seepage, drainage), its water's salt and other substances held from step to step | the land behind the levees draining to one node: farmed islands, managed wetlands, polders (#128). Per instance: the node it drains to, its area by land type and soil; its type carries the root zone's store (see below) |
| `structure` | 0 | its own flow law | gates, weirs, barriers, pumps, culverts: operated by rules or measured settings. Our solver has DSM2's weir and pipe laws and DWR's operating rules (#120) |
| `canal` | 1 | flow, quality | an export canal: carries what its intake takes, with no gains or losses |
| `estuary-1d-layered` | 1 | two-layer flow, interfacial friction, entrainment, salt exchange across the interface, mixing where the interface cannot hold | a salt wedge in a narrow channel (the Rhine's Nieuwe Waterweg). Designed, not built: [design/salt-wedge.md](design/salt-wedge.md) (#179) |
| `bay` | 2 or 3 | currents, tides, wind, stratification, waves | the Bay today (NOAA's model, corrected) |
| `shelf` | 2 or 3 | currents, upwelling, the coast's own tide | outside the Golden Gate (#104 to #114): today the coast past the Bay, NOAA's West Coast model (#113), its upper water in 2D, joined to the Bay's mesh along a line |
| `floodplain` | 2 | inundation, storage, infiltration | ground beside the network, as `flooded-area` blocks that take water over their banks (#125); in our solver's runs, not live |
| `atmosphere` | 2 | wind stress, heat, rain, evaporation | a boundary block |
| `bed` | 2 | settled sediment, erosion, consolidation, pollutants bound to it | under any water block |
| `biota` | 0 or 1 | uptake, loss, growth | bioaccumulation, blooms (#32) |

### Vegetation and uptake

A block whose water holds vegetation (a flooded area, a marsh, a weedy channel) gives, per cell or element, a vegetation **type** and its **cover** (0 to 1). Each type is described once, in a table its block names:

```toml
[[block.vegetation]]
type = "egeria-densa"                          # a submerged weed
drag = { value = 0.5, unit = "1/m", source = "ref:..." }   # per unit depth, at full cover
[block.vegetation.uptake]                      # by substance (the registry's substance:<id>), each with its law and source
"substance:copper" = { law = "first-order-uptake", rate = 1e-6, unit = "1/s", source = "ref:..." }
"substance:nitrate-n" = { law = "first-order-uptake", rate = 5e-6, unit = "1/s", source = "ref:..." }
```

Uptake depends on the pair, the plant and the pollutant, so it belongs in that table and not in the solver. New types and new substances are added rows. A type with no entry for a substance takes none of it: no uptake is assumed. The 2D block (`fdmr_math::shallow2d::Grid`) already carries a type and a cover per cell, which drive its drag. A region keeps its types in `regions/<id>/vegetation.toml` and each flooded area's mapped cover in `regions/<id>/vegetation/<name>.json` (#121). Uptake laws come with the pollution work (#32): see "Uptake by place" below.

### Uptake by place

A block's water is a **kind of place** too: a channel, a tidal wetland, a flooded island, a forebay. The kinds are described once, model-wide, in `substances/places.toml`; each substance gives its own areal removal rate for each kind (`substances/substances.toml`, `areal`, with its temperature factor), lost at that rate over the water's depth there, the first-order areal model of treatment wetlands (`uptake-by-place` in the maths register). A kind with no rate for a substance takes none of it. Which kind each channel and pool is, and how fast what settles in a pool is buried, is the region's (`regions/<id>/places.toml`, published with each cycle as `places.json`). A river reach has no kind: a fast river carries what it is given through. The vegetation type above is the finer form of the same idea, per cell of a flooded area; when flooded areas are published blocks (#121), a vegetation type's own uptake will stand for its cells, and the land unit's type (#128) for the land behind the bank.

### Land units and land types

A **land unit** is the land behind the levees that takes water from one node and drains back to it: a farmed island, a managed wetland, a polder. It is a block of its own, joined to its node by a port that carries what it takes (diversion, seepage) and what it returns (drainage), each a flux with the substances it carries. Its water and salt balance run inside the step: what it takes brings salt in at the node's concentration, what it returns carries what it holds, and the water the land evaporates leaves its salt behind. A balance enforced afterwards over windows, by passes of the whole run (Rath, Hutton and Roy 2025), is the first form of the same idea (`salt-balance` in the maths register; the in-step block is `soil-store`).

Each unit has an area of one or more **land types**, each on a soil. A type is described once, in a table its region keeps (`regions/<id>/land.toml`), every value with its source:

```toml
[[land_type]]
type = "farmed-island"
available_water = { lowland = { value = 0.22, unit = "1", source = ["ref:..."] }, upland = { value = 0.16, unit = "1", source = ["ref:..."] } }
root_depth = { lowland = { value = 1.219, unit = "m", source = ["ref:..."] }, upland = { value = 1.524, unit = "m", source = ["ref:..."] } }
```

The root zone's store, area times available water times root depth, is the water the unit's salt mixes in: how long the unit holds what it takes is that store over its drain's flow (months on the Delta's islands). What else a type's water does (evapotranspiration, rain, leaching water, groundwater) is in the flows the region's inputs give the unit, where its land-use model makes them (DWR's DETAW and DCD in the Delta); a region whose inputs do not will give them as the type's values, each sourced. A type may also give the salt its land adds itself, in `salt_source` tables (#191): each source per soil, either a `rate` per area per year (dissolved salt in g/m2/yr, or conductance times water depth in uS/cm m/yr) or the `water` that brings it (m/yr) times its `conc`. Salt given by mass becomes the network's conductance through the region's `[salt] tds_per_ec`. Which sources a run takes is named with the law (`soil-store+groundwater+peat`). New types (a tidal flat, an open-water wetland, a polder) are added rows. A unit's areas are the region's (`regions/<id>/land_units.json`, built from its own land data); a unit with none keeps the given drain series and its assumptions page says so. The land type is separate from the bank type below: one is the land behind the levee, the other the levee face the water touches.

### Banks and stranding

A channel or shore block gives, per element or edge, a **bank type**: what a floating substance meets at the water's edge. It is the same pattern as vegetation, one step out: the vegetation is in the water, the bank is its edge. The types are described once, model-wide, in `substances/banks.toml`, each with the classes of NOAA's Environmental Sensitivity Index it stands for (riprap levee 6B and 8B, marsh edge 10A and 10B, mudflat 7 and 9A, sandy beach 3A and 4, gravel bar 5 and 6A), since an ESI survey is the shoreline record most regions will have:

```toml
[[bank]]
id = "marsh-edge"
esi = ["10A", "10B"]
```

What a substance does at each type belongs to the substance (`substances/substances.toml`, its `shores`): the share of its meetings with the bank at which it strands, and the rate at which the water takes it back, each sourced per type and per substance. A type with no entry for a substance holds none of it. Which bank an element has is the region's (`regions/<id>/banks.toml`), from its own surveys, never one default for every bank; where a region has none, nothing strands and its assumptions page says so. New types are added rows at the end of the list (the engine numbers them in order, at most eight). The land behind the bank is a separate modifier, the land unit's type (#128).

A network channel's floating parcels meet its banks by lateral mixing (`lateral-mixing-to-typed-banks` in the maths register); a mesh's shore edges strand what reaches them with the offshore work (#114). The substances themselves, and the laws that weather them, are the substance library (#32): `substances/`, its maths in `fdmr_math::fate`.

## 7. Quantities

The registry, [`contract/quantities.toml`](../contract/quantities.toml), lists every quantity that may cross a port. For each it gives:
- its SI unit;
- what it means;
- its sign convention;
- whether it is a `state` (a level, a concentration) or a `flux` (a discharge, a mass flux);
- whether it is given per layer;
- for families, how members are named: `substance:<id>` for a released pollutant, `sediment:<class>` for a sediment class.

Units are always SI, and a block converts at its own edge (DSM2's feet stay inside the DSM2 block).

## 8. Extending the contract

- **Never redefined.** A quantity, field or role, once released, keeps its meaning for good. New things are added.
- **Versions.** The contract carries a version: `major.minor`.
  - A minor version adds quantities, fields, roles, block types or profiles. A reader ignores what it does not know, as the published format's readers do.
  - A major version changes what an existing thing means, and is avoided.
- **Extensions.** Anyone may add their own quantity, law or field under a namespace: `x-<name>.<thing>`, such as `x-tudelft.bed_ripple_height`. They must say its unit and meaning in their own registry file, in the same format. An extension that proves useful is adopted into the registry under a plain name, in a minor version. Its old name is kept as an alias.
- **Machine-checked.** A checker (`tools/check_contract.py`, section 9) validates every descriptor against the registry. It checks:
  - every quantity is known;
  - every unit is SI and matches;
  - every law named is in the maths register;
  - every value has a source;
  - joined ports agree (place, normal, roles, and layers: the same scheme, or a remapping law named where they differ).
- **Gaps are listed, not hidden.** Where a join needs something one side cannot give, the default used is an assumption on the assumptions page, with what would replace it.

## 9. How it maps to what runs today

- The published format ([format.md](format.md)) is the contract's first concrete port: between the model runner's blocks and the compute engine. Its field files have a depth axis (`layers`). The Bay publishes its temperature and salinity in three sigma layers as well as depth-averaged (format 1.2, `<day>.layers.fdf`); every other field has one layer. Its handoffs (cuts, junctions, outlets) are ports.
- **The solver's `Element` interface** (`fdmr_math::saint_venant`) is the contract inside one solver, a `shares` port: an element declares the nodes it joins, its own unknowns and equations, and the flows it exchanges. Its elements are channels, pools (#115), gates (`saint_venant::gate`, #120) and the 2D flooded area (`saint_venant::flooded` on `fdmr_math::shallow2d`, #121).
- **The maths register** (`python/fdmr_plugins/registry.py`, `docs/maths.md`) is where laws are named, sourced and tested.
- **The assumptions page** (`assumptions.html`) is where an instance's choices and gaps are shown, place by place.

Block descriptors and their checker (#119):
- **Descriptors** are files, one per block running today: `regions/<region>/blocks/<block id>.toml`. Each names its reach in `region.toml` (`block.reach`). Its values point at the region files that hold the numbers (`file`, and `at` for a place in a TOML file), so a number is written once.
- **A port's `joins`** names the other side as `<block>:<kind>:<id>`: the port of that block with that `id`, and that `kind` (`port` when it gives none). The two ports must point at each other.
- **`supplied`** on a port names where a quantity comes from when it is not the other side: a boundary, or a source. Many of the Delta's inflows are like this: DSM2 takes its flow from the gauge, and the river hands on only its parcels.
- **The first layered ports** (#122) are the Bay's: its temperature and salinity in the layers `bay.toml` [layers] gives (surface, middle and bed thirds), made from NOAA's 20 sigma layers by the same remapping law (`conservative-overlap`, `fdmr_plugins.layers`). Its currents are depth-averaged, spread evenly over the layers (`laws.vertical`). The Delta's side of its join stays single-layer: the Bay's port names the remapping, and the Delta's value meets every layer as the well-mixed profile gives it (`fdmr_plugins.fvcom.correct.seam`).
- **Hydraulic feedback and parcel exchange differ.** Existing river/Delta/canal joins do not solve a two-way coupled level response. Supported parcel transfers can be bidirectional, including the Bay/coast shared mesh. Reported discharge matching does not close local water continuity or ambient salt/heat inventories.
- **Our transport block's step** (`fdmr_plugins.transport.Water`) is the contract between a flow solver and the transport block: each step's volumes, end flows, and the flows to and from outside at each node and pool. Inflows and outflows are given apart (`node_inflow` with its `node_load`, and `node_outflow`), so a drain and a diversion at one node each carry their own salt, as in QUAL. Its fields after `q_end` are given by name only. The land units (`fdmr_plugins.transport.land`, the region's `land.toml` and `land_units.json`) join the block through it, in the experiments only (#124, #128).
- **Our solver's water for the transport block** (`fdmr_plugins.transport.state.State`, #156) is that step for every record of a solver run, with no tidefile between them: each record's end flows and pool openings' flows as the step's means, weighted theta at its end as the solver weights them, each channel's and pool's water as the solver counts it, and the flows from outside as the solver took them. A gate's own node is one with its junction. `fdmr_plugins.dsm2.qual_driver.run` takes it as it takes a tidefile, and `Joined` takes one water up to a record and another after it (the shadow's: HYDRO's up to its window, ours in it). The block's EC is written as QUAL writes its output (`qual_driver.write_output`), so the published `ec` and `salinity` read ours as they read QUAL's. A flooded area (a 2D block) is: its cells' water and each step's water through each of its faces, as the solver counts them (#174, `State.basin_volume`, `basin_flow`; `Water`'s fields of the same names), so each cell changes by exactly what its faces passed and its bank faces pass what the network gave it. The same water, written as a network reach's day files with each cell a pool and each face a junction (`fdmr_plugins.transport.reach`), carries parcels across its banks for the browser's engine.
- **The checker**, `tools/check_contract.py`, validates every descriptor against this document, the registry, the maths register and `references.toml`, and writes `ui/public/blocks.json` for the model editor (`ui/editor/`). It runs in CI.
- **Quantities the registry lacks** are FDMR's extensions, `contract/x-fdmr.toml`: the dew point and cloud cover the heat budgets take from the weather.

**Parts and carving** (#178, `fdmr_plugins.carve`):
- **A part** is named by a selection: `channels = [...]`, channels of a network block by their ids, or `stretch = { from_m, to_m }`, a stretch of a river reach by its chainage.
- **A part's own values** are the region's `regions/<id>/parts.toml`, `[[part]]` tables of `block`, the selection, and each value with its unit and source: `manning` for a network's channels (set) and `dispersion_factor` for a network's channels or a river's stretch (times the block's own). A later table sets over an earlier; factors multiply. Our solver on an open-data network takes them, and the Delta's run in its own copy of DWR's channel table, which HYDRO, our solver and QUAL read.
- **Carving** makes a part a block of its own: a descriptor `blocks/<new id>.toml` with `carved_from` its parent, `[block.parts]` its selection, its own values, and a port at each **cut**, where the part meets the rest of its parent: a junction a selected channel shares with one left in the parent, or a stretch's end that is not the reach's own. A cut port has `kind = "cut"`, `role = "shares"`, single layers, `where` the junction (where the network's file places it) and the quantities its parent computes on the water; the parent gains the matching port (`<new id>@<cut>`), and nothing else of it changes.
- **Why `shares`.** Both sides of a cut are solved in the same system by the same solver, as our solver already joins channels, pools and the flooded area in one Newton system, and as Delft3D-FM and SCHISM join their parts in one matrix. There is no time-step mismatch, no lag and no reflection at the seam, and no overlap to iterate. Two blocks that must step apart (a 2DV wedge block on a finer step, #179) would instead exchange interval totals across the cut, one side giving the level and the other the flow, with a non-reflecting condition where a tide crosses: none does yet. A cut for a salt wedge belongs upstream of the salt's drought maximum, and the seam flag above says when salt reaches one.
- **Its laws are its parent's.** No solver of ours takes a law of its own for part of the water it solves yet, so the checker refuses a carved block naming another, and a what-if carving one is refused with that reason. Its values are its own.
- **The checker** confirms a carved block is its parent's type and reach, takes parts its parent has (where the parent's channels are in the region's files: an open-data network) and no other carved block takes, and that its cuts and its parent's ports at them are exactly where the part meets the rest; and that `parts.toml` names real blocks, parts and values, each with its source.
- **In a what-if** (docs/format.md, "Model edits"): `part` and `carve` edits, made in the region's copy, the copy checked by the checker. The model editor drafts both from a picked channel or river element, and draws a carved block in its own colour with its cuts as interfaces, on the map and in the schematic.

What does not exist yet:
- ports' `where`, `normal` and `time` in the descriptors (the joins' places are worked out from the geometry at run time);
- units on ports: a port's quantities take the registry's units, so the checker has none to compare;
- a coupled three-dimensional solution of our own across the region. Bay/coast scalar layers and surface/bed current views are published source-model products; the 1D hydraulic solver remains depth-averaged without density feedback;
- descriptors for gates (`structure`) and flooded areas (`flooded-area`). Both are built in our solver, but neither is part of the published Delta. DWR's gates run inside the Delta block's DSM2 run, as its values (`gate_rule`, `fixed_gates`), and in our solver beside it (the shadow, #120). Franks Tract's 2D block runs in the solver's tests and validation (#121), and flooded ground beside the network, with its salinity and parcels, in the #125 and #174 network runs. Our solver is now selectable and publishes represented flooded geometry; DSM2 remains the default. This does not imply independent descriptors or a validated flood forecast for every flooded area. The Bay's marsh storage (#134) is published, in the Bay mesh's geometry (`storage`), with no descriptor of its own yet;
- complete independent descriptors for land units (`land-unit`) and our transport block. Own transport now runs with the selectable solver version; additional land-state and assimilation configurations remain research;
- interval totals at the joins between our blocks (the Delta-to-Bay join corrects flows hour by hour instead);
- a carved block with laws of its own, such as Franks Tract as a 2D `flooded-area` block in the Delta's own run, or a river stretch with another dispersion law (#178: its values only, so far);
- carving the Delta in the published model: a carve's values reach DWR's channel table, so HYDRO runs it, but independent laws across carved cuts still need a supported solver/transport contract; selecting our solver alone does not implement that feature.
