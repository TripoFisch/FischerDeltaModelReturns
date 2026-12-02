# Tidal marsh and flats beside the Bay mesh (#134)

The coverage audit (#117, `docs/coverage/sf-bay-delta.md`) found 348 km² of marsh and 7 km² of intertidal flats that no reach carries, Suisun Marsh and the Napa-Sonoma marshes above all. NOAA's mesh keeps the sloughs and leaves out the marsh plain and the flats beside them, so the 2.0 mesh rebuild could not carry them. Now each such area's tidal ground is storage beside the mesh: filled and drained through a mouth on the mesh with the tide.

## The maths (`tidal-storage`, the maths register)

- **A unit is a level pool** (`fdmr_math::tidal_storage`): its water stands at the mesh's level at its mouth node, over its own ground. Its water against level is its ground's: at each level, the depth over every one of its 3.3 m cells below it. Over a rising tide it takes in what the rise covers it with, and gives it back as the tide falls: its tidal prism. Its flow is the rate its water changes, as Boon (1975, ref:boon1975) took a marsh basin's discharge from its hypsometry and the level in its creek.
- **Not taken:** the lag of its creeks behind the mouth, so the prism is the most it can exchange in a tide; and any effect on the mesh's own flows, which are NOAA's.
- **What its water carries** is well mixed in it: water coming in carries the mouth's, water going out the unit's own (`mixed`).
- **Parcels** (`fdmr_compute::mesh` `set_storage`, in the browser and from Python): one within `reach_m` (500 m) of a filling unit's mouth goes in at the rate the water there does, the unit's inflow over the step over the mesh's water within that reach; a stored one waits at the mouth, in the water (it decays as it would there), and comes back out at the rate the unit's water leaves. As the tide falls to the unit's lowest ground, every parcel comes back.
- **Checks:** a plain's table (its area times the depth over it), the well-mixed exchange, parcels going in and out as the water does (`tidal_storage.rs`), and on a mesh, parcels released at a marsh's mouth stored at high water and all back by low water, none lost (`mesh/mod.rs`). The builder: the tide reaching a marsh through its creek and not behind a levee (`python/tests/test_marsh_storage.py`).

## The units (region data)

`regions/sf-bay-delta/marsh.toml` sets the rules; `python -m fdmr_runner.marsh_build regions/sf-bay-delta --bay-geometry <a published cycle's geometry/bay.json> --work DIR` writes `marsh_storage.json`. For each of the audit's marsh areas of 1 km² or more and flats of 5 ha or more:

1. its outline, OpenStreetMap's (ref:osm);
2. USGS 3DEP's bare earth (ref:usgs3dep_image) over it and 600 m about it, on 3.3 m cells, and the Bay mesh's triangles over it, each cell its nearest node's;
3. the tide's reach: from the mesh's water, cell to neighbouring cell, wherever the ground is below mean higher high water plus 0.3 m (spring tides), on 10 m cells each the highest of its 3.3 m cells, so a levee's crest a few metres wide still stands across the way;
4. of the cells it reaches, those whose ground stands in the band the tide works over: a marsh plain at or above mean sea level, a flat at or above mean lower low water;
5. those cells, by the mesh node they fill from, grouped within 2 km into one unit at the node serving most.

The tide's datums are NOAA's at the nearest of nine stations with NAVD88 (CO-OPS, epoch 1983-2001, ref:noaa_coops_mdapi; `marsh.toml` [[station]]). The Bay's publish (`fdmr_runner.bay.storage_units`) puts each unit at the mesh node nearest its mouth and its table on the mesh's own datum there: NOAA's mesh level is its model's own, so a NAVD88 level is the mesh's mean level at the node over the hours published plus its height over the station's mean sea level.

### Why the band (step 4)

3DEP's bare earth cannot tell Suisun Marsh's managed wetlands from tidal marsh. Over the audit's largest area (OpenStreetMap relation 8419387, 107 km²) the lowest way over the ground from the mesh's water reaches 92 km² below 1.5 m NAVD88 (spill levels: 0.9 km² below 0.5 m, 32.9 km² at 0.5 to 1.0 m, 59.0 km² at 1.0 to 1.5 m), over ground with a median of 0.3 to 0.5 m: subsided land behind levees, open in the lidar where gates and culverts pass through them. Taken as tidal, they would hold about two metres of water at high tide. Even with the tide's reach at mean higher high water and only ways 30 m wide, 99 km² stayed connected. A natural tidal marsh plain stands near the high tides; a plain well below mean sea level inside a marsh is diked land (a land unit, #128), or a pond whose surface 3DEP flattened as flown. With the band, Suisun's area keeps 10.4 km² of tidal marsh (its fringe on the sloughs).

RESULTS

## What follows (#228)

- **Restored tidal ponds are left out.** A salt pond or diked wetland breached to the tide (Napa-Sonoma's ponds, Cullinan Ranch, Sonoma Baylands) is subsided ground open to the tide, which the band takes for diked land. A map of tidal and managed wetlands (SFEI's Bay Area Aquatic Resource Inventory) would tell them apart.
- **3DEP flattens water to its surface when flown**, so a pond's or a creek's water below that is missed: the prisms are of the marsh plains above, and low.
- **No published prism was compared.** Leads: USGS's flux measurements in Sonoma Creek and Second Napa Slough (Ganju et al. 2004, USGS), the tidal-prism tables of USGS Open-File Report 76-389, and the Tule Slough study in Petaluma Marsh.
- **CoNED's topobathymetry** (ref:usgs_coned_sfbay; 2 m, one 12.4 GB file) would give the flats' and creeks' beds that 3DEP flattens.
- **Uptake** by the marsh's plants (the bio-absorption layer) is the unit's next law: its water and what it holds are there for it.
