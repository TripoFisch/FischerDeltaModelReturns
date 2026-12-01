# Breach sites: islands' area against level (#157)

A what-if may breach an island's levee (regions/sf-bay-delta/islands.toml, #130). Each island needs its area against level, its floor and a DSM2 node for its breach. No public table of area against level was found for these islands. So it is read from the ground.

`hypsometry.py` does it for Sherman Island, Webb Tract and Bacon Island.

## How

- **The ground:** USGS 3DEP's bare earth (ref:usgs3dep_image), on cells of about 3.3 m (`fdmr_runner.ground_build.ground_grid`). Metres on NAVD88.
- **The network's water:** USGS NHD High Resolution's open water (ref:nhd), the pieces within 50 m of DWR's channel lines (ref:dwr2026dsm2grid; `fdmr_plugins.flooded.network_water`), as the flooded ground's blocks take it (tools/validation/flooded_ground/README.md).
- **The island:** the ground joined to seeds on its farmland below `top` m, without crossing that water (`fdmr_plugins.flooded.area_from_seed`). Its levees, above `top`, enclose it.
- **Its area against level:** its cells' heights, sorted, each cell's area from its latitude. Rows at the levels where the area reaches set shares of the whole, finer near the floor, and at 0 m and `top`. Under 40 rows (HYDRO takes 50, `fdmr_plugins.dsm2.breach`).
- **Its floor:** the 1st percentile of its ground. The lowest cells are drains and pits. The first row's area is not 0: it is the 1% below the floor.
- **Its node:** the DSM2 node nearest the breach point, among those on the island's bounding channel. The channel is checked two ways: the DSM2 channels joining at the node (DWR's grid, from the study's hydro.inp), and the names of NHD's flowlines beside it.

## Checks on each outline

- The area at `top`, and with any higher ground inside it, against the island's published acreage.
- The area at levels above `top`, 0.5 m apart, until it runs over a levee or off the grid.
- A picture of the area over the ground (PNG).

## Standing water

3DEP flattens standing water to its surface. An island's pond or flooded field reads its water's level, not its bed. The tool counts the ground flat to 2 mm over 3 by 3 cells, and lists the larger flat patches with their levels.

## Sources for the islands

- Breach points: DWR's historic levee breaks (ref:dwr_levee_breaks). Sherman Island 1969, on the San Joaquin side; Webb Tract 1980, by the San Joaquin and Old River. No island is named in the data: matched by position (ref:roos_floods for the years).
- Bacon Island: no break recorded on Middle River. The point is on its east levee, midway in latitude between the corners in SWRCB Decision 1643 (ref:swrcb2001d1643).
- Acreages: Sherman Island 10,000 acres (ref:dsc2023sherman). Webb Tract 5,498 acres (ref:dsc2025webb). Bacon Island about 5,625 acres (ref:sjlafco_rd2028).

## Run

    python hypsometry.py --grid SHAPEFILE_PREFIX --study HYDRO_INP --out DIR [--work DIR] [--only KEY ...]

It writes `islands_157.json` and a PNG per island into DIR.

## Results (1 December 2026)

On 3DEP's lidar as served on 1 December 2026. Levels m NAVD88.

| Island | Floor (1st percentile) | Mean ground | Acres below +1 m (published) | Acre-ft below 0 m | Node | Node from the breach |
|---|---|---|---|---|---|---|
| Sherman Island | -5.67 | -3.20 | 9,920 (10,000) | 104,466 | 461, San Joaquin | 286 m |
| Webb Tract | -5.93 | -4.41 | 5,353 (5,498) | 77,480 | 39, San Joaquin | 476 m |
| Bacon Island | -5.68 | -4.25 | 5,441 (5,625) | 75,890 | 125, Middle River | 217 m from the levee |

- **Outlines.** Each follows its levees on the pictures. None runs over a bank up to +4 m. At +4 m each is within 4% of its published acreage, which counts the levees.
- **Sherman Island's box** first stopped at 38.100 N. The island's north-east tip, between Threemile Slough and the Sacramento, ran off it. It now reaches 38.125 N.
- **A check on volume.** SWRCB Decision 1643 gives Webb Tract and Bacon Island, as reservoirs filled to +6 ft "msl", 106,900 to 131,000 and 110,570 to 129,000 acre-feet. Taking +6 ft as NGVD29 (+2.5 m NAVD88), the tables give about 122,000 and 121,000. The datum of "msl" there is not stated.
- **Standing water.** Bacon Island's ground is 15% flat: fields stood in water when the lidar was flown, at -5.07 m and -4.89 m mostly. Their beds lie lower by the water's depth, which is not known. At 0.3 m that is about 800 acre-feet, 1% of the volume below 0 m. Sherman Island's is 2.4% (its west end's ponds and wetlands), Webb Tract's 0.4%.
