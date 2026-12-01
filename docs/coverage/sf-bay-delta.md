# Water the model covers: sf-bay-delta

Built 2026-12-01 by `fdmr_runner.water_audit` from the published cycle 20261130T2115Z and OpenStreetMap
(ref:osm; © OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright)), in the box -122.970, 37.080, -121.014, 38.669 (west, south, east, north).
How each area is tested is in the module's docstring.

The box is set by the Bay's mesh, the Delta's network and the canals (`--extent-of bay,delta,canals`), so it also takes in reservoirs and ponds behind dams near the estuary, listed below like the rest.

**Rerun for 1.2 (1 Dec 2026)** on the published cycle 20261130T2115Z, after the rivers were drawn to their handoffs (#187): the Sacramento now ends at DSM2 node 330 and Cache Creek runs on to the Yolo Bypass. No part of the Sacramento or Cache Creek is listed as uncovered. Against the 29 Nov run below, covered open water is 213.8 km² (210.3), flats 7.9 km² (6.4) and marsh 51.2 km² (41.4). Most of the marsh difference is in Suisun Marsh and the Napa–Sonoma marshes, whose samples found 10–17% covered against 3–10%. The box's west edge follows the day's Bay mesh (-122.970 now, -123.043 then). The notes on the 2.0 mesh rebuild below are of the 29 Nov run.

**The 2.0 mesh rebuild (#106, #117, #47; 29 Nov 2026).** This report is of the Bay mesh rebuilt from NOAA's: out to NOAA's own ocean edge, every island in NOAA's mesh kept as a hole and three it floods cut out, and narrow water the coarsening lost kept on NOAA's own nodes. It was run on the published cycle 20261129T1615Z with the new mesh's geometry in place of the Bay's (the same mesh the runner builds from NOAA's file). Against the same cycle with the old mesh (run the same day, in the old mesh's smaller box, -122.770, 37.080, -121.014, 38.669):

- **Water areas no longer uncovered:** 27 areas, 11.8 km² that was uncovered: the tidal Petaluma (4.6 km² of river area), the South Bay's marsh channels and sloughs (Belmont Slough, the Alviso sloughs), Suisun Slough, Islais Creek Channel, the Santa Fe Channel and the flats of San Leandro Bay.
- **The sea inside the coastline:** in the old mesh, the Oakland Estuary (3.6 km²), the Tidal Canal and San Leandro Bay (2.6 km²) and the South Bay's sloughs (about 3.5 km² in four pieces) were sea no reach covered; none of them is now. What the new mesh leaves uncovered within the meshes' box is outside NOAA's own model: the coast north of Point Reyes and south of Pacifica, the Farallones, Drakes Estero, and Bolinas Lagoon (273.9 km² in all, of which 252.0 km² in those six pieces), and slivers along the Bay's shore.
- **Land inside the mesh** (27.4 km², 23.0 km² before): mostly tidal marsh that NOAA's own mesh wets and dries, which OpenStreetMap's coastline draws as land: Browns Island (4.4 km²), the Alviso marshes, the edge of San Pablo Bay's marsh at Sonoma Creek and Grizzly Bay's. It is NOAA's water, not the coarsening's.
- **Islands the mesh treats as water:** 33 before, 45 now, none of 3 ha or more: Alcatraz, Brooks, Ogilvie, Montezuma, Chain and Red Rock (as NOAA has it) are out of the water. The rest are rocks and islets under 3 ha that NOAA's mesh runs its water over too, more of them now that the ocean part reaches Point Reyes.
- **Marsh covered** fell from 45.9 to 41.4 km²: the old mesh's coarse triangles spread over the marsh edges, the new one follows NOAA's water. The marsh plain is not in NOAA's mesh; carrying it is #134.

Each area's coverage is from 60 random points, so totals move by a km² or two between runs.

| Kind | Areas | Mapped, km² | Covered by a reach, km² | Not covered, km² | Of which in areas under 5 ha |
|---|---|---|---|---|---|
| Open water | 11066 | 732.73 | 213.80 | 518.93 | 10298 areas, 50.81 km² |
| Intertidal flats | 134 | 14.74 | 7.88 | 6.86 | 107 areas, 0.50 km² |
| Marsh | 1130 | 399.59 | 51.16 | 348.43 | 834 areas, 3.87 km² |
| Salt ponds | 46 | 23.85 | 0.05 | 23.80 | 4 areas, 0.09 km² |

## Uncovered areas of 5 ha or more (881), largest uncovered first

Covered under half. Each links to OpenStreetMap.

| Kind | Name | Tag | Area, km² | Covered | Where (lon, lat) | OSM |
|---|---|---|---|---|---|---|
| Marsh |  | marsh | 107.40 | 10% | -121.9571, 38.1297 | [relation/8419387](https://www.openstreetmap.org/relation/8419387) |
| Open water | Lake Berryessa | reservoir | 71.09 | 0% | -122.23229, 38.59743 | [relation/304026](https://www.openstreetmap.org/relation/304026) |
| Marsh |  | marsh | 61.54 | 10% | -122.32413, 38.16131 | [relation/1618965](https://www.openstreetmap.org/relation/1618965) |
| Open water | San Luis Reservoir | reservoir | 51.58 | 0% | -121.12377, 37.06036 | [relation/409593](https://www.openstreetmap.org/relation/409593) |
| Marsh |  | marsh | 45.35 | 17% | -121.98728, 38.19133 | [way/121201342](https://www.openstreetmap.org/way/121201342) |
| Open water | Camanche Reservoir | reservoir | 29.36 | 0% | -120.96737, 38.22407 | [relation/4139523](https://www.openstreetmap.org/relation/4139523) |
| Marsh |  | marsh | 14.03 | 2% | -122.29187, 38.19116 | [relation/1618962](https://www.openstreetmap.org/relation/1618962) |
| Marsh |  | saltmarsh | 12.24 | 16% | -122.32523, 38.11656 | [way/205013641](https://www.openstreetmap.org/way/205013641) |
| Open water | O'Neill Forebay | reservoir | 8.52 | 0% | -121.0494, 37.08283 | [way/43926709](https://www.openstreetmap.org/way/43926709) |
| Marsh |  | marsh | 8.52 | 2% | -121.88757, 38.1145 | [way/121200759](https://www.openstreetmap.org/way/121200759) |
| Open water |  | river | 11.79 | 42% | -122.30129, 38.13943 | [way/4897390](https://www.openstreetmap.org/way/4897390) |
| Open water |  | water | 6.67 | 0% | -122.31745, 38.16994 | [way/34302119](https://www.openstreetmap.org/way/34302119) |
| Open water |  | river | 6.46 | 0% | -122.33035, 38.15816 | [relation/12520169](https://www.openstreetmap.org/relation/12520169) |
| Open water | Los Vaqueros Reservoir | reservoir | 6.44 | 0% | -121.73938, 37.82068 | [relation/106233](https://www.openstreetmap.org/relation/106233) |
| Open water | A5;A7;A8;A8S | salt_pond | 5.94 | 0% | -122.00488, 37.43433 | [relation/442866](https://www.openstreetmap.org/relation/442866) |
| Open water |  | water | 5.92 | 0% | -122.12058, 37.5806 | [relation/2702717](https://www.openstreetmap.org/relation/2702717) |
| Open water | Calaveras Reservoir | reservoir | 5.77 | 0% | -121.81742, 37.47274 | [relation/409605](https://www.openstreetmap.org/relation/409605) |
| Open water |  | saltmarsh | 5.63 | 0% | -122.11524, 37.58299 | [way/28329543](https://www.openstreetmap.org/way/28329543) |
| Marsh |  | marsh | 5.73 | 5% | -121.92724, 38.03719 | [relation/1685990](https://www.openstreetmap.org/relation/1685990) |
| Open water |  | water | 5.20 | 0% | -122.11068, 37.55709 | [relation/2696519](https://www.openstreetmap.org/relation/2696519) |
| Marsh |  | saltmarsh | 5.20 | 0% | -122.11242, 37.55699 | [way/23631248](https://www.openstreetmap.org/way/23631248) |
| Marsh |  | marsh | 5.25 | 2% | -122.0672, 38.04311 | [relation/8415960](https://www.openstreetmap.org/relation/8415960) |
| Open water | Anderson Reservoir | reservoir | 4.66 | 0% | -121.61833, 37.17055 | [way/50372718](https://www.openstreetmap.org/way/50372718) |
| Open water |  | water | 4.66 | 0% | -122.3045, 38.1375 | [way/43195214](https://www.openstreetmap.org/way/43195214) |
| Open water |  | water | 4.64 | 0% | -122.35055, 38.17908 | [way/43194979](https://www.openstreetmap.org/way/43194979) |
| Marsh |  | marsh | 4.61 | 0% | -122.04211, 38.0372 | [relation/8415961](https://www.openstreetmap.org/relation/8415961) |
| Marsh |  | saltmarsh | 4.08 | 2% | -122.21241, 37.534 | [way/1326469634](https://www.openstreetmap.org/way/1326469634) |
| Marsh |  | saltmarsh | 6.08 | 35% | -122.03714, 37.47375 | [relation/13797521](https://www.openstreetmap.org/relation/13797521) |
| Open water |  | water | 3.75 | 0% | -122.30564, 38.16052 | [way/43195055](https://www.openstreetmap.org/way/43195055) |
| Open water |  | water | 3.69 | 0% | -122.04071, 37.47876 | [way/154421846](https://www.openstreetmap.org/way/154421846) |
| Open water | A10;A11;A14 | pond | 3.60 | 0% | -122.00095, 37.44995 | [relation/17733293](https://www.openstreetmap.org/relation/17733293) |
| Marsh |  | saltmarsh | 3.80 | 7% | -122.08498, 37.51306 | [relation/13797492](https://www.openstreetmap.org/relation/13797492) |
| Open water | A18 | water | 3.39 | 0% | -121.95311, 37.45116 | [way/51736950](https://www.openstreetmap.org/way/51736950) |
| Open water | Upper San Leandro Reservoir | reservoir | 3.35 | 0% | -122.1148, 37.7828 | [relation/20574823](https://www.openstreetmap.org/relation/20574823) |
| Open water | Lake Hennessey | reservoir | 3.27 | 0% | -122.37128, 38.48988 | [relation/19776350](https://www.openstreetmap.org/relation/19776350) |
| Open water |  | water | 3.15 | 0% | -122.32804, 38.17639 | [way/43195015](https://www.openstreetmap.org/way/43195015) |
| Open water | Lake Del Valle | reservoir | 3.14 | 0% | -121.72478, 37.60103 | [way/43985997](https://www.openstreetmap.org/way/43985997) |
| Open water | Nicasio Reservoir | reservoir | 3.12 | 0% | -122.73718, 38.08232 | [relation/12284731](https://www.openstreetmap.org/relation/12284731) |
| Open water | San Pablo Reservoir | reservoir | 3.11 | 0% | -122.24275, 37.92716 | [way/618115099](https://www.openstreetmap.org/way/618115099) |
| Open water | San Antonio Reservoir | reservoir | 3.09 | 0% | -121.82882, 37.57991 | [way/114224331](https://www.openstreetmap.org/way/114224331) |
| Marsh |  | marsh | 3.40 | 10% | -121.91245, 38.05638 | [way/360463436](https://www.openstreetmap.org/way/360463436) |
| Open water | Pond 2 | water | 3.04 | 0% | -122.33215, 38.16263 | [way/43195330](https://www.openstreetmap.org/way/43195330) |
| Open water |  | saltmarsh | 2.98 | 0% | -122.09578, 37.53693 | [relation/2696520](https://www.openstreetmap.org/relation/2696520) |
| Marsh |  | marsh | 3.81 | 22% | -121.82375, 38.05159 | [relation/1240916](https://www.openstreetmap.org/relation/1240916) |
| Open water |  | saltmarsh | 2.91 | 0% | -122.09751, 37.51758 | [relation/13797495](https://www.openstreetmap.org/relation/13797495) |
| Marsh |  | marsh | 3.61 | 20% | -121.80763, 38.03329 | [way/82589950](https://www.openstreetmap.org/way/82589950) |
| Open water | Briones Reservoir | reservoir | 2.88 | 0% | -122.19643, 37.92385 | [way/619903443](https://www.openstreetmap.org/way/619903443) |
| Marsh |  | saltmarsh | 2.80 | 0% | -122.23443, 37.51225 | [way/138290755](https://www.openstreetmap.org/way/138290755) |
| Open water |  | water | 2.70 | 0% | -122.09693, 37.53734 | [way/200688927](https://www.openstreetmap.org/way/200688927) |
| Open water | Upper Crystal Springs Reservoir | reservoir | 2.50 | 0% | -122.3363, 37.49631 | [way/23782143](https://www.openstreetmap.org/way/23782143) |
| Marsh |  | saltmarsh | 2.49 | 2% | -122.53214, 38.14137 | [way/1109859976](https://www.openstreetmap.org/way/1109859976) |
| Open water | Lake Natoma | reservoir | 2.40 | 0% | -121.19691, 38.65499 | [relation/4618002](https://www.openstreetmap.org/relation/4618002) |
| Salt ponds |  | salt_pond | 2.28 | 0% | -122.03605, 37.5109 | [way/154428816](https://www.openstreetmap.org/way/154428816) |
| Open water | Lower Crystal Springs Reservoir | reservoir | 2.28 | 0% | -122.37187, 37.53173 | [way/815759758](https://www.openstreetmap.org/way/815759758) |
| Salt ponds | Salt Evaporators | salt_pond | 2.27 | 0% | -122.15958, 37.49013 | [relation/7352305](https://www.openstreetmap.org/relation/7352305) |
| Open water |  | water | 2.24 | 0% | -122.35693, 38.17412 | [relation/304029](https://www.openstreetmap.org/relation/304029) |
| Marsh | M3 | saltmarsh | 2.24 | 0% | -122.01671, 37.47453 | [way/23628498](https://www.openstreetmap.org/way/23628498) |
| Open water |  | saltmarsh | 2.22 | 0% | -122.10834, 37.5313 | [way/200688923](https://www.openstreetmap.org/way/200688923) |
| Open water | A3W | pond | 2.21 | 0% | -122.03919, 37.43471 | [way/51736700](https://www.openstreetmap.org/way/51736700) |
| Marsh | Palo Alto Flood Basin | saltmarsh | 2.20 | 0% | -122.10054, 37.44462 | [way/31536975](https://www.openstreetmap.org/way/31536975) |
| Marsh |  | marsh | 2.96 | 27% | -122.09677, 38.033 | [relation/6964847](https://www.openstreetmap.org/relation/6964847) |
| Open water |  | saltmarsh | 2.13 | 0% | -122.07615, 37.52436 | [way/154428798](https://www.openstreetmap.org/way/154428798) |
| Open water |  | water | 2.08 | 0% | -122.32328, 38.15142 | [way/43195362](https://www.openstreetmap.org/way/43195362) |
| Marsh | M4 | saltmarsh | 2.04 | 0% | -121.98606, 37.47365 | [way/154421839](https://www.openstreetmap.org/way/154421839) |
| Salt ponds | M13 | salt_pond | 2.04 | 0% | -122.06523, 37.51307 | [way/154428795](https://www.openstreetmap.org/way/154428795) |
| Open water |  | water | 2.03 | 0% | -122.3571, 38.15242 | [way/43195337](https://www.openstreetmap.org/way/43195337) |
| Open water |  | water | 2.00 | 0% | -122.10693, 37.52957 | [relation/2696518](https://www.openstreetmap.org/relation/2696518) |
| Open water | San Andreas Lake | reservoir | 1.95 | 0% | -122.42607, 37.59594 | [way/33449157](https://www.openstreetmap.org/way/33449157) |
| Open water |  | salt_pond | 2.04 | 5% | -121.92887, 38.08605 | [way/603209069](https://www.openstreetmap.org/way/603209069) |
| Intertidal flats |  | tidalflat | 1.90 | 0% | -122.50303, 38.05572 | [way/1196884823](https://www.openstreetmap.org/way/1196884823) |
| Marsh |  | marsh | 2.19 | 18% | -122.00273, 38.05175 | [relation/14483391](https://www.openstreetmap.org/relation/14483391) |
| Marsh | M6 | saltmarsh | 1.78 | 0% | -122.00419, 37.48489 | [way/23628496](https://www.openstreetmap.org/way/23628496) |
| Marsh |  | saltmarsh | 1.72 | 0% | -122.23345, 37.52517 | [way/138290749](https://www.openstreetmap.org/way/138290749) |
| Open water | Kent Lake | reservoir | 1.69 | 0% | -122.68642, 37.98277 | [way/28546460](https://www.openstreetmap.org/way/28546460) |
| Marsh | Wildcat Creek Marsh | marsh | 1.72 | 2% | -122.38639, 37.95919 | [way/123075484](https://www.openstreetmap.org/way/123075484) |
| Marsh | M5 | saltmarsh | 1.68 | 0% | -121.98826, 37.48006 | [way/154421842](https://www.openstreetmap.org/way/154421842) |
| Salt ponds | A23 | salt_pond | 1.67 | 0% | -121.96316, 37.47549 | [way/154421847](https://www.openstreetmap.org/way/154421847) |
| Marsh |  | saltmarsh | 1.71 | 3% | -122.21561, 37.51633 | [way/1326469633](https://www.openstreetmap.org/way/1326469633) |
| Salt ponds |  | salt_pond | 1.66 | 0% | -122.04914, 37.50312 | [way/154428809](https://www.openstreetmap.org/way/154428809) |
| Open water |  | water | 1.64 | 0% | -122.34991, 38.1465 | [way/43195375](https://www.openstreetmap.org/way/43195375) |
| Salt ponds | M7 | salt_pond | 1.67 | 2% | -122.01508, 37.49091 | [way/32829227](https://www.openstreetmap.org/way/32829227) |
| Open water | Coyote Reservoir | reservoir | 1.63 | 0% | -121.539, 37.09575 | [relation/409602](https://www.openstreetmap.org/relation/409602) |
| Open water | A2W | pond | 1.60 | 0% | -122.07481, 37.44244 | [relation/442857](https://www.openstreetmap.org/relation/442857) |
| Salt ponds | M8 | salt_pond | 1.59 | 0% | -122.02662, 37.49063 | [way/154428818](https://www.openstreetmap.org/way/154428818) |
| Marsh |  | saltmarsh | 1.56 | 0% | -122.22514, 37.72102 | [way/114224061](https://www.openstreetmap.org/way/114224061) |
| Open water |  | wastewater | 1.53 | 0% | -121.0985, 37.53143 | [way/80679033](https://www.openstreetmap.org/way/80679033) |
| Open water | Russian River | river | 1.50 | 0% | -123.04675, 38.46353 | [relation/17059703](https://www.openstreetmap.org/relation/17059703) |
| Open water | A9 | pond | 1.50 | 0% | -122.00987, 37.45859 | [way/51736827](https://www.openstreetmap.org/way/51736827) |
| Marsh |  | marsh | 1.47 | 0% | -122.29019, 38.26183 | [relation/14216021](https://www.openstreetmap.org/relation/14216021) |
| Marsh |  | saltmarsh | 1.46 | 0% | -122.09667, 37.57459 | [way/28329536](https://www.openstreetmap.org/way/28329536) |
| Marsh |  | saltmarsh | 1.42 | 0% | -121.96882, 37.43618 | [relation/7356543](https://www.openstreetmap.org/relation/7356543) |
| Marsh |  | marsh | 1.41 | 0% | -121.97052, 38.04367 | [relation/7085715](https://www.openstreetmap.org/relation/7085715) |
| Open water | Lake Curry | reservoir | 1.40 | 0% | -122.12934, 38.36379 | [way/43202465](https://www.openstreetmap.org/way/43202465) |
| Marsh | Oro Loma Marsh | saltmarsh | 1.39 | 0% | -122.1498, 37.66098 | [way/27284790](https://www.openstreetmap.org/way/27284790) |
| Marsh |  | saltmarsh | 1.38 | 2% | -122.50241, 38.02283 | [way/1018256965](https://www.openstreetmap.org/way/1018256965) |
| Open water |  | water | 1.34 | 0% | -122.39036, 38.15572 | [way/43195351](https://www.openstreetmap.org/way/43195351) |
| Open water | Arroyo Sausal Reservoir | reservoir | 1.32 | 0% | -122.77175, 38.14774 | [way/35353633](https://www.openstreetmap.org/way/35353633) |
| Marsh |  | marsh | 1.32 | 0% | -121.44397, 38.27296 | [way/1061189500](https://www.openstreetmap.org/way/1061189500) |
| Open water | A2E | pond | 1.25 | 0% | -122.05632, 37.43849 | [way/51736707](https://www.openstreetmap.org/way/51736707) |
| Open water |  | water | 1.24 | 0% | -122.33789, 38.1969 | [way/43194991](https://www.openstreetmap.org/way/43194991) |
| Open water |  | water | 1.21 | 0% | -122.34224, 38.20297 | [way/43195157](https://www.openstreetmap.org/way/43195157) |
| Open water |  | water | 1.19 | 0% | -122.12796, 37.58898 | [way/28329539](https://www.openstreetmap.org/way/28329539) |
| Open water |  | wetland | 1.19 | 0% | -122.50256, 38.05633 | [relation/13633629](https://www.openstreetmap.org/relation/13633629) |
| Open water | Sunnyvale WPCP West Pond | water | 1.17 | 0% | -122.02365, 37.42759 | [way/51736780](https://www.openstreetmap.org/way/51736780) |
| Open water | Lake Merced | lake | 1.16 | 0% | -122.49385, 37.72054 | [relation/16308125](https://www.openstreetmap.org/relation/16308125) |
| Open water |  | water | 1.15 | 0% | -121.86402, 38.07938 | [way/121201321](https://www.openstreetmap.org/way/121201321) |
| Open water |  | river | 1.20 | 5% | -122.2998, 38.23422 | [relation/14213695](https://www.openstreetmap.org/relation/14213695) |
| Open water |  | river | 1.12 | 0% | -122.96851, 38.48224 | [relation/19151177](https://www.openstreetmap.org/relation/19151177) |
| Marsh | A19 | saltmarsh | 1.12 | 0% | -121.95845, 37.46741 | [way/51736944](https://www.openstreetmap.org/way/51736944) |
| Open water | A1 | pond | 1.11 | 0% | -122.08699, 37.44141 | [relation/442860](https://www.openstreetmap.org/relation/442860) |
| Marsh |  | marsh | 1.20 | 8% | -121.70394, 38.00746 | [way/669427567](https://www.openstreetmap.org/way/669427567) |
| Salt ponds | A22 | salt_pond | 1.07 | 0% | -121.96049, 37.48341 | [way/803023626](https://www.openstreetmap.org/way/803023626) |
| Marsh |  | saltmarsh | 1.08 | 2% | -122.49697, 38.0433 | [way/1018256970](https://www.openstreetmap.org/way/1018256970) |
| Open water | A4 | saltmarsh | 1.05 | 0% | -122.00704, 37.42297 | [way/51736750](https://www.openstreetmap.org/way/51736750) |
| Open water | Lake Chabot | reservoir | 1.04 | 0% | -122.10926, 37.7271 | [relation/3209503](https://www.openstreetmap.org/relation/3209503) |
| Open water | Lexington Reservoir | reservoir | 1.04 | 0% | -121.98908, 37.19042 | [relation/409595](https://www.openstreetmap.org/relation/409595) |
| Open water |  | river | 1.04 | 0% | -122.41163, 38.18591 | [way/34861467](https://www.openstreetmap.org/way/34861467) |
| Open water | Uvas Reservoir | reservoir | 1.04 | 0% | -121.70168, 37.0738 | [relation/409591](https://www.openstreetmap.org/relation/409591) |
| Open water | Chesbro Reservoir | reservoir | 0.98 | 0% | -121.70907, 37.12169 | [way/50372639](https://www.openstreetmap.org/way/50372639) |
| Open water | Lake I | water | 0.97 | 0% | -121.85531, 37.68675 | [way/23999316](https://www.openstreetmap.org/way/23999316) |
| Marsh | Rush Creek Marsh Wildlife Area | saltmarsh | 0.97 | 0% | -122.55997, 38.1254 | [way/517100683](https://www.openstreetmap.org/way/517100683) |
| Open water | A16 | water | 0.96 | 0% | -121.96983, 37.44512 | [relation/442864](https://www.openstreetmap.org/relation/442864) |
| Open water | Alpine Lake | reservoir | 0.95 | 0% | -122.62892, 37.94738 | [way/25448520](https://www.openstreetmap.org/way/25448520) |
| Open water | Foster City Lagoon | lagoon | 0.94 | 0% | -122.26659, 37.55312 | [relation/1860958](https://www.openstreetmap.org/relation/1860958) |
| Marsh |  | marsh | 1.07 | 12% | -121.91069, 38.15034 | [way/121200870](https://www.openstreetmap.org/way/121200870) |
| Open water | North Stone Lake | lake | 0.93 | 0% | -121.49386, 38.39147 | [relation/19987387](https://www.openstreetmap.org/relation/19987387) |
| Marsh |  | saltmarsh | 0.95 | 2% | -122.49223, 38.01151 | [relation/39025](https://www.openstreetmap.org/relation/39025) |
| Intertidal flats |  | tidalflat | 0.92 | 0% | -122.94849, 38.31286 | [relation/8843337](https://www.openstreetmap.org/relation/8843337) |
| Salt ponds | M26 | salt_pond | 0.91 | 0% | -122.03713, 37.49719 | [way/154428805](https://www.openstreetmap.org/way/154428805) |
| Open water | Estero Americano | estuary | 0.91 | 0% | -122.98047, 38.30867 | [relation/8843336](https://www.openstreetmap.org/relation/8843336) |
| Salt ponds | M12 | salt_pond | 0.89 | 0% | -122.0677, 37.50514 | [way/154428812](https://www.openstreetmap.org/way/154428812) |
| Open water | Russian River | river | 0.88 | 0% | -122.81957, 38.6226 | [relation/10271085](https://www.openstreetmap.org/relation/10271085) |
| Intertidal flats | Crittenden Marsh | tidalflat | 0.86 | 0% | -122.06109, 37.43113 | [relation/16245178](https://www.openstreetmap.org/relation/16245178) |
| Marsh |  | saltmarsh | 0.90 | 5% | -122.44288, 38.12743 | [way/1109884333](https://www.openstreetmap.org/way/1109884333) |
| Open water | Stafford Lake | lake | 0.84 | 0% | -122.64332, 38.11399 | [relation/157145](https://www.openstreetmap.org/relation/157145) |
| Marsh | Deer Island Basin | marsh | 0.84 | 0% | -122.54644, 38.09904 | [way/355758509](https://www.openstreetmap.org/way/355758509) |
| Open water |  | saltmarsh | 0.84 | 0% | -122.14395, 37.61439 | [way/4897992](https://www.openstreetmap.org/way/4897992) |
| Marsh |  | saltmarsh | 0.82 | 0% | -122.44281, 38.12138 | [way/1109884330](https://www.openstreetmap.org/way/1109884330) |
| Open water | Seal Slough | river | 0.81 | 0% | -122.28458, 37.55426 | [relation/2105886](https://www.openstreetmap.org/relation/2105886) |
| Marsh |  | marsh | 1.20 | 33% | -122.10965, 38.07644 | [way/110608833](https://www.openstreetmap.org/way/110608833) |
| Open water | Russian River | river | 0.80 | 0% | -122.86654, 38.53916 | [relation/6486857](https://www.openstreetmap.org/relation/6486857) |
| Open water | Mallard Reservoir | reservoir | 0.80 | 0% | -122.04018, 38.01804 | [way/35763832](https://www.openstreetmap.org/way/35763832) |
| Open water |  | water | 0.78 | 0% | -122.29543, 38.18986 | [way/43195048](https://www.openstreetmap.org/way/43195048) |
| Open water |  | wastewater | 0.77 | 0% | -121.09192, 37.53734 | [way/1363680127](https://www.openstreetmap.org/way/1363680127) |
| Open water | Loch Lomond Reservoir | reservoir | 0.77 | 0% | -122.06544, 37.11348 | [relation/15067940](https://www.openstreetmap.org/relation/15067940) |
| Open water | Cope Lake | water | 0.75 | 0% | -121.84116, 37.68223 | [way/23999304](https://www.openstreetmap.org/way/23999304) |
| Open water |  | basin | 0.74 | 0% | -121.33648, 37.93199 | [way/25267694](https://www.openstreetmap.org/way/25267694) |
| Open water | Abbotts Lagoon | lagoon | 0.74 | 0% | -122.95016, 38.11634 | [relation/2900805](https://www.openstreetmap.org/relation/2900805) |
| Marsh | Lynwood Stormwater Basin | marsh | 0.72 | 0% | -122.54308, 38.08802 | [way/1173176260](https://www.openstreetmap.org/way/1173176260) |
| Salt ponds |  | salt_pond | 0.72 | 0% | -122.2053, 37.50446 | [way/1180377756](https://www.openstreetmap.org/way/1180377756) |
| Marsh |  | marsh | 0.94 | 25% | -122.03541, 38.07246 | [relation/9240885](https://www.openstreetmap.org/relation/9240885) |
| Open water | Calero Reservoir | reservoir | 0.71 | 0% | -121.78241, 37.18255 | [relation/409601](https://www.openstreetmap.org/relation/409601) |
| Open water |  | river | 0.69 | 0% | -122.28307, 38.29109 | [way/127587348](https://www.openstreetmap.org/way/127587348) |
| Marsh |  | marsh | 0.74 | 7% | -121.81776, 38.02751 | [way/82588656](https://www.openstreetmap.org/way/82588656) |
| Salt ponds |  | salt_pond | 0.67 | 0% | -122.18495, 37.49101 | [way/1180377769](https://www.openstreetmap.org/way/1180377769) |
| Open water | AB2 | pond | 0.67 | 0% | -122.04842, 37.43926 | [relation/442855](https://www.openstreetmap.org/relation/442855) |
| Open water | Bel Marin Keys Lagoon | reservoir | 0.66 | 0% | -122.51345, 38.0797 | [relation/5876041](https://www.openstreetmap.org/relation/5876041) |
| Open water | A3N | pond | 0.67 | 2% | -122.03911, 37.44757 | [way/51736799](https://www.openstreetmap.org/way/51736799) |
| Open water |  | lake | 0.66 | 0% | -121.05796, 38.46619 | [way/25435161](https://www.openstreetmap.org/way/25435161) |
| Open water | Rancho Seco Lake | lake | 0.62 | 0% | -121.09522, 38.33737 | [way/32685221](https://www.openstreetmap.org/way/32685221) |
| Marsh |  | marsh | 0.61 | 0% | -122.10047, 38.02305 | [relation/8184697](https://www.openstreetmap.org/relation/8184697) |
| Open water |  | reservoir | 0.62 | 2% | -121.3508, 37.93729 | [way/82589998](https://www.openstreetmap.org/way/82589998) |
| Open water |  | pond | 0.61 | 0% | -122.05978, 37.44351 | [relation/11790068](https://www.openstreetmap.org/relation/11790068) |
| Marsh | San Pablo Creek Marsh | saltmarsh | 0.69 | 12% | -122.37628, 37.97408 | [way/669442930](https://www.openstreetmap.org/way/669442930) |
| Open water |  | water | 0.61 | 0% | -121.62922, 38.01543 | [way/236866991](https://www.openstreetmap.org/way/236866991) |
| Open water |  | river | 0.60 | 0% | -121.36673, 38.00271 | [relation/1968287](https://www.openstreetmap.org/relation/1968287) |
| Marsh |  | marsh | 0.84 | 28% | -122.0075, 38.08248 | [way/664728603](https://www.openstreetmap.org/way/664728603) |
| Open water |  | water | 0.59 | 0% | -122.09065, 37.56947 | [relation/50910](https://www.openstreetmap.org/relation/50910) |
| Marsh | A21 | saltmarsh | 0.59 | 0% | -121.9793, 37.46511 | [way/51736943](https://www.openstreetmap.org/way/51736943) |
| Open water | Loch Lomond | reservoir | 0.58 | 0% | -122.06495, 37.11502 | [way/29042501](https://www.openstreetmap.org/way/29042501) |
| Open water | Coyote Creek Lagoon | water | 0.57 | 0% | -121.94571, 37.47136 | [way/28694631](https://www.openstreetmap.org/way/28694631) |
| Open water | Lake Merritt | lagoon | 0.57 | 0% | -122.25683, 37.80438 | [relation/34513](https://www.openstreetmap.org/relation/34513) |
| Open water | Pond SF2 | pond | 0.56 | 0% | -122.13098, 37.49209 | [relation/7526976](https://www.openstreetmap.org/relation/7526976) |
| Marsh |  | marsh | 0.55 | 0% | -121.6727, 38.00163 | [way/1445742903](https://www.openstreetmap.org/way/1445742903) |
| Open water | Laguna Lake | lake | 0.55 | 0% | -122.74904, 38.21334 | [way/35354278](https://www.openstreetmap.org/way/35354278) |
| Open water | Stockton Diverting Canal | canal | 0.54 | 0% | -121.24868, 37.98111 | [way/372260295](https://www.openstreetmap.org/way/372260295) |
| Open water | Bon Tempe Lake | lake | 0.54 | 0% | -122.60582, 37.9539 | [way/28483005](https://www.openstreetmap.org/way/28483005) |
| Open water | Stone Lake | lake | 0.53 | 0% | -121.50107, 38.42217 | [relation/19981088](https://www.openstreetmap.org/relation/19981088) |
| Salt ponds |  | salt_pond | 0.54 | 2% | -122.18378, 37.50064 | [way/1180377771](https://www.openstreetmap.org/way/1180377771) |
| Open water | A17 | water | 0.53 | 0% | -121.97063, 37.4559 | [relation/7354069](https://www.openstreetmap.org/relation/7354069) |
| Marsh |  | saltmarsh | 0.52 | 0% | -122.51178, 38.02417 | [way/1018256961](https://www.openstreetmap.org/way/1018256961) |
| Open water | Brisbane Lagoon | lagoon | 0.52 | 0% | -122.3932, 37.68442 | [relation/17673316](https://www.openstreetmap.org/relation/17673316) |
| Marsh | Tolay Lake | marsh | 0.50 | 0% | -122.51961, 38.20851 | [way/506574873](https://www.openstreetmap.org/way/506574873) |
| Open water | Weeks Lake | reservoir | 0.50 | 0% | -122.40739, 38.65208 | [way/43195904](https://www.openstreetmap.org/way/43195904) |
| Marsh |  | marsh | 0.58 | 15% | -122.01958, 38.08135 | [way/664728611](https://www.openstreetmap.org/way/664728611) |
| Open water |  | basin | 0.50 | 0% | -121.35285, 37.93024 | [way/25267828](https://www.openstreetmap.org/way/25267828) |
| Open water | Mosher Slough | river | 0.49 | 0% | -121.38818, 38.04099 | [relation/1968288](https://www.openstreetmap.org/relation/1968288) |
| Open water |  | basin | 0.49 | 0% | -121.34478, 37.93103 | [way/25267788](https://www.openstreetmap.org/way/25267788) |
| Marsh |  | marsh | 0.56 | 12% | -121.73929, 38.01586 | [way/123074800](https://www.openstreetmap.org/way/123074800) |
| Marsh |  | marsh | 0.48 | 0% | -121.21855, 37.65493 | [relation/19287716](https://www.openstreetmap.org/relation/19287716) |
| Open water |  | water | 0.48 | 0% | -121.02676, 38.06523 | [relation/1250869](https://www.openstreetmap.org/relation/1250869) |
| Marsh |  | marsh | 0.46 | 0% | -122.29676, 38.25114 | [relation/14216061](https://www.openstreetmap.org/relation/14216061) |
| Marsh | Hayward Marsh | saltmarsh | 0.46 | 0% | -122.14184, 37.62899 | [way/27284832](https://www.openstreetmap.org/way/27284832) |
| Open water |  | wastewater | 0.46 | 0% | -121.07716, 37.52797 | [way/80679640](https://www.openstreetmap.org/way/80679640) |
| Marsh |  | marsh | 0.47 | 3% | -121.68306, 38.00481 | [way/1445742893](https://www.openstreetmap.org/way/1445742893) |
| Open water |  | lake | 0.46 | 0% | -121.08181, 38.51992 | [way/147946905](https://www.openstreetmap.org/way/147946905) |
| Intertidal flats |  | tidalflat | 0.46 | 0% | -122.29626, 38.25119 | [way/1066538010](https://www.openstreetmap.org/way/1066538010) |
| Marsh | Cogswell Marsh | saltmarsh | 0.45 | 0% | -122.14643, 37.63465 | [way/28458950](https://www.openstreetmap.org/way/28458950) |
| Open water |  | wastewater | 0.45 | 0% | -121.08224, 37.52923 | [way/80678665](https://www.openstreetmap.org/way/80678665) |
| Open water |  | reservoir | 0.45 | 0% | -122.28293, 38.2294 | [way/43194937](https://www.openstreetmap.org/way/43194937) |
| Open water |  | wastewater | 0.45 | 0% | -121.08211, 37.5285 | [relation/1210878](https://www.openstreetmap.org/relation/1210878) |
| Marsh |  | saltmarsh | 0.45 | 0% | -122.13789, 37.61666 | [way/190828788](https://www.openstreetmap.org/way/190828788) |
| Open water | Bel Marin Keys Lagoon | reservoir | 0.45 | 0% | -122.51864, 38.0846 | [relation/2002104](https://www.openstreetmap.org/relation/2002104) |
| Marsh |  | marsh | 0.52 | 13% | -121.83431, 38.02186 | [relation/1240926](https://www.openstreetmap.org/relation/1240926) |
| Open water | White Slough | shallow | 0.45 | 0% | -122.26146, 38.12795 | [relation/19981388](https://www.openstreetmap.org/relation/19981388) |
| Open water | Oakwood Lake | reservoir | 0.44 | 0% | -121.29187, 37.77729 | [way/82588827](https://www.openstreetmap.org/way/82588827) |
| Marsh |  | marsh | 0.70 | 37% | -122.0331, 38.08946 | [way/664728612](https://www.openstreetmap.org/way/664728612) |
| Open water |  | wastewater | 0.44 | 0% | -121.0868, 37.5282 | [way/80679358](https://www.openstreetmap.org/way/80679358) |
| Open water |  | water | 0.43 | 0% | -122.08468, 38.03845 | [way/24271777](https://www.openstreetmap.org/way/24271777) |
| Open water | Horseshoe Lake | lake | 0.43 | 0% | -122.00221, 37.57479 | [way/156135383](https://www.openstreetmap.org/way/156135383) |
| Open water | Bethany Reservoir | reservoir | 0.81 | 47% | -121.61215, 37.78 | [way/36343773](https://www.openstreetmap.org/way/36343773) |
| Open water |  | water | 0.42 | 0% | -122.30385, 38.20374 | [way/43195155](https://www.openstreetmap.org/way/43195155) |
| Open water |  | water | 0.42 | 0% | -122.28928, 38.19268 | [way/43195047](https://www.openstreetmap.org/way/43195047) |
| Open water |  | water | 0.42 | 0% | -122.31857, 38.20028 | [relation/304028](https://www.openstreetmap.org/relation/304028) |
| Open water | Volanti Slough | river | 0.41 | 0% | -122.0333, 38.1811 | [way/4896958](https://www.openstreetmap.org/way/4896958) |
| Marsh |  | saltmarsh | 0.40 | 0% | -122.48747, 38.09042 | [way/1109874338](https://www.openstreetmap.org/way/1109874338) |
| Open water | Charleston Slough | water | 0.40 | 0% | -122.09318, 37.44134 | [relation/442859](https://www.openstreetmap.org/relation/442859) |
| Open water |  | canal | 0.64 | 38% | -121.55393, 38.56422 | [relation/19919628](https://www.openstreetmap.org/relation/19919628) |
| Marsh |  | saltmarsh | 0.40 | 0% | -122.13099, 37.61948 | [way/190828787](https://www.openstreetmap.org/way/190828787) |
| Open water |  | river | 0.40 | 0% | -121.94909, 38.15378 | [way/36163772](https://www.openstreetmap.org/way/36163772) |
| Marsh |  | saltmarsh | 0.42 | 5% | -122.49109, 38.09876 | [way/1109874336](https://www.openstreetmap.org/way/1109874336) |
| Marsh |  | saltmarsh | 0.39 | 0% | -122.68817, 37.91949 | [way/908930636](https://www.openstreetmap.org/way/908930636) |
| Marsh |  | marsh | 0.46 | 15% | -122.1281, 38.02799 | [way/123075176](https://www.openstreetmap.org/way/123075176) |
| Open water | Lake Herman | lake | 0.39 | 0% | -122.15504, 38.09477 | [way/35469679](https://www.openstreetmap.org/way/35469679) |
| Open water | Pilarcitos Lake | lake | 0.39 | 0% | -122.4276, 37.55247 | [way/25775690](https://www.openstreetmap.org/way/25775690) |
| Marsh | Hoffman Marsh | saltmarsh | 0.38 | 0% | -122.32078, 37.90587 | [way/546896631](https://www.openstreetmap.org/way/546896631) |
| Marsh |  | marsh | 0.42 | 10% | -121.56447, 37.94811 | [way/4908854](https://www.openstreetmap.org/way/4908854) |
| Open water | Sunnyvale WPCP East Pond | water | 0.38 | 0% | -122.0133, 37.42934 | [way/51736765](https://www.openstreetmap.org/way/51736765) |
| Open water | South Stone Lake | lake | 0.38 | 0% | -121.49886, 38.34274 | [way/33678447](https://www.openstreetmap.org/way/33678447) |
| Open water | Shadow Cliffs Lake | water | 0.38 | 0% | -121.83569, 37.66969 | [way/43986029](https://www.openstreetmap.org/way/43986029) |
| Open water | Lafayette Reservoir | reservoir | 0.38 | 0% | -122.14204, 37.88158 | [way/27877916](https://www.openstreetmap.org/way/27877916) |
| Open water | Lake Madigan | reservoir | 0.38 | 0% | -122.19459, 38.31047 | [way/43202469](https://www.openstreetmap.org/way/43202469) |
| Open water |  | reservoir | 0.37 | 0% | -122.82786, 38.44712 | [way/115915960](https://www.openstreetmap.org/way/115915960) |
| Marsh |  | marsh | 0.37 | 0% | -122.05131, 38.22957 | [way/1254191116](https://www.openstreetmap.org/way/1254191116) |
| Open water |  | water | 0.37 | 0% | -121.32762, 38.34121 | [way/147944869](https://www.openstreetmap.org/way/147944869) |
| Salt ponds |  | salt_pond | 0.37 | 0% | -122.18508, 37.49594 | [way/1180377770](https://www.openstreetmap.org/way/1180377770) |
| Open water |  | river | 0.60 | 39% | -122.02437, 37.43722 | [way/51960839](https://www.openstreetmap.org/way/51960839) |
| Salt ponds |  | salt_pond | 0.36 | 0% | -122.13808, 37.48652 | [way/1046300670](https://www.openstreetmap.org/way/1046300670) |
| Open water |  | pond | 0.36 | 0% | -122.85192, 38.543 | [way/253130255](https://www.openstreetmap.org/way/253130255) |
| Marsh |  | marsh | 0.37 | 2% | -122.24772, 37.54601 | [way/935174515](https://www.openstreetmap.org/way/935174515) |
| Open water |  | reservoir | 0.36 | 0% | -122.28809, 38.22608 | [way/43194920](https://www.openstreetmap.org/way/43194920) |
| Open water |  | lake | 0.36 | 0% | -122.01293, 38.32886 | [relation/147395](https://www.openstreetmap.org/relation/147395) |
| Open water |  | river | 0.35 | 0% | -121.02288, 38.04581 | [relation/1250854](https://www.openstreetmap.org/relation/1250854) |
| Marsh |  | marsh | 0.39 | 10% | -122.01134, 38.078 | [way/664728610](https://www.openstreetmap.org/way/664728610) |
| Marsh |  | marsh | 0.36 | 5% | -121.53884, 38.06043 | [way/82588850](https://www.openstreetmap.org/way/82588850) |
| Open water |  | reservoir | 0.34 | 0% | -122.29548, 38.2255 | [way/43194932](https://www.openstreetmap.org/way/43194932) |
| Marsh |  | marsh | 0.44 | 22% | -121.77617, 38.0335 | [relation/20006128](https://www.openstreetmap.org/relation/20006128) |
| Open water |  | basin | 0.34 | 0% | -121.41418, 38.10218 | [way/218170585](https://www.openstreetmap.org/way/218170585) |
| Open water | Stevens Creek Reservoir | reservoir | 0.34 | 0% | -122.07867, 37.29365 | [relation/409604](https://www.openstreetmap.org/relation/409604) |
| Salt ponds |  | salt_pond | 0.34 | 0% | -122.2005, 37.49352 | [way/1180377766](https://www.openstreetmap.org/way/1180377766) |
| Open water | Redwood Shores Lagoon | pond | 0.34 | 0% | -122.25567, 37.52953 | [relation/1838347](https://www.openstreetmap.org/relation/1838347) |
| Open water |  | water | 0.34 | 0% | -122.29283, 38.20912 | [way/43195133](https://www.openstreetmap.org/way/43195133) |
| Marsh |  | marsh | 0.34 | 0% | -121.9919, 37.41415 | [way/28640930](https://www.openstreetmap.org/way/28640930) |
| Marsh | Knapp Tract | saltmarsh | 0.34 | 0% | -122.02793, 37.45366 | [relation/442862](https://www.openstreetmap.org/relation/442862) |
| Open water | Redwood Shores Lagoon | pond | 0.34 | 0% | -122.24172, 37.54125 | [relation/1838348](https://www.openstreetmap.org/relation/1838348) |
| Marsh |  | marsh | 0.34 | 0% | -122.10268, 38.12009 | [way/1286888605](https://www.openstreetmap.org/way/1286888605) |
| Open water | Rector Reservoir | reservoir | 0.33 | 0% | -122.3394, 38.44186 | [way/43194191](https://www.openstreetmap.org/way/43194191) |
| Open water |  | water | 0.33 | 0% | -122.37013, 38.61321 | [way/43202556](https://www.openstreetmap.org/way/43202556) |
| Open water | Lake Elizabeth | reservoir | 0.33 | 0% | -121.9611, 37.5487 | [relation/11092109](https://www.openstreetmap.org/relation/11092109) |
| Open water |  | water | 0.33 | 0% | -122.30092, 38.20969 | [way/43195134](https://www.openstreetmap.org/way/43195134) |
| Marsh |  | marsh | 0.33 | 0% | -121.53593, 37.70241 | [way/1047001904](https://www.openstreetmap.org/way/1047001904) |
| Marsh |  | saltmarsh | 0.33 | 0% | -122.49076, 38.06379 | [way/1196882887](https://www.openstreetmap.org/way/1196882887) |
| Salt ponds |  | salt_pond | 0.33 | 0% | -122.19637, 37.49303 | [way/1180377767](https://www.openstreetmap.org/way/1180377767) |
| Open water | Ogier Ponds | water | 0.33 | 0% | -121.68967, 37.17995 | [relation/409594](https://www.openstreetmap.org/relation/409594) |
| Open water | Al McNabney Marsh | water | 0.32 | 0% | -122.09875, 38.02244 | [way/465280792](https://www.openstreetmap.org/way/465280792) |
| Salt ponds | M27 | salt_pond | 0.32 | 0% | -122.01993, 37.5044 | [way/154428813](https://www.openstreetmap.org/way/154428813) |
| Marsh |  | marsh | 0.33 | 2% | -121.67443, 38.00851 | [way/1445746233](https://www.openstreetmap.org/way/1445746233) |
| Open water | Lago Los Osos | water | 0.32 | 0% | -121.99746, 37.56931 | [relation/4430075](https://www.openstreetmap.org/relation/4430075) |
| Open water |  | water | 0.31 | 0% | -121.31469, 37.7762 | [way/23980858](https://www.openstreetmap.org/way/23980858) |
| Open water |  | water | 0.31 | 0% | -121.30874, 37.77822 | [way/23980861](https://www.openstreetmap.org/way/23980861) |
| Open water |  | saltmarsh | 0.31 | 0% | -122.10062, 37.57952 | [way/28329531](https://www.openstreetmap.org/way/28329531) |
| Open water | Bell Canyon Reservoir | reservoir | 0.31 | 0% | -122.4847, 38.55882 | [way/43193469](https://www.openstreetmap.org/way/43193469) |
| Open water |  | pond | 0.30 | 0% | -122.85741, 38.57112 | [way/238067243](https://www.openstreetmap.org/way/238067243) |
| Marsh |  | marsh | 0.36 | 17% | -121.44941, 38.00776 | [way/82588700](https://www.openstreetmap.org/way/82588700) |
| Marsh |  | marsh | 0.39 | 23% | -121.48581, 38.0306 | [relation/1240907](https://www.openstreetmap.org/relation/1240907) |
| Salt ponds |  | salt_pond | 0.30 | 0% | -122.19236, 37.49416 | [way/1180377768](https://www.openstreetmap.org/way/1180377768) |
| Open water |  | water | 0.30 | 0% | -122.28901, 38.18316 | [way/43195063](https://www.openstreetmap.org/way/43195063) |
| Open water | Lake Elsman | water | 0.29 | 0% | -121.92442, 37.12898 | [way/50372578](https://www.openstreetmap.org/way/50372578) |
| Open water |  | water | 0.33 | 12% | -122.01542, 38.49144 | [relation/6027449](https://www.openstreetmap.org/relation/6027449) |
| Open water |  | reservoir | 0.29 | 0% | -121.94872, 38.04009 | [way/35971450](https://www.openstreetmap.org/way/35971450) |
| Open water | Corte Madera Creek | river | 0.38 | 24% | -122.52702, 37.94337 | [relation/7508217](https://www.openstreetmap.org/relation/7508217) |
| Open water |  | lake | 0.29 | 0% | -121.31676, 38.52948 | [way/972496409](https://www.openstreetmap.org/way/972496409) |
| Marsh |  | saltmarsh | 0.28 | 0% | -122.46072, 38.119 | [way/1109884336](https://www.openstreetmap.org/way/1109884336) |
| Marsh |  | marsh | 0.28 | 0% | -122.03228, 38.23202 | [way/121200635](https://www.openstreetmap.org/way/121200635) |
| Open water |  | water | 0.28 | 0% | -121.81979, 37.68005 | [way/23999374](https://www.openstreetmap.org/way/23999374) |
| Open water | Contra Loma Reservoir | reservoir | 0.28 | 0% | -121.82553, 37.97439 | [way/35837042](https://www.openstreetmap.org/way/35837042) |
| Marsh | Triangle Marsh | saltmarsh | 0.32 | 12% | -121.97835, 37.45755 | [way/51736958](https://www.openstreetmap.org/way/51736958) |
| Marsh | A20 | saltmarsh | 0.28 | 0% | -121.97074, 37.46478 | [way/51736942](https://www.openstreetmap.org/way/51736942) |
| Open water | Valley Glen Drainage Pond | basin | 0.28 | 0% | -121.83463, 38.4281 | [relation/10116039](https://www.openstreetmap.org/relation/10116039) |
| Open water |  | river | 0.28 | 0% | -122.55884, 38.16886 | [way/4896904](https://www.openstreetmap.org/way/4896904) |
| Open water |  | water | 0.28 | 2% | -121.11194, 38.1947 | [way/26967151](https://www.openstreetmap.org/way/26967151) |
| Open water |  | water | 0.27 | 0% | -121.28815, 37.78068 | [way/25056620](https://www.openstreetmap.org/way/25056620) |
| Marsh |  | marsh | 0.36 | 25% | -121.78517, 38.02272 | [relation/12405020](https://www.openstreetmap.org/relation/12405020) |
| Marsh |  | saltmarsh | 0.27 | 0% | -122.48958, 38.11437 | [way/1109883174](https://www.openstreetmap.org/way/1109883174) |
| Open water |  | stream | 0.27 | 0% | -122.83622, 38.44091 | [way/1463731411](https://www.openstreetmap.org/way/1463731411) |
| Marsh |  | marsh | 0.27 | 0% | -121.68781, 38.00056 | [way/1445742899](https://www.openstreetmap.org/way/1445742899) |
| Open water |  | water | 0.27 | 0% | -122.30577, 38.22309 | [relation/304027](https://www.openstreetmap.org/relation/304027) |
| Open water |  | water | 0.27 | 0% | -122.28528, 38.18459 | [way/43195064](https://www.openstreetmap.org/way/43195064) |
| Open water | Belvedere Lagoon | water | 0.27 | 0% | -122.46733, 37.87833 | [relation/3226333](https://www.openstreetmap.org/relation/3226333) |
| Open water |  | basin | 0.27 | 0% | -121.20682, 37.97131 | [way/958960377](https://www.openstreetmap.org/way/958960377) |
| Open water | Lake Benoist | reservoir | 0.27 | 0% | -122.864, 38.51365 | [way/253129909](https://www.openstreetmap.org/way/253129909) |
| Marsh | Freeman Island | marsh | 0.34 | 22% | -121.98701, 38.07987 | [way/664705358](https://www.openstreetmap.org/way/664705358) |
| Open water |  | pond | 0.26 | 0% | -122.39035, 37.96312 | [way/1153598503](https://www.openstreetmap.org/way/1153598503) |
| Open water |  | water | 0.26 | 0% | -122.51683, 38.01487 | [relation/13591892](https://www.openstreetmap.org/relation/13591892) |
| Open water | Lake H | water | 0.26 | 0% | -121.84485, 37.68832 | [way/23999297](https://www.openstreetmap.org/way/23999297) |
| Intertidal flats |  | tidalflat | 0.26 | 0% | -122.49736, 38.06349 | [way/1196882900](https://www.openstreetmap.org/way/1196882900) |
| Open water |  | reservoir | 0.26 | 0% | -122.29132, 38.22928 | [way/43194942](https://www.openstreetmap.org/way/43194942) |
| Open water |  | water | 0.26 | 0% | -122.30769, 38.19596 | [way/43194990](https://www.openstreetmap.org/way/43194990) |
| Open water |  | canal | 0.26 | 0% | -121.65034, 38.62614 | [way/36869660](https://www.openstreetmap.org/way/36869660) |
| Open water |  | water | 0.25 | 0% | -121.82498, 37.68651 | [way/23999369](https://www.openstreetmap.org/way/23999369) |
| Open water | Quail Lake | lake | 0.25 | 0% | -121.33577, 37.98989 | [way/25704702](https://www.openstreetmap.org/way/25704702) |
| Open water |  | lake | 0.25 | 0% | -121.06791, 38.50508 | [way/147942159](https://www.openstreetmap.org/way/147942159) |
| Open water |  | pond | 0.25 | 0% | -122.03561, 38.04215 | [relation/9200601](https://www.openstreetmap.org/relation/9200601) |
| Open water |  | water | 0.25 | 0% | -122.29709, 38.11537 | [way/205898846](https://www.openstreetmap.org/way/205898846) |
| Open water |  | salt_pond | 0.25 | 0% | -121.94711, 38.08383 | [way/603472194](https://www.openstreetmap.org/way/603472194) |
| Open water |  | pond | 0.25 | 0% | -122.86101, 38.57801 | [way/238067239](https://www.openstreetmap.org/way/238067239) |
| Marsh |  | marsh | 0.25 | 0% | -122.01467, 38.08356 | [way/664728604](https://www.openstreetmap.org/way/664728604) |
| Marsh |  | saltmarsh | 0.25 | 0% | -122.13451, 37.62615 | [way/27284780](https://www.openstreetmap.org/way/27284780) |
| Open water | Noyce Slough | river | 0.25 | 0% | -121.97576, 38.09442 | [way/603472196](https://www.openstreetmap.org/way/603472196) |
| Open water | Mather Lake | reservoir | 0.25 | 0% | -121.25429, 38.55647 | [way/37048035](https://www.openstreetmap.org/way/37048035) |
| Open water | Lake Greenhaven | lake | 0.25 | 0% | -121.53547, 38.50854 | [way/32496373](https://www.openstreetmap.org/way/32496373) |
| Open water |  | water | 0.25 | 0% | -122.31011, 38.19454 | [way/43194985](https://www.openstreetmap.org/way/43194985) |
| Salt ponds |  | salt_pond | 0.24 | 0% | -122.20587, 37.49466 | [way/1180377764](https://www.openstreetmap.org/way/1180377764) |
| Open water | Santa Rosa Creek Reservoir | reservoir | 0.24 | 0% | -122.65316, 38.45513 | [relation/270024](https://www.openstreetmap.org/relation/270024) |
| Intertidal flats |  | mud | 0.24 | 0% | -122.291, 38.25897 | [way/1066479418](https://www.openstreetmap.org/way/1066479418) |
| Open water |  | water | 0.24 | 0% | -122.08586, 37.5388 | [way/23628961](https://www.openstreetmap.org/way/23628961) |
| Marsh |  | marsh | 0.27 | 10% | -121.52972, 37.92858 | [way/82588936](https://www.openstreetmap.org/way/82588936) |
| Open water | Pacheco Pond | reservoir | 0.24 | 0% | -122.52807, 38.07367 | [relation/5980307](https://www.openstreetmap.org/relation/5980307) |
| Open water |  | water | 0.23 | 0% | -121.79587, 37.65169 | [way/24299458](https://www.openstreetmap.org/way/24299458) |
| Open water |  | water | 0.23 | 0% | -121.82665, 38.27067 | [way/1366090682](https://www.openstreetmap.org/way/1366090682) |
| Open water |  | water | 0.23 | 0% | -122.30228, 38.19676 | [way/43194982](https://www.openstreetmap.org/way/43194982) |
| Salt ponds |  | salt_pond | 0.23 | 0% | -122.20338, 37.49462 | [way/1180377765](https://www.openstreetmap.org/way/1180377765) |
| Marsh |  | marsh | 0.23 | 0% | -121.5364, 37.70611 | [way/1047001905](https://www.openstreetmap.org/way/1047001905) |
| Open water |  | water | 0.23 | 0% | -122.38872, 38.60347 | [way/33868251](https://www.openstreetmap.org/way/33868251) |
| Open water |  | water | 0.23 | 0% | -121.49215, 38.42696 | [relation/19983303](https://www.openstreetmap.org/relation/19983303) |
| Salt ponds | M28 | salt_pond | 0.23 | 0% | -122.02171, 37.5008 | [way/154428807](https://www.openstreetmap.org/way/154428807) |
| Marsh |  | marsh | 0.22 | 0% | -122.36194, 37.97732 | [way/828262080](https://www.openstreetmap.org/way/828262080) |
| Open water | Blodgett Reservoir | reservoir | 0.22 | 0% | -121.21041, 38.52021 | [way/32759995](https://www.openstreetmap.org/way/32759995) |
| Open water |  | basin | 0.22 | 0% | -121.48489, 38.60449 | [way/147937500](https://www.openstreetmap.org/way/147937500) |
| Marsh |  | reedbed | 0.22 | 0% | -122.06353, 37.4261 | [way/124334679](https://www.openstreetmap.org/way/124334679) |
| Open water |  | water | 0.22 | 0% | -122.2995, 38.19779 | [way/43194988](https://www.openstreetmap.org/way/43194988) |
| Open water |  | water | 0.22 | 0% | -122.29391, 38.19951 | [way/43194993](https://www.openstreetmap.org/way/43194993) |
| Open water |  | water | 0.22 | 0% | -122.29656, 38.19827 | [way/43194994](https://www.openstreetmap.org/way/43194994) |
| Open water |  | water | 0.22 | 0% | -122.77454, 38.37018 | [way/34032649](https://www.openstreetmap.org/way/34032649) |
| Salt ponds | M10A | salt_pond | 0.22 | 0% | -122.02884, 37.50198 | [way/154428792](https://www.openstreetmap.org/way/154428792) |
| Open water | Antioch Municipal Reservoir | reservoir | 0.22 | 0% | -121.80743, 37.97481 | [way/31552297](https://www.openstreetmap.org/way/31552297) |
| Open water |  | water | 0.22 | 0% | -121.25561, 38.45402 | [way/147942369](https://www.openstreetmap.org/way/147942369) |
| Open water |  | water | 0.22 | 0% | -121.9133, 38.03871 | [way/35734772](https://www.openstreetmap.org/way/35734772) |
| Marsh |  | marsh | 0.22 | 0% | -122.05741, 38.01936 | [relation/8414026](https://www.openstreetmap.org/relation/8414026) |
| Open water | Guadalupe Reservoir | reservoir | 0.21 | 0% | -121.8754, 37.19583 | [way/50372620](https://www.openstreetmap.org/way/50372620) |
| Marsh |  | marsh | 0.21 | 0% | -121.35922, 37.9947 | [way/82589407](https://www.openstreetmap.org/way/82589407) |
| Open water | Rainbow Lake | lake | 0.21 | 0% | -122.00914, 37.57256 | [way/156135386](https://www.openstreetmap.org/way/156135386) |
| Open water |  | water | 0.21 | 0% | -121.3636, 38.30613 | [way/147947223](https://www.openstreetmap.org/way/147947223) |
| Salt ponds |  | salt_pond | 0.21 | 0% | -122.19509, 37.49994 | [way/1180377758](https://www.openstreetmap.org/way/1180377758) |
| Salt ponds |  | salt_pond | 0.21 | 0% | -122.20825, 37.49547 | [way/1180377761](https://www.openstreetmap.org/way/1180377761) |
| Open water | Almaden Reservoir | reservoir | 0.21 | 0% | -121.83436, 37.1624 | [way/50372591](https://www.openstreetmap.org/way/50372591) |
| Marsh |  | marsh | 0.30 | 30% | -121.52944, 38.05034 | [way/82589346](https://www.openstreetmap.org/way/82589346) |
| Open water |  | river | 0.21 | 0% | -121.76905, 38.04643 | [way/35972470](https://www.openstreetmap.org/way/35972470) |
| Open water |  | water | 0.21 | 0% | -121.58479, 38.08422 | [way/123075261](https://www.openstreetmap.org/way/123075261) |
| Open water | Felt Lake | reservoir | 0.21 | 0% | -122.18438, 37.39185 | [way/50372756](https://www.openstreetmap.org/way/50372756) |
| Open water |  | water | 0.21 | 0% | -121.30043, 37.76421 | [way/82590542](https://www.openstreetmap.org/way/82590542) |
| Marsh |  | marsh | 0.21 | 0% | -121.38092, 38.04433 | [way/82589839](https://www.openstreetmap.org/way/82589839) |
| Open water | Miller Lake | lake | 0.20 | 0% | -121.2097, 37.66827 | [relation/19131493](https://www.openstreetmap.org/relation/19131493) |
| Marsh | Cogswell Marsh | saltmarsh | 0.21 | 2% | -122.1506, 37.63314 | [way/27284837](https://www.openstreetmap.org/way/27284837) |
| Open water |  | water | 0.20 | 0% | -122.30178, 38.18927 | [way/43195024](https://www.openstreetmap.org/way/43195024) |
| Intertidal flats |  | mud | 0.20 | 0% | -122.02621, 37.45879 | [way/51736890](https://www.openstreetmap.org/way/51736890) |
| Salt ponds |  | salt_pond | 0.21 | 3% | -122.1963, 37.50998 | [way/1180377774](https://www.openstreetmap.org/way/1180377774) |
| Open water | Shoreline Lake | reservoir | 0.20 | 0% | -122.09154, 37.43283 | [relation/409589](https://www.openstreetmap.org/relation/409589) |
| Marsh |  | saltmarsh | 0.20 | 0% | -122.47694, 38.11672 | [way/1109883175](https://www.openstreetmap.org/way/1109883175) |
| Open water | Alameda Creek | river | 0.20 | 0% | -121.97556, 37.57381 | [relation/5150327](https://www.openstreetmap.org/relation/5150327) |
| Marsh |  | saltmarsh | 0.26 | 25% | -122.24899, 37.55238 | [way/138290985](https://www.openstreetmap.org/way/138290985) |
| Open water | Vasona Reservoir | reservoir | 0.19 | 0% | -121.96751, 37.24455 | [relation/409592](https://www.openstreetmap.org/relation/409592) |
| Intertidal flats |  | tidalflat | 0.19 | 0% | -122.51805, 38.06703 | [relation/16186569](https://www.openstreetmap.org/relation/16186569) |
| Marsh |  | saltmarsh | 0.21 | 7% | -122.06721, 37.43991 | [way/1202279443](https://www.openstreetmap.org/way/1202279443) |
| Open water | McCoy Basin | water | 0.19 | 0% | -121.99378, 38.27672 | [way/121201315](https://www.openstreetmap.org/way/121201315) |
| Marsh |  | saltmarsh | 0.19 | 0% | -122.15402, 37.65401 | [way/27284786](https://www.openstreetmap.org/way/27284786) |
| Marsh |  | marsh | 0.20 | 2% | -122.06374, 38.19068 | [way/1278917870](https://www.openstreetmap.org/way/1278917870) |
| Open water | Lake Chabot | lake | 0.19 | 0% | -122.23483, 38.13636 | [way/32910719](https://www.openstreetmap.org/way/32910719) |
| Open water | Lake Lincoln | lake | 0.19 | 0% | -121.36319, 37.99962 | [way/25862705](https://www.openstreetmap.org/way/25862705) |
| Marsh | H.A.R.D. Marsh | saltmarsh | 0.19 | 0% | -122.14252, 37.62567 | [way/27284787](https://www.openstreetmap.org/way/27284787) |
| Open water |  | water | 0.19 | 0% | -122.30528, 38.18898 | [way/43195018](https://www.openstreetmap.org/way/43195018) |
| Open water |  | water | 0.19 | 3% | -122.30826, 38.19004 | [way/43194977](https://www.openstreetmap.org/way/43194977) |
| Marsh | Harvey Marsh | marsh | 0.19 | 0% | -121.98395, 37.41541 | [way/709287508](https://www.openstreetmap.org/way/709287508) |
| Open water | Lake Cunningham | lake | 0.19 | 0% | -121.8087, 37.33629 | [relation/409596](https://www.openstreetmap.org/relation/409596) |
| Marsh |  | marsh | 0.22 | 15% | -121.96286, 38.07825 | [relation/13645792](https://www.openstreetmap.org/relation/13645792) |
| Marsh |  | marsh | 0.19 | 0% | -121.95871, 38.04477 | [way/123075455](https://www.openstreetmap.org/way/123075455) |
| Salt ponds |  | salt_pond | 0.19 | 0% | -122.02722, 37.51379 | [way/154428793](https://www.openstreetmap.org/way/154428793) |
| Open water |  | water | 0.19 | 0% | -122.37498, 38.14884 | [way/43195195](https://www.openstreetmap.org/way/43195195) |
| Salt ponds |  | salt_pond | 0.19 | 0% | -122.01933, 37.50976 | [way/1097037161](https://www.openstreetmap.org/way/1097037161) |
| Salt ponds |  | salt_pond | 0.19 | 0% | -122.01855, 37.51206 | [way/1097037162](https://www.openstreetmap.org/way/1097037162) |
| Open water | Lake Frey | reservoir | 0.18 | 0% | -122.18975, 38.29287 | [way/570581424](https://www.openstreetmap.org/way/570581424) |
| Open water |  | saltmarsh | 0.18 | 0% | -122.10522, 37.51625 | [way/266512683](https://www.openstreetmap.org/way/266512683) |
| Open water |  | basin | 0.18 | 0% | -121.87162, 37.57961 | [way/1284557168](https://www.openstreetmap.org/way/1284557168) |
| Open water |  | water | 0.18 | 0% | -121.36285, 37.98289 | [way/25879108](https://www.openstreetmap.org/way/25879108) |
| Marsh |  | marsh | 0.23 | 20% | -122.06234, 38.00527 | [relation/8414028](https://www.openstreetmap.org/relation/8414028) |
| Marsh |  | marsh | 0.18 | 0% | -121.50194, 38.01466 | [way/82590710](https://www.openstreetmap.org/way/82590710) |
| Intertidal flats |  | tidalflat | 0.18 | 0% | -122.29624, 38.25845 | [way/1066534247](https://www.openstreetmap.org/way/1066534247) |
| Marsh |  | marsh | 0.29 | 38% | -121.49596, 38.03093 | [way/82588820](https://www.openstreetmap.org/way/82588820) |
| Open water | North Lagoon | lagoon | 0.18 | 0% | -122.29961, 37.85765 | [relation/38687](https://www.openstreetmap.org/relation/38687) |
| Marsh |  | marsh | 0.18 | 0% | -122.14319, 37.48307 | [way/28571494](https://www.openstreetmap.org/way/28571494) |
| Intertidal flats |  | tidalflat | 0.17 | 0% | -122.493, 38.06167 | [way/1196882918](https://www.openstreetmap.org/way/1196882918) |
| Salt ponds |  | salt_pond | 0.17 | 0% | -122.02579, 37.51586 | [way/1097037167](https://www.openstreetmap.org/way/1097037167) |
| Marsh |  | saltmarsh | 0.17 | 0% | -122.08323, 37.43872 | [way/1202278005](https://www.openstreetmap.org/way/1202278005) |
| Open water |  | reservoir | 0.17 | 0% | -121.45428, 38.21598 | [way/232061745](https://www.openstreetmap.org/way/232061745) |
| Marsh | Whittel Marsh | saltmarsh | 0.18 | 2% | -122.35568, 38.00718 | [relation/37672](https://www.openstreetmap.org/relation/37672) |
| Open water |  | water | 0.17 | 0% | -122.30477, 38.19533 | [way/43194986](https://www.openstreetmap.org/way/43194986) |
| Marsh |  | marsh | 0.21 | 18% | -121.45607, 38.00368 | [way/82588844](https://www.openstreetmap.org/way/82588844) |
| Open water |  | lake | 0.17 | 0% | -121.47183, 38.41085 | [way/32006099](https://www.openstreetmap.org/way/32006099) |
| Open water | Grant Lake | water | 0.17 | 0% | -121.71915, 37.34564 | [way/50372813](https://www.openstreetmap.org/way/50372813) |
| Salt ponds |  | salt_pond | 0.17 | 2% | -121.87916, 38.08882 | [way/1284223935](https://www.openstreetmap.org/way/1284223935) |
| Marsh |  | saltmarsh | 0.19 | 10% | -122.49858, 38.11455 | [way/1109883171](https://www.openstreetmap.org/way/1109883171) |
| Open water |  | water | 0.17 | 0% | -121.18585, 38.37231 | [way/147945466](https://www.openstreetmap.org/way/147945466) |
| Salt ponds |  | salt_pond | 0.17 | 0% | -122.20074, 37.50067 | [way/1180377757](https://www.openstreetmap.org/way/1180377757) |
| Salt ponds |  | salt_pond | 0.16 | 0% | -122.01585, 37.51595 | [way/1097037164](https://www.openstreetmap.org/way/1097037164) |
| Marsh |  | marsh | 0.16 | 0% | -121.04925, 37.50568 | [way/1366091158](https://www.openstreetmap.org/way/1366091158) |
| Open water | Rodeo Lagoon | lagoon | 0.16 | 0% | -122.53168, 37.83079 | [relation/11498133](https://www.openstreetmap.org/relation/11498133) |
| Open water | Lake Wilson | pond | 0.16 | 0% | -122.85721, 38.51915 | [way/253129911](https://www.openstreetmap.org/way/253129911) |
| Open water | Coyote Pond | lake | 0.16 | 0% | -121.75711, 37.23176 | [way/50418946](https://www.openstreetmap.org/way/50418946) |
| Marsh |  | marsh | 0.20 | 22% | -121.62399, 38.00409 | [way/82590427](https://www.openstreetmap.org/way/82590427) |
| Open water |  | lake | 0.16 | 0% | -121.07536, 38.51034 | [way/147942355](https://www.openstreetmap.org/way/147942355) |
| Open water | Grant Lake | water | 0.16 | 0% | -121.71904, 37.34573 | [relation/409597](https://www.openstreetmap.org/relation/409597) |
| Marsh | Farmers Basin | swamp | 0.16 | 0% | -122.53519, 38.09107 | [way/355758892](https://www.openstreetmap.org/way/355758892) |
| Open water |  | water | 0.16 | 0% | -122.30785, 38.18771 | [way/43195016](https://www.openstreetmap.org/way/43195016) |
| Open water |  | water | 0.16 | 0% | -121.5363, 37.8026 | [way/172600448](https://www.openstreetmap.org/way/172600448) |
| Open water |  | water | 0.16 | 0% | -122.66041, 37.90679 | [way/28410382](https://www.openstreetmap.org/way/28410382) |
| Marsh |  | saltmarsh | 0.16 | 0% | -122.51156, 38.0169 | [relation/13592117](https://www.openstreetmap.org/relation/13592117) |
| Open water | Lynwood Stormwater Basin | water | 0.15 | 0% | -122.55108, 38.09251 | [relation/5875997](https://www.openstreetmap.org/relation/5875997) |
| Marsh |  | marsh | 0.17 | 7% | -121.50108, 38.05039 | [relation/1240906](https://www.openstreetmap.org/relation/1240906) |
| Open water |  | water | 0.15 | 0% | -121.62065, 38.48888 | [way/145660320](https://www.openstreetmap.org/way/145660320) |
| Open water |  | river | 0.15 | 0% | -121.502, 38.25698 | [way/33786783](https://www.openstreetmap.org/way/33786783) |
| Marsh | South Marsh | marsh | 0.15 | 0% | -122.08666, 37.54765 | [way/28316405](https://www.openstreetmap.org/way/28316405) |
| Open water |  | river | 0.15 | 0% | -121.32083, 37.96442 | [way/884225147](https://www.openstreetmap.org/way/884225147) |
| Open water | Milliken Reservoir | reservoir | 0.15 | 0% | -122.22919, 38.38157 | [way/43194316](https://www.openstreetmap.org/way/43194316) |
| Salt ponds |  | salt_pond | 0.15 | 0% | -122.02391, 37.51746 | [way/1097037166](https://www.openstreetmap.org/way/1097037166) |
| Marsh |  | marsh | 0.15 | 0% | -121.65099, 38.01506 | [relation/1240919](https://www.openstreetmap.org/relation/1240919) |
| Marsh |  | reedbed | 0.15 | 0% | -122.52969, 38.07582 | [relation/5980308](https://www.openstreetmap.org/relation/5980308) |
| Open water |  | pond | 0.15 | 0% | -122.03828, 38.05056 | [relation/9200600](https://www.openstreetmap.org/relation/9200600) |
| Marsh |  | marsh | 0.14 | 0% | -122.28089, 38.01729 | [way/1165291965](https://www.openstreetmap.org/way/1165291965) |
| Marsh |  | marsh | 0.19 | 23% | -121.56849, 37.95606 | [way/82588801](https://www.openstreetmap.org/way/82588801) |
| Marsh |  | saltmarsh | 0.14 | 0% | -122.44318, 38.12586 | [way/1109884332](https://www.openstreetmap.org/way/1109884332) |
| Intertidal flats |  | mud | 0.14 | 0% | -122.02259, 37.4531 | [way/51736896](https://www.openstreetmap.org/way/51736896) |
| Open water |  | canal | 0.14 | 0% | -121.4141, 38.13268 | [way/184368604](https://www.openstreetmap.org/way/184368604) |
| Salt ponds |  | salt_pond | 0.14 | 0% | -122.01702, 37.51408 | [way/1097037163](https://www.openstreetmap.org/way/1097037163) |
| Open water |  | water | 0.14 | 0% | -121.28592, 37.73868 | [relation/1240922](https://www.openstreetmap.org/relation/1240922) |
| Open water | Lodi Lake | lake | 0.14 | 0% | -121.29566, 38.14765 | [way/142507792](https://www.openstreetmap.org/way/142507792) |
| Marsh |  | marsh | 0.14 | 0% | -122.07962, 38.00833 | [relation/6947034](https://www.openstreetmap.org/relation/6947034) |
| Open water |  | water | 0.14 | 0% | -121.48489, 38.44041 | [way/147944338](https://www.openstreetmap.org/way/147944338) |
| Marsh | West Deer Island Basin | marsh | 0.14 | 0% | -122.55547, 38.09808 | [way/1152572395](https://www.openstreetmap.org/way/1152572395) |
| Open water |  | pond | 0.14 | 0% | -121.19498, 38.33941 | [relation/19466700](https://www.openstreetmap.org/relation/19466700) |
| Marsh |  | marsh | 0.14 | 0% | -122.81321, 38.06059 | [way/1458844942](https://www.openstreetmap.org/way/1458844942) |
| Marsh | Harriet Mundy Marsh | marsh | 0.15 | 10% | -122.10313, 37.4601 | [way/835856939](https://www.openstreetmap.org/way/835856939) |
| Marsh |  | saltmarsh | 0.14 | 0% | -122.49263, 37.62592 | [way/1127916788](https://www.openstreetmap.org/way/1127916788) |
| Open water |  | pond | 0.14 | 0% | -122.51952, 38.12725 | [way/1109860823](https://www.openstreetmap.org/way/1109860823) |
| Open water |  | water | 0.14 | 0% | -121.2082, 38.37054 | [way/147945964](https://www.openstreetmap.org/way/147945964) |
| Open water | Arroyo de los Frijoles | reservoir | 0.14 | 0% | -122.36425, 37.20132 | [way/30242121](https://www.openstreetmap.org/way/30242121) |
| Open water |  | water | 0.14 | 0% | -121.76648, 38.27336 | [way/1365821527](https://www.openstreetmap.org/way/1365821527) |
| Intertidal flats |  | tidalflat | 0.14 | 0% | -122.49592, 38.06812 | [way/1196882898](https://www.openstreetmap.org/way/1196882898) |
| Open water |  | water | 0.14 | 0% | -122.2631, 37.76501 | [way/43985964](https://www.openstreetmap.org/way/43985964) |
| Salt ponds |  | salt_pond | 0.14 | 0% | -122.02251, 37.51914 | [way/1097037165](https://www.openstreetmap.org/way/1097037165) |
| Open water | Almaden Lake | lake | 0.14 | 0% | -121.87144, 37.24114 | [relation/303147](https://www.openstreetmap.org/relation/303147) |
| Marsh | Cogswell Marsh | saltmarsh | 0.14 | 0% | -122.15063, 37.64012 | [way/28458949](https://www.openstreetmap.org/way/28458949) |
| Marsh |  | saltmarsh | 0.14 | 3% | -122.08909, 37.44847 | [way/1202270999](https://www.openstreetmap.org/way/1202270999) |
| Open water |  | water | 0.13 | 0% | -121.48492, 38.02834 | [way/82589383](https://www.openstreetmap.org/way/82589383) |
| Open water |  | water | 0.13 | 0% | -122.5303, 38.09937 | [way/355604696](https://www.openstreetmap.org/way/355604696) |
| Open water |  | water | 0.13 | 0% | -121.15859, 38.47393 | [way/147946138](https://www.openstreetmap.org/way/147946138) |
| Marsh |  | marsh | 0.13 | 0% | -121.53475, 38.02928 | [way/82591022](https://www.openstreetmap.org/way/82591022) |
| Open water |  | canal | 0.13 | 0% | -121.40114, 38.09258 | [way/184369504](https://www.openstreetmap.org/way/184369504) |
| Open water |  | water | 0.13 | 0% | -121.57696, 38.52896 | [way/336931062](https://www.openstreetmap.org/way/336931062) |
| Open water | Mississippi Lake | water | 0.13 | 0% | -121.41917, 37.20135 | [way/70393673](https://www.openstreetmap.org/way/70393673) |
| Marsh |  | marsh | 0.13 | 0% | -121.20251, 37.65246 | [relation/19314332](https://www.openstreetmap.org/relation/19314332) |
| Open water |  | water | 0.13 | 0% | -121.2977, 38.42248 | [way/499377516](https://www.openstreetmap.org/way/499377516) |
| Open water | Lake Lucerne | reservoir | 0.13 | 0% | -122.40145, 37.22413 | [way/30240715](https://www.openstreetmap.org/way/30240715) |
| Open water |  | wastewater | 0.13 | 0% | -121.08194, 37.52284 | [relation/18766343](https://www.openstreetmap.org/relation/18766343) |
| Marsh |  | marsh | 0.13 | 0% | -121.23885, 38.53616 | [way/147935883](https://www.openstreetmap.org/way/147935883) |
| Open water |  | water | 0.13 | 0% | -121.05621, 38.30615 | [way/147943546](https://www.openstreetmap.org/way/147943546) |
| Open water |  | water | 0.13 | 0% | -121.82515, 37.67854 | [way/23999306](https://www.openstreetmap.org/way/23999306) |
| Open water |  | pond | 0.13 | 0% | -122.03449, 38.03884 | [relation/9200602](https://www.openstreetmap.org/relation/9200602) |
| Intertidal flats | Horseshoe Pond | tidalflat | 0.15 | 12% | -122.95218, 38.03397 | [way/28925802](https://www.openstreetmap.org/way/28925802) |
| Open water | William B. Pond | pond | 0.13 | 0% | -121.33382, 38.58234 | [relation/173001](https://www.openstreetmap.org/relation/173001) |
| Open water |  | river | 0.13 | 0% | -122.50566, 38.08849 | [way/392014214](https://www.openstreetmap.org/way/392014214) |
| Open water |  | pond | 0.13 | 0% | -122.12668, 37.61555 | [relation/19051499](https://www.openstreetmap.org/relation/19051499) |
| Open water | Lake Dalwigk | lake | 0.13 | 0% | -122.24193, 38.0925 | [way/43195271](https://www.openstreetmap.org/way/43195271) |
| Open water |  | water | 0.14 | 10% | -121.67039, 38.07366 | [way/123074759](https://www.openstreetmap.org/way/123074759) |
| Open water |  | water | 0.12 | 0% | -121.39823, 38.05084 | [way/1366158858](https://www.openstreetmap.org/way/1366158858) |
| Open water |  | water | 0.12 | 0% | -122.77149, 38.37095 | [way/34031967](https://www.openstreetmap.org/way/34031967) |
| Open water |  | water | 0.12 | 0% | -122.87532, 38.65066 | [way/28949342](https://www.openstreetmap.org/way/28949342) |
| Open water | Moskowitz Reservoir | reservoir | 0.12 | 0% | -122.19142, 38.45789 | [way/43195700](https://www.openstreetmap.org/way/43195700) |
| Open water |  | water | 0.12 | 0% | -121.53923, 37.3145 | [way/43448755](https://www.openstreetmap.org/way/43448755) |
| Marsh |  | marsh | 0.13 | 5% | -121.79517, 38.25649 | [way/1364886981](https://www.openstreetmap.org/way/1364886981) |
| Open water |  | water | 0.12 | 0% | -122.28126, 38.42832 | [way/43194229](https://www.openstreetmap.org/way/43194229) |
| Open water |  | wetland | 0.12 | 0% | -122.51378, 38.06356 | [relation/16183880](https://www.openstreetmap.org/relation/16183880) |
| Open water | Lake Lagunita | basin | 0.12 | 0% | -122.17615, 37.42226 | [way/1357657104](https://www.openstreetmap.org/way/1357657104) |
| Open water |  | river | 0.12 | 0% | -121.34454, 38.04306 | [way/480473305](https://www.openstreetmap.org/way/480473305) |
| Marsh |  | marsh | 0.12 | 0% | -121.20409, 37.64921 | [relation/19339528](https://www.openstreetmap.org/relation/19339528) |
| Marsh |  | saltmarsh | 0.14 | 13% | -122.28241, 38.11527 | [way/1184492590](https://www.openstreetmap.org/way/1184492590) |
| Open water |  | saltmarsh | 0.12 | 0% | -122.02487, 37.42443 | [way/51736766](https://www.openstreetmap.org/way/51736766) |
| Open water |  | water | 0.12 | 0% | -122.3158, 38.20928 | [way/43195315](https://www.openstreetmap.org/way/43195315) |
| Marsh |  | marsh | 0.16 | 25% | -122.14335, 38.02187 | [way/464443552](https://www.openstreetmap.org/way/464443552) |
| Marsh |  | saltmarsh | 0.14 | 15% | -122.52317, 37.88858 | [way/544282885](https://www.openstreetmap.org/way/544282885) |
| Open water |  | water | 0.13 | 7% | -121.4893, 38.03255 | [way/82588535](https://www.openstreetmap.org/way/82588535) |
| Marsh |  | saltmarsh | 0.12 | 0% | -122.44717, 38.12439 | [way/1109884331](https://www.openstreetmap.org/way/1109884331) |
| Open water |  | water | 0.12 | 0% | -121.82237, 37.66527 | [way/43985949](https://www.openstreetmap.org/way/43985949) |
| Open water |  | canal | 0.12 | 0% | -121.39432, 38.0797 | [way/184370337](https://www.openstreetmap.org/way/184370337) |
| Open water |  | water | 0.12 | 0% | -121.72749, 38.29609 | [way/1365784247](https://www.openstreetmap.org/way/1365784247) |
| Salt ponds |  | salt_pond | 0.12 | 0% | -122.19575, 37.50517 | [way/1180377773](https://www.openstreetmap.org/way/1180377773) |
| Open water | Marsh Creek Reservoir | reservoir | 0.11 | 0% | -121.72586, 37.8875 | [way/35491574](https://www.openstreetmap.org/way/35491574) |
| Open water | Lowry Lake | lake | 0.11 | 0% | -121.34447, 37.81191 | [way/967395332](https://www.openstreetmap.org/way/967395332) |
| Open water |  | water | 0.11 | 0% | -121.83387, 37.68632 | [way/23999333](https://www.openstreetmap.org/way/23999333) |
| Open water |  | water | 0.11 | 0% | -121.2552, 38.55635 | [way/938234379](https://www.openstreetmap.org/way/938234379) |
| Open water |  | water | 0.11 | 0% | -121.04891, 38.13738 | [way/82588676](https://www.openstreetmap.org/way/82588676) |
| Open water |  | water | 0.11 | 0% | -121.25508, 38.36197 | [way/147946691](https://www.openstreetmap.org/way/147946691) |
| Marsh |  | marsh | 0.11 | 0% | -121.69087, 38.00302 | [way/1445742901](https://www.openstreetmap.org/way/1445742901) |
| Open water |  | water | 0.11 | 0% | -121.43376, 38.41266 | [way/37396577](https://www.openstreetmap.org/way/37396577) |
| Marsh |  | marsh | 0.11 | 0% | -122.79851, 38.05476 | [way/1502552673](https://www.openstreetmap.org/way/1502552673) |
| Marsh |  | saltmarsh | 0.11 | 0% | -122.0698, 37.43344 | [way/364545930](https://www.openstreetmap.org/way/364545930) |
| Open water |  | water | 0.11 | 0% | -121.27017, 37.67937 | [relation/1240915](https://www.openstreetmap.org/relation/1240915) |
| Open water |  | basin | 0.11 | 0% | -121.84298, 37.69352 | [way/1133901892](https://www.openstreetmap.org/way/1133901892) |
| Marsh |  | marsh | 0.16 | 32% | -121.48235, 38.03633 | [relation/1240925](https://www.openstreetmap.org/relation/1240925) |
| Open water |  | water | 0.11 | 0% | -121.87338, 38.10505 | [way/1286316721](https://www.openstreetmap.org/way/1286316721) |
| Open water |  | water | 0.11 | 0% | -122.38421, 37.9405 | [way/307270215](https://www.openstreetmap.org/way/307270215) |
| Marsh |  | saltmarsh | 0.12 | 10% | -122.27405, 38.1167 | [way/1184765458](https://www.openstreetmap.org/way/1184765458) |
| Open water | River Lake | lake | 0.11 | 0% | -121.52793, 38.4811 | [way/32539684](https://www.openstreetmap.org/way/32539684) |
| Salt ponds |  | salt_pond | 0.11 | 0% | -122.21078, 37.49507 | [way/1180377762](https://www.openstreetmap.org/way/1180377762) |
| Marsh |  | marsh | 0.11 | 0% | -121.20098, 37.66962 | [relation/19131761](https://www.openstreetmap.org/relation/19131761) |
| Open water | O'Neill Slough | river | 0.11 | 0% | -122.26536, 37.53249 | [way/484988076](https://www.openstreetmap.org/way/484988076) |
| Intertidal flats |  | mud | 0.11 | 0% | -122.02554, 37.45523 | [way/51736875](https://www.openstreetmap.org/way/51736875) |
| Open water |  | canal | 0.11 | 0% | -121.40603, 38.10246 | [way/184370726](https://www.openstreetmap.org/way/184370726) |
| Open water | Winery Lake | lake | 0.11 | 0% | -122.35329, 38.25978 | [way/33590402](https://www.openstreetmap.org/way/33590402) |
| Open water |  | wastewater | 0.11 | 0% | -121.4161, 37.77224 | [way/82589845](https://www.openstreetmap.org/way/82589845) |
| Open water |  | canal | 0.11 | 0% | -121.41173, 38.12162 | [way/184369496](https://www.openstreetmap.org/way/184369496) |
| Marsh |  | saltmarsh | 0.11 | 0% | -122.52211, 37.88316 | [way/544283701](https://www.openstreetmap.org/way/544283701) |
| Open water |  | pond | 0.11 | 0% | -122.11891, 37.61535 | [way/1381849732](https://www.openstreetmap.org/way/1381849732) |
| Open water | Lake Somerston | pond | 0.11 | 0% | -121.32591, 37.79021 | [way/532169739](https://www.openstreetmap.org/way/532169739) |
| Open water |  | water | 0.11 | 0% | -122.79255, 38.4033 | [way/391691223](https://www.openstreetmap.org/way/391691223) |
| Open water | Ogier Ponds No. 2 | water | 0.10 | 0% | -121.69108, 37.18036 | [way/884212409](https://www.openstreetmap.org/way/884212409) |
| Open water |  | water | 0.10 | 0% | -121.35014, 38.35772 | [way/147944892](https://www.openstreetmap.org/way/147944892) |
| Marsh |  | saltmarsh | 0.10 | 0% | -122.02589, 37.4211 | [way/28617623](https://www.openstreetmap.org/way/28617623) |
| Open water |  | water | 0.10 | 0% | -122.38771, 37.94837 | [way/35441431](https://www.openstreetmap.org/way/35441431) |
| Marsh | Scottsdale Marsh | marsh | 0.10 | 0% | -122.56343, 38.09222 | [way/1132325813](https://www.openstreetmap.org/way/1132325813) |
| Marsh |  | marsh | 0.10 | 0% | -122.31357, 37.82633 | [way/232666986](https://www.openstreetmap.org/way/232666986) |
| Open water |  | saltmarsh | 0.10 | 0% | -122.10069, 37.56792 | [way/28329524](https://www.openstreetmap.org/way/28329524) |
| Salt ponds |  | salt_pond | 0.10 | 0% | -122.19194, 37.50114 | [way/1180377772](https://www.openstreetmap.org/way/1180377772) |
| Open water | Bean Hollow Lake | reservoir | 0.10 | 0% | -122.36972, 37.20859 | [way/30242120](https://www.openstreetmap.org/way/30242120) |
| Marsh |  | marsh | 0.14 | 27% | -121.78182, 38.02876 | [way/157804488](https://www.openstreetmap.org/way/157804488) |
| Marsh | Breuner Marsh | saltmarsh | 0.10 | 0% | -122.35872, 37.99039 | [way/27759880](https://www.openstreetmap.org/way/27759880) |
| Open water |  | pond | 0.10 | 0% | -122.85543, 38.53812 | [way/253130254](https://www.openstreetmap.org/way/253130254) |
| Open water |  | reservoir | 0.10 | 0% | -122.51039, 38.21906 | [relation/11835998](https://www.openstreetmap.org/relation/11835998) |
| Open water | Green Lake | lake | 0.10 | 0% | -121.59777, 38.55998 | [way/145660372](https://www.openstreetmap.org/way/145660372) |
| Marsh |  | marsh | 0.10 | 2% | -121.79778, 38.26174 | [way/1365436105](https://www.openstreetmap.org/way/1365436105) |
| Marsh |  | marsh | 0.11 | 7% | -122.29873, 37.82803 | [way/232666987](https://www.openstreetmap.org/way/232666987) |
| Open water |  | lake | 0.10 | 0% | -121.48869, 38.44492 | [way/147946688](https://www.openstreetmap.org/way/147946688) |
| Marsh |  | marsh | 0.10 | 0% | -121.52933, 37.71431 | [way/1047744590](https://www.openstreetmap.org/way/1047744590) |
| Open water |  | water | 0.10 | 0% | -122.53087, 38.09281 | [way/355603082](https://www.openstreetmap.org/way/355603082) |
| Open water |  | river | 0.10 | 0% | -121.03873, 37.29334 | [way/76089310](https://www.openstreetmap.org/way/76089310) |
| Marsh |  | marsh | 0.19 | 48% | -121.3187, 37.7649 | [way/82588863](https://www.openstreetmap.org/way/82588863) |
| Open water |  | water | 0.10 | 0% | -121.80902, 37.65942 | [way/43986006](https://www.openstreetmap.org/way/43986006) |
| Marsh |  | saltmarsh | 0.10 | 0% | -122.52885, 38.00726 | [way/1018436896](https://www.openstreetmap.org/way/1018436896) |
| Open water |  | river | 0.10 | 0% | -122.23551, 37.50289 | [way/34572352](https://www.openstreetmap.org/way/34572352) |
| Open water | Ogier Ponds No. 3 | water | 0.10 | 0% | -121.69343, 37.1829 | [relation/12010397](https://www.openstreetmap.org/relation/12010397) |
| Open water |  | stream | 0.10 | 0% | -122.05328, 38.03939 | [way/602341046](https://www.openstreetmap.org/way/602341046) |
| Open water | Coyote Pond | lake | 0.10 | 0% | -121.75117, 37.22914 | [way/23805608](https://www.openstreetmap.org/way/23805608) |
| Open water | Dyer Reservoir | reservoir | 0.10 | 0% | -121.67339, 37.75802 | [way/244895260](https://www.openstreetmap.org/way/244895260) |
| Open water | Meadow Lake | lake | 0.10 | 0% | -121.34209, 37.99654 | [way/25861846](https://www.openstreetmap.org/way/25861846) |
| Open water | Shinn Pond | pond | 0.10 | 0% | -121.98814, 37.57167 | [way/155212191](https://www.openstreetmap.org/way/155212191) |
| Open water |  | pond | 0.10 | 0% | -122.12404, 37.61625 | [relation/19051493](https://www.openstreetmap.org/relation/19051493) |
| Open water |  | water | 0.10 | 0% | -121.36188, 38.04659 | [way/25881622](https://www.openstreetmap.org/way/25881622) |
| Open water |  | water | 0.10 | 0% | -121.61165, 38.09751 | [way/82590699](https://www.openstreetmap.org/way/82590699) |
| Marsh |  | marsh | 0.10 | 0% | -122.92708, 38.09363 | [way/863087672](https://www.openstreetmap.org/way/863087672) |
| Open water |  | water | 0.10 | 0% | -121.30315, 38.37552 | [way/147945558](https://www.openstreetmap.org/way/147945558) |
| Open water |  | basin | 0.09 | 0% | -121.62513, 37.10746 | [way/923078337](https://www.openstreetmap.org/way/923078337) |
| Salt ponds |  | salt_pond | 0.09 | 0% | -121.88058, 38.09377 | [way/1284223936](https://www.openstreetmap.org/way/1284223936) |
| Open water |  | lake | 0.09 | 0% | -121.10558, 38.47253 | [way/147944227](https://www.openstreetmap.org/way/147944227) |
| Open water |  | wastewater | 0.09 | 0% | -121.0813, 38.48365 | [way/1423141035](https://www.openstreetmap.org/way/1423141035) |
| Marsh |  | saltmarsh | 0.09 | 0% | -122.53296, 38.01377 | [way/1018459474](https://www.openstreetmap.org/way/1018459474) |
| Open water |  | river | 0.11 | 12% | -122.32049, 38.199 | [way/1496822110](https://www.openstreetmap.org/way/1496822110) |
| Open water |  | water | 0.09 | 0% | -121.87904, 37.56994 | [way/1201194308](https://www.openstreetmap.org/way/1201194308) |
| Open water | West Pond | lake | 0.09 | 0% | -121.78334, 38.5579 | [way/23633687](https://www.openstreetmap.org/way/23633687) |
| Open water |  | water | 0.09 | 0% | -121.07074, 37.47604 | [way/80679610](https://www.openstreetmap.org/way/80679610) |
| Open water | Pond 3 | water | 0.09 | 0% | -122.51034, 38.03091 | [way/372785824](https://www.openstreetmap.org/way/372785824) |
| Marsh | North Marsh | marsh | 0.09 | 0% | -122.08994, 37.55951 | [relation/2836216](https://www.openstreetmap.org/relation/2836216) |
| Open water |  | river | 0.17 | 47% | -121.51749, 38.56261 | [way/25364020](https://www.openstreetmap.org/way/25364020) |
| Open water |  | water | 0.09 | 0% | -121.82265, 38.27128 | [way/1366090681](https://www.openstreetmap.org/way/1366090681) |
| Open water | Lake McLaughlin | pond | 0.09 | 0% | -122.85635, 38.52343 | [way/253129910](https://www.openstreetmap.org/way/253129910) |
| Open water | Fountaingrove Lake | reservoir | 0.09 | 0% | -122.71687, 38.48573 | [way/35137888](https://www.openstreetmap.org/way/35137888) |
| Marsh |  | swamp | 0.09 | 0% | -122.52952, 38.06948 | [way/1196874814](https://www.openstreetmap.org/way/1196874814) |
| Open water |  | pond | 0.09 | 0% | -122.85254, 38.55244 | [way/847028653](https://www.openstreetmap.org/way/847028653) |
| Open water |  | river | 0.09 | 0% | -122.11982, 37.59904 | [way/201157079](https://www.openstreetmap.org/way/201157079) |
| Open water |  | pond | 0.09 | 0% | -122.86211, 38.56825 | [way/238067235](https://www.openstreetmap.org/way/238067235) |
| Open water |  | pond | 0.09 | 0% | -122.12733, 37.61196 | [way/1381854286](https://www.openstreetmap.org/way/1381854286) |
| Open water | Suttonfield Lake | reservoir | 0.09 | 0% | -122.51621, 38.35571 | [way/33293140](https://www.openstreetmap.org/way/33293140) |
| Open water | Kaiser Pond | water | 0.09 | 0% | -121.98182, 37.57016 | [way/155162955](https://www.openstreetmap.org/way/155162955) |
| Open water |  | water | 0.09 | 0% | -122.37269, 38.14565 | [way/43195250](https://www.openstreetmap.org/way/43195250) |
| Open water |  | water | 0.09 | 0% | -121.27613, 37.7249 | [way/82589891](https://www.openstreetmap.org/way/82589891) |
| Open water |  | water | 0.09 | 0% | -121.31777, 37.84454 | [way/25021057](https://www.openstreetmap.org/way/25021057) |
| Open water |  | water | 0.09 | 0% | -121.73548, 38.29195 | [way/1365639162](https://www.openstreetmap.org/way/1365639162) |
| Open water |  | oxbow | 0.09 | 0% | -121.14887, 37.60084 | [way/133348216](https://www.openstreetmap.org/way/133348216) |
| Open water |  | water | 0.09 | 0% | -121.26539, 38.36136 | [way/37293974](https://www.openstreetmap.org/way/37293974) |
| Open water |  | water | 0.09 | 0% | -122.03556, 38.49798 | [way/25749842](https://www.openstreetmap.org/way/25749842) |
| Open water |  | reservoir | 0.09 | 0% | -121.54526, 38.5542 | [way/121183809](https://www.openstreetmap.org/way/121183809) |
| Open water | Cherry Flat Reservoir | reservoir | 0.09 | 0% | -121.75489, 37.39828 | [way/50372816](https://www.openstreetmap.org/way/50372816) |
| Open water |  | river | 0.10 | 13% | -121.9583, 38.18306 | [way/360460931](https://www.openstreetmap.org/way/360460931) |
| Open water |  | water | 0.09 | 0% | -121.55207, 38.64964 | [way/190858011](https://www.openstreetmap.org/way/190858011) |
| Open water |  | water | 0.09 | 0% | -121.55323, 37.81103 | [way/172591021](https://www.openstreetmap.org/way/172591021) |
| Open water | Camden Pond No. 3 | water | 0.09 | 0% | -121.95131, 37.26696 | [way/50418888](https://www.openstreetmap.org/way/50418888) |
| Open water |  | pond | 0.09 | 0% | -122.12406, 37.61163 | [relation/19051489](https://www.openstreetmap.org/relation/19051489) |
| Open water |  | water | 0.09 | 0% | -121.82103, 37.68386 | [way/23999334](https://www.openstreetmap.org/way/23999334) |
| Marsh |  | marsh | 0.09 | 8% | -122.13989, 38.0225 | [way/464443559](https://www.openstreetmap.org/way/464443559) |
| Open water |  | water | 0.09 | 0% | -121.02806, 38.10252 | [way/83585104](https://www.openstreetmap.org/way/83585104) |
| Open water | Sundance Lake | lake | 0.09 | 0% | -121.53552, 38.64676 | [way/32525374](https://www.openstreetmap.org/way/32525374) |
| Open water | Summer Lake | lake | 0.08 | 0% | -121.63236, 37.98785 | [way/35799088](https://www.openstreetmap.org/way/35799088) |
| Open water |  | wastewater | 0.08 | 0% | -121.80598, 38.3948 | [way/1289239152](https://www.openstreetmap.org/way/1289239152) |
| Marsh |  | saltmarsh | 0.08 | 0% | -122.2169, 37.49692 | [relation/14068377](https://www.openstreetmap.org/relation/14068377) |
| Open water | Lake Ranch Reservoir | reservoir | 0.08 | 0% | -122.05132, 37.21911 | [way/50372548](https://www.openstreetmap.org/way/50372548) |
| Open water |  | basin | 0.08 | 0% | -121.87099, 37.57368 | [way/1284557170](https://www.openstreetmap.org/way/1284557170) |
| Open water |  | reservoir | 0.08 | 0% | -121.67388, 37.85744 | [way/839084357](https://www.openstreetmap.org/way/839084357) |
| Marsh |  | marsh | 0.08 | 0% | -121.21381, 37.67008 | [relation/19127979](https://www.openstreetmap.org/relation/19127979) |
| Open water | Lake Ilsanjo | reservoir | 0.08 | 0% | -122.63144, 38.42823 | [way/28639795](https://www.openstreetmap.org/way/28639795) |
| Open water | Bear Gulch Reservoir | reservoir | 0.08 | 0% | -122.22837, 37.43327 | [way/28320915](https://www.openstreetmap.org/way/28320915) |
| Open water |  | water | 0.08 | 0% | -121.33006, 37.77674 | [way/1193522180](https://www.openstreetmap.org/way/1193522180) |
| Open water |  | pond | 0.08 | 0% | -122.85805, 38.56254 | [way/493526883](https://www.openstreetmap.org/way/493526883) |
| Open water |  | water | 0.08 | 0% | -121.46717, 38.42142 | [way/37395291](https://www.openstreetmap.org/way/37395291) |
| Marsh |  | marsh | 0.08 | 0% | -121.42618, 37.99735 | [way/4909248](https://www.openstreetmap.org/way/4909248) |
| Marsh |  | marsh | 0.08 | 0% | -122.52597, 38.07044 | [way/1196753219](https://www.openstreetmap.org/way/1196753219) |
| Open water | Frick Lake | water | 0.08 | 0% | -121.71088, 37.73099 | [way/43986015](https://www.openstreetmap.org/way/43986015) |
| Open water | Dry Lake | lake | 0.08 | 0% | -121.18333, 37.15143 | [way/70378912](https://www.openstreetmap.org/way/70378912) |
| Marsh | Stivers Lagoon Nature Area | marsh | 0.08 | 0% | -121.95795, 37.54461 | [way/156339306](https://www.openstreetmap.org/way/156339306) |
| Open water |  | water | 0.08 | 0% | -121.29654, 37.74833 | [way/184110571](https://www.openstreetmap.org/way/184110571) |
| Marsh |  | saltmarsh | 0.09 | 5% | -122.24178, 37.72271 | [way/1106230865](https://www.openstreetmap.org/way/1106230865) |
| Open water |  | water | 0.08 | 0% | -121.746, 38.28808 | [way/1365639163](https://www.openstreetmap.org/way/1365639163) |
| Open water |  | water | 0.08 | 0% | -121.82928, 38.28289 | [way/26715585](https://www.openstreetmap.org/way/26715585) |
| Open water | West Lake | lake | 0.08 | 0% | -121.5453, 38.66217 | [way/32521654](https://www.openstreetmap.org/way/32521654) |
| Open water |  | water | 0.08 | 0% | -121.30858, 38.35172 | [way/147943723](https://www.openstreetmap.org/way/147943723) |
| Open water |  | water | 0.08 | 0% | -121.29017, 38.35851 | [way/147945874](https://www.openstreetmap.org/way/147945874) |
| Marsh |  | saltmarsh | 0.08 | 0% | -122.50023, 38.08927 | [way/394876733](https://www.openstreetmap.org/way/394876733) |
| Open water |  | water | 0.08 | 0% | -122.40355, 38.22436 | [way/847032071](https://www.openstreetmap.org/way/847032071) |
| Open water | Lake Ralphine | reservoir | 0.08 | 0% | -122.66718, 38.45503 | [relation/17059710](https://www.openstreetmap.org/relation/17059710) |
| Open water |  | water | 0.08 | 0% | -121.04345, 37.09717 | [way/76122102](https://www.openstreetmap.org/way/76122102) |
| Open water |  | water | 0.08 | 6% | -121.8146, 38.02938 | [relation/20006131](https://www.openstreetmap.org/relation/20006131) |
| Open water | Borrow Pit Reclamation Ponds | water | 0.08 | 0% | -121.68353, 37.17763 | [way/50372564](https://www.openstreetmap.org/way/50372564) |
| Open water |  | water | 0.08 | 0% | -122.46677, 38.63585 | [way/43195465](https://www.openstreetmap.org/way/43195465) |
| Open water |  | lake | 0.08 | 0% | -121.09625, 38.49956 | [way/147944708](https://www.openstreetmap.org/way/147944708) |
| Open water |  | water | 0.08 | 0% | -121.60679, 38.09452 | [relation/1240923](https://www.openstreetmap.org/relation/1240923) |
| Marsh |  | marsh | 0.09 | 10% | -122.34471, 38.00353 | [way/27752077](https://www.openstreetmap.org/way/27752077) |
| Open water |  | water | 0.08 | 0% | -121.38092, 38.42594 | [way/37506556](https://www.openstreetmap.org/way/37506556) |
| Marsh |  | swamp | 0.08 | 0% | -122.87333, 38.02861 | [relation/20611427](https://www.openstreetmap.org/relation/20611427) |
| Open water | Mallard Lake | water | 0.08 | 0% | -121.29566, 38.11298 | [way/51805868](https://www.openstreetmap.org/way/51805868) |
| Open water |  | pond | 0.08 | 0% | -122.12196, 37.61588 | [relation/19051500](https://www.openstreetmap.org/relation/19051500) |
| Open water | Carson Creek Watershed Reservoir | reservoir | 0.08 | 0% | -121.05773, 38.63691 | [way/168542443](https://www.openstreetmap.org/way/168542443) |
| Open water | Searsville Lake | water | 0.08 | 0% | -122.23788, 37.40407 | [way/50372775](https://www.openstreetmap.org/way/50372775) |
| Open water |  | water | 0.08 | 0% | -121.10757, 38.50156 | [way/1154182892](https://www.openstreetmap.org/way/1154182892) |
| Open water |  | water | 0.08 | 0% | -122.49256, 38.10555 | [way/33066899](https://www.openstreetmap.org/way/33066899) |
| Open water |  | water | 0.08 | 0% | -121.36079, 38.01716 | [way/25866503](https://www.openstreetmap.org/way/25866503) |
| Open water |  | pond | 0.08 | 0% | -122.12161, 37.61207 | [relation/19051501](https://www.openstreetmap.org/relation/19051501) |
| Marsh |  | marsh | 0.08 | 0% | -121.29212, 38.31279 | [way/147943388](https://www.openstreetmap.org/way/147943388) |
| Open water |  | water | 0.08 | 0% | -122.40803, 37.27066 | [way/100844766](https://www.openstreetmap.org/way/100844766) |
| Marsh |  | marsh | 0.08 | 0% | -122.1023, 38.10294 | [way/1286888607](https://www.openstreetmap.org/way/1286888607) |
| Open water |  | pond | 0.08 | 0% | -122.58609, 38.19981 | [way/1109161088](https://www.openstreetmap.org/way/1109161088) |
| Open water |  | water | 0.08 | 0% | -121.99061, 37.41626 | [way/26027256](https://www.openstreetmap.org/way/26027256) |
| Open water |  | river | 0.08 | 0% | -122.00854, 38.19055 | [way/33725635](https://www.openstreetmap.org/way/33725635) |
| Open water | Lake Lagunitas | lake | 0.08 | 0% | -122.59545, 37.94637 | [way/28483037](https://www.openstreetmap.org/way/28483037) |
| Open water | Booze Lake | water | 0.08 | 0% | -121.51575, 37.22736 | [way/33383241](https://www.openstreetmap.org/way/33383241) |
| Open water |  | water | 0.07 | 0% | -122.27855, 38.16446 | [way/43195326](https://www.openstreetmap.org/way/43195326) |
| Open water |  | water | 0.07 | 0% | -121.14548, 38.27293 | [way/147943445](https://www.openstreetmap.org/way/147943445) |
| Open water |  | water | 0.07 | 0% | -122.41412, 38.4866 | [way/43194109](https://www.openstreetmap.org/way/43194109) |
| Open water | Crystal Lake | water | 0.07 | 0% | -122.77079, 37.95551 | [relation/90404](https://www.openstreetmap.org/relation/90404) |
| Open water | Pond 2 | water | 0.07 | 0% | -122.51166, 38.02867 | [way/372785823](https://www.openstreetmap.org/way/372785823) |
| Open water |  | reservoir | 0.07 | 0% | -122.09513, 37.76561 | [way/43985955](https://www.openstreetmap.org/way/43985955) |
| Open water |  | water | 0.07 | 0% | -122.49407, 37.96257 | [relation/3121832](https://www.openstreetmap.org/relation/3121832) |
| Open water |  | canal | 0.07 | 0% | -121.43596, 37.92935 | [way/82588628](https://www.openstreetmap.org/way/82588628) |
| Open water |  | basin | 0.07 | 0% | -121.66985, 38.59274 | [way/1347141882](https://www.openstreetmap.org/way/1347141882) |
| Open water |  | water | 0.07 | 0% | -121.05444, 37.20798 | [way/76124944](https://www.openstreetmap.org/way/76124944) |
| Open water |  | water | 0.07 | 0% | -122.61387, 38.62289 | [way/43192866](https://www.openstreetmap.org/way/43192866) |
| Open water |  | water | 0.07 | 0% | -122.37177, 38.15513 | [way/43195372](https://www.openstreetmap.org/way/43195372) |
| Open water |  | pond | 0.07 | 0% | -122.85529, 38.54977 | [way/847028654](https://www.openstreetmap.org/way/847028654) |
| Open water | Pear Slough | oxbow | 0.07 | 0% | -121.05378, 37.47262 | [relation/1210882](https://www.openstreetmap.org/relation/1210882) |
| Open water |  | water | 0.07 | 0% | -121.9848, 38.55738 | [way/145660269](https://www.openstreetmap.org/way/145660269) |
| Open water |  | pond | 0.07 | 0% | -122.90163, 38.05532 | [relation/3636834](https://www.openstreetmap.org/relation/3636834) |
| Open water | Lake Alhambra | lake | 0.07 | 0% | -121.79265, 38.00774 | [way/82589976](https://www.openstreetmap.org/way/82589976) |
| Open water |  | river | 0.07 | 0% | -122.19904, 37.73379 | [way/23250882](https://www.openstreetmap.org/way/23250882) |
| Open water |  | water | 0.07 | 0% | -122.31503, 37.12637 | [way/218809382](https://www.openstreetmap.org/way/218809382) |
| Open water |  | water | 0.07 | 0% | -121.81958, 37.65717 | [way/43986030](https://www.openstreetmap.org/way/43986030) |
| Marsh |  | saltmarsh | 0.07 | 0% | -122.27094, 38.08218 | [way/1185220381](https://www.openstreetmap.org/way/1185220381) |
| Open water |  | canal | 0.07 | 0% | -121.57056, 38.49857 | [way/744531809](https://www.openstreetmap.org/way/744531809) |
| Open water | Sunset Lake West | lake | 0.07 | 0% | -121.31991, 37.7902 | [way/562936326](https://www.openstreetmap.org/way/562936326) |
| Open water |  | reservoir | 0.07 | 0% | -121.09509, 37.50122 | [way/80678800](https://www.openstreetmap.org/way/80678800) |
| Open water | Herons Beak Pond | water | 0.07 | 0% | -122.54114, 38.09121 | [way/355605403](https://www.openstreetmap.org/way/355605403) |
| Open water |  | canal | 0.08 | 7% | -122.39872, 37.64457 | [way/764152299](https://www.openstreetmap.org/way/764152299) |
| Marsh |  | marsh | 0.07 | 0% | -121.17526, 37.67253 | [way/1422562330](https://www.openstreetmap.org/way/1422562330) |
| Marsh |  | marsh | 0.13 | 45% | -121.56505, 38.06921 | [way/82589580](https://www.openstreetmap.org/way/82589580) |
| Marsh | Main Marsh | marsh | 0.07 | 0% | -122.08847, 37.55491 | [way/28308428](https://www.openstreetmap.org/way/28308428) |
| Open water |  | pond | 0.07 | 0% | -121.31618, 38.53357 | [way/972496408](https://www.openstreetmap.org/way/972496408) |
| Open water |  | pond | 0.07 | 0% | -122.8656, 38.57948 | [way/238064639](https://www.openstreetmap.org/way/238064639) |
| Open water |  | water | 0.07 | 0% | -121.71414, 38.05297 | [relation/19770486](https://www.openstreetmap.org/relation/19770486) |
| Open water | North Lake | lake | 0.07 | 0% | -121.3671, 38.00814 | [way/25862812](https://www.openstreetmap.org/way/25862812) |
| Open water |  | wastewater | 0.07 | 0% | -121.78876, 38.38645 | [way/1308033001](https://www.openstreetmap.org/way/1308033001) |
| Open water | Pelican Lake | water | 0.07 | 0% | -122.77524, 37.95015 | [way/31974525](https://www.openstreetmap.org/way/31974525) |
| Open water |  | pond | 0.07 | 0% | -122.73392, 38.35479 | [way/903252983](https://www.openstreetmap.org/way/903252983) |
| Open water | Duvall Lake | reservoir | 0.07 | 0% | -122.47326, 38.64323 | [way/43202494](https://www.openstreetmap.org/way/43202494) |
| Open water | Peacock Lagoon | water | 0.07 | 0% | -122.47019, 37.98626 | [relation/3121889](https://www.openstreetmap.org/relation/3121889) |
| Open water |  | water | 0.07 | 0% | -122.40557, 37.2668 | [way/100844516](https://www.openstreetmap.org/way/100844516) |
| Marsh |  | marsh | 0.07 | 0% | -122.40316, 37.25327 | [way/100844923](https://www.openstreetmap.org/way/100844923) |
| Open water | Lake Henne | reservoir | 0.07 | 0% | -122.46225, 38.58807 | [way/186853816](https://www.openstreetmap.org/way/186853816) |
| Open water |  | canal | 0.07 | 0% | -121.60665, 38.35162 | [way/737092020](https://www.openstreetmap.org/way/737092020) |
| Marsh |  | saltmarsh | 0.07 | 0% | -122.5079, 38.01946 | [way/1018256975](https://www.openstreetmap.org/way/1018256975) |
| Open water |  | wastewater | 0.07 | 0% | -121.78889, 38.38468 | [way/1308032999](https://www.openstreetmap.org/way/1308032999) |
| Open water |  | water | 0.07 | 0% | -121.28899, 38.34925 | [way/147946883](https://www.openstreetmap.org/way/147946883) |
| Open water |  | harbour | 0.07 | 0% | -121.58961, 38.14938 | [way/1545944708](https://www.openstreetmap.org/way/1545944708) |
| Open water |  | wastewater | 0.07 | 0% | -121.79296, 38.38458 | [way/1308033000](https://www.openstreetmap.org/way/1308033000) |
| Open water |  | wastewater | 0.07 | 0% | -121.79292, 38.38636 | [way/1308033002](https://www.openstreetmap.org/way/1308033002) |
| Open water |  | water | 0.07 | 0% | -121.47241, 38.42129 | [way/37395034](https://www.openstreetmap.org/way/37395034) |
| Open water |  | wastewater | 0.07 | 0% | -121.78864, 38.3829 | [way/1307971990](https://www.openstreetmap.org/way/1307971990) |
| Open water |  | oxbow | 0.07 | 0% | -121.04963, 37.46594 | [way/80678714](https://www.openstreetmap.org/way/80678714) |
| Marsh |  | marsh | 0.07 | 0% | -121.43702, 38.26223 | [way/1561238222](https://www.openstreetmap.org/way/1561238222) |
| Open water |  | water | 0.07 | 0% | -121.83252, 37.66526 | [way/43985961](https://www.openstreetmap.org/way/43985961) |
| Open water |  | water | 0.07 | 0% | -122.57218, 38.22097 | [way/1518655896](https://www.openstreetmap.org/way/1518655896) |
| Open water |  | water | 0.07 | 0% | -121.27796, 37.68527 | [way/446562201](https://www.openstreetmap.org/way/446562201) |
| Open water |  | water | 0.07 | 0% | -121.10757, 38.61608 | [way/147946608](https://www.openstreetmap.org/way/147946608) |
| Marsh | Casey Forebay | saltmarsh | 0.07 | 0% | -122.09794, 37.43452 | [way/38169183](https://www.openstreetmap.org/way/38169183) |
| Marsh |  | marsh | 0.07 | 0% | -121.1875, 37.66067 | [relation/19139229](https://www.openstreetmap.org/relation/19139229) |
| Open water |  | water | 0.07 | 0% | -121.57241, 38.57242 | [way/32500288](https://www.openstreetmap.org/way/32500288) |
| Open water |  | wastewater | 0.07 | 0% | -121.79302, 38.38294 | [way/1307971989](https://www.openstreetmap.org/way/1307971989) |
| Open water |  | canal | 0.07 | 0% | -121.61262, 38.3376 | [way/737745638](https://www.openstreetmap.org/way/737745638) |
| Open water |  | pond | 0.07 | 0% | -121.82487, 38.30616 | [way/121200854](https://www.openstreetmap.org/way/121200854) |
| Open water |  | water | 0.07 | 0% | -122.80099, 38.51997 | [way/493526855](https://www.openstreetmap.org/way/493526855) |
| Open water |  | lake | 0.07 | 0% | -121.69922, 38.18786 | [way/232050029](https://www.openstreetmap.org/way/232050029) |
| Open water | Don Castro Lake | water | 0.07 | 0% | -122.05152, 37.69086 | [way/43985960](https://www.openstreetmap.org/way/43985960) |
| Open water |  | lagoon | 0.07 | 0% | -122.24684, 37.72591 | [way/4896562](https://www.openstreetmap.org/way/4896562) |
| Marsh |  | saltmarsh | 0.09 | 30% | -122.08149, 37.45002 | [way/1202271000](https://www.openstreetmap.org/way/1202271000) |
| Open water |  | wastewater | 0.07 | 0% | -121.78871, 38.38112 | [way/1307971986](https://www.openstreetmap.org/way/1307971986) |
| Open water |  | reservoir | 0.06 | 0% | -121.57894, 38.5419 | [relation/19536](https://www.openstreetmap.org/relation/19536) |
| Open water |  | water | 0.06 | 0% | -121.72326, 38.64264 | [way/33829215](https://www.openstreetmap.org/way/33829215) |
| Open water |  | wastewater | 0.06 | 0% | -122.81513, 38.53818 | [way/455244019](https://www.openstreetmap.org/way/455244019) |
| Open water |  | fishpond | 0.06 | 0% | -121.70192, 38.58579 | [relation/5956189](https://www.openstreetmap.org/relation/5956189) |
| Open water |  | water | 0.06 | 0% | -122.37923, 38.56029 | [way/43195636](https://www.openstreetmap.org/way/43195636) |
| Open water | Pond 1 | water | 0.06 | 0% | -122.51555, 38.02736 | [relation/5544149](https://www.openstreetmap.org/relation/5544149) |
| Open water |  | water | 0.06 | 0% | -122.52373, 37.94036 | [way/23791812](https://www.openstreetmap.org/way/23791812) |
| Open water |  | water | 0.06 | 0% | -121.98333, 37.41646 | [way/26380086](https://www.openstreetmap.org/way/26380086) |
| Marsh | Main Marsh | marsh | 0.06 | 0% | -122.09096, 37.55534 | [way/28308421](https://www.openstreetmap.org/way/28308421) |
| Open water |  | wastewater | 0.06 | 0% | -121.79309, 38.38114 | [way/1307971988](https://www.openstreetmap.org/way/1307971988) |
| Open water |  | water | 0.06 | 0% | -121.25338, 38.12198 | [way/184370664](https://www.openstreetmap.org/way/184370664) |
| Open water |  | water | 0.06 | 0% | -122.40908, 37.95613 | [way/35441448](https://www.openstreetmap.org/way/35441448) |
| Open water |  | lake | 0.06 | 0% | -121.3347, 37.80408 | [way/532169747](https://www.openstreetmap.org/way/532169747) |
| Open water | Ogier Ponds No. 1 | water | 0.06 | 0% | -121.68848, 37.17752 | [way/50372566](https://www.openstreetmap.org/way/50372566) |
| Marsh |  | marsh | 0.06 | 0% | -122.29544, 37.83136 | [way/232666988](https://www.openstreetmap.org/way/232666988) |
| Open water | Stonegate Lake | lake | 0.06 | 0% | -121.78979, 38.55232 | [relation/10361109](https://www.openstreetmap.org/relation/10361109) |
| Open water | Duck Bill Pond | water | 0.06 | 0% | -122.55184, 38.09555 | [way/355605300](https://www.openstreetmap.org/way/355605300) |
| Open water |  | water | 0.06 | 0% | -122.3901, 38.15212 | [way/43195385](https://www.openstreetmap.org/way/43195385) |
| Open water | Shiloh Lake | lake | 0.06 | 0% | -122.73366, 38.54439 | [relation/14972607](https://www.openstreetmap.org/relation/14972607) |
| Open water | Guadalupe Ponds | water | 0.06 | 0% | -121.86791, 37.25648 | [way/50418915](https://www.openstreetmap.org/way/50418915) |
| Open water | Lakeshore Park Lake | water | 0.06 | 0% | -122.03608, 37.55372 | [relation/55787](https://www.openstreetmap.org/relation/55787) |
| Marsh |  | marsh | 0.06 | 0% | -122.28578, 38.23503 | [way/117047307](https://www.openstreetmap.org/way/117047307) |
| Open water |  | river | 0.08 | 24% | -121.5825, 37.80395 | [way/172600432](https://www.openstreetmap.org/way/172600432) |
| Open water |  | canal | 0.06 | 0% | -121.40884, 38.11043 | [way/184368596](https://www.openstreetmap.org/way/184368596) |
| Open water |  | basin | 0.06 | 0% | -122.23218, 37.54095 | [way/620218969](https://www.openstreetmap.org/way/620218969) |
| Intertidal flats | Crissy Marsh | tidalflat | 0.06 | 0% | -122.45688, 37.80464 | [relation/12622483](https://www.openstreetmap.org/relation/12622483) |
| Marsh |  | marsh | 0.06 | 3% | -121.56134, 37.94583 | [way/82589477](https://www.openstreetmap.org/way/82589477) |
| Marsh |  | saltmarsh | 0.06 | 0% | -122.5042, 38.11244 | [way/1109874344](https://www.openstreetmap.org/way/1109874344) |
| Open water |  | water | 0.06 | 0% | -122.56547, 38.32382 | [way/29426597](https://www.openstreetmap.org/way/29426597) |
| Open water |  | fishpond | 0.06 | 0% | -121.7036, 38.5858 | [relation/5956190](https://www.openstreetmap.org/relation/5956190) |
| Marsh |  | saltmarsh | 0.06 | 0% | -122.51906, 38.06568 | [way/1196884820](https://www.openstreetmap.org/way/1196884820) |
| Intertidal flats |  | tidalflat | 0.06 | 0% | -121.94005, 37.45439 | [relation/10988993](https://www.openstreetmap.org/relation/10988993) |
| Open water |  | water | 0.06 | 0% | -121.6497, 37.94334 | [relation/15788812](https://www.openstreetmap.org/relation/15788812) |
| Open water |  | basin | 0.06 | 0% | -121.86658, 37.57294 | [way/1284557172](https://www.openstreetmap.org/way/1284557172) |
| Open water |  | pond | 0.06 | 0% | -121.35403, 37.80068 | [way/1192487730](https://www.openstreetmap.org/way/1192487730) |
| Open water |  | water | 0.06 | 0% | -121.51201, 38.26193 | [way/1346170587](https://www.openstreetmap.org/way/1346170587) |
| Open water |  | water | 0.06 | 0% | -122.55815, 38.15789 | [way/33285733](https://www.openstreetmap.org/way/33285733) |
| Open water |  | water | 0.06 | 0% | -121.25043, 38.51953 | [way/147941856](https://www.openstreetmap.org/way/147941856) |
| Open water |  | basin | 0.06 | 0% | -121.86661, 37.56593 | [way/1284557174](https://www.openstreetmap.org/way/1284557174) |
| Open water |  | water | 0.06 | 0% | -122.24438, 37.74046 | [way/28221950](https://www.openstreetmap.org/way/28221950) |
| Open water |  | basin | 0.06 | 0% | -122.02492, 37.4246 | [way/329406802](https://www.openstreetmap.org/way/329406802) |
| Marsh |  | marsh | 0.06 | 0% | -121.46303, 37.90464 | [way/82588696](https://www.openstreetmap.org/way/82588696) |
| Marsh |  | marsh | 0.06 | 0% | -121.05518, 37.50648 | [way/80679669](https://www.openstreetmap.org/way/80679669) |
| Open water |  | canal | 0.06 | 0% | -121.02578, 37.09746 | [way/76090589](https://www.openstreetmap.org/way/76090589) |
| Salt ponds |  | salt_pond | 0.06 | 0% | -122.03339, 37.51627 | [way/1323723759](https://www.openstreetmap.org/way/1323723759) |
| Marsh | Tule Ponds at Tyson Lagoon | marsh | 0.06 | 0% | -121.97519, 37.5588 | [way/738056178](https://www.openstreetmap.org/way/738056178) |
| Open water | Phoenix Lake | reservoir | 0.06 | 0% | -122.5768, 37.95402 | [way/28548007](https://www.openstreetmap.org/way/28548007) |
| Open water |  | basin | 0.06 | 0% | -121.77612, 37.67379 | [way/1126830233](https://www.openstreetmap.org/way/1126830233) |
| Open water |  | water | 0.06 | 0% | -121.52195, 38.42942 | [way/147942440](https://www.openstreetmap.org/way/147942440) |
| Open water |  | pond | 0.06 | 0% | -121.97613, 38.43979 | [way/1281288221](https://www.openstreetmap.org/way/1281288221) |
| Open water |  | river | 0.06 | 0% | -122.94822, 38.31308 | [way/311574379](https://www.openstreetmap.org/way/311574379) |
| Open water |  | water | 0.06 | 0% | -121.47633, 38.42304 | [way/37394998](https://www.openstreetmap.org/way/37394998) |
| Marsh |  | marsh | 0.06 | 3% | -122.29422, 38.0147 | [way/123074847](https://www.openstreetmap.org/way/123074847) |
| Open water |  | water | 0.06 | 0% | -121.48298, 38.02972 | [way/82588758](https://www.openstreetmap.org/way/82588758) |
| Open water |  | water | 0.06 | 0% | -121.28201, 38.36005 | [way/147943858](https://www.openstreetmap.org/way/147943858) |
| Open water |  | water | 0.06 | 0% | -122.86608, 38.41637 | [way/33001750](https://www.openstreetmap.org/way/33001750) |
| Marsh |  | marsh | 0.11 | 48% | -121.53144, 37.98381 | [way/82588638](https://www.openstreetmap.org/way/82588638) |
| Open water |  | river | 0.06 | 0% | -121.4605, 38.26632 | [way/1561450104](https://www.openstreetmap.org/way/1561450104) |
| Open water |  | water | 0.06 | 0% | -121.69229, 37.83819 | [way/35566639](https://www.openstreetmap.org/way/35566639) |
| Open water |  | water | 0.06 | 0% | -121.29603, 37.74504 | [way/82589458](https://www.openstreetmap.org/way/82589458) |
| Open water |  | water | 0.06 | 0% | -121.81425, 37.6644 | [way/43985976](https://www.openstreetmap.org/way/43985976) |
| Open water |  | reservoir | 0.06 | 0% | -121.06442, 38.02001 | [way/332359481](https://www.openstreetmap.org/way/332359481) |
| Open water |  | water | 0.06 | 0% | -122.50379, 38.07789 | [way/392384315](https://www.openstreetmap.org/way/392384315) |
| Open water |  | pond | 0.06 | 0% | -121.99274, 38.20908 | [way/1278279380](https://www.openstreetmap.org/way/1278279380) |
| Open water | Canyon Lake | water | 0.06 | 0% | -121.94701, 37.78452 | [relation/1738252](https://www.openstreetmap.org/relation/1738252) |
| Open water |  | water | 0.06 | 0% | -121.60251, 37.8054 | [way/82590785](https://www.openstreetmap.org/way/82590785) |
| Open water | Five Mile Slough | slough | 0.06 | 0% | -121.36229, 38.01388 | [way/480474963](https://www.openstreetmap.org/way/480474963) |
| Open water |  | lake | 0.06 | 0% | -121.51126, 38.66434 | [relation/15330685](https://www.openstreetmap.org/relation/15330685) |
| Open water |  | basin | 0.06 | 0% | -121.43847, 37.6754 | [way/413701611](https://www.openstreetmap.org/way/413701611) |
| Marsh |  | marsh | 0.10 | 45% | -121.62343, 38.00859 | [way/82588612](https://www.openstreetmap.org/way/82588612) |
| Marsh |  | marsh | 0.06 | 0% | -121.80136, 38.25638 | [way/1364886982](https://www.openstreetmap.org/way/1364886982) |
| Open water |  | lake | 0.06 | 0% | -121.15468, 37.46275 | [way/145075125](https://www.openstreetmap.org/way/145075125) |
| Open water |  | water | 0.06 | 0% | -121.45709, 38.44768 | [way/147942346](https://www.openstreetmap.org/way/147942346) |
| Open water |  | water | 0.06 | 0% | -121.53055, 37.32696 | [way/27714252](https://www.openstreetmap.org/way/27714252) |
| Open water |  | reservoir | 0.06 | 0% | -121.18609, 37.53259 | [relation/6638231](https://www.openstreetmap.org/relation/6638231) |
| Open water | IPC Basin | basin | 0.06 | 0% | -121.4971, 37.73233 | [way/1419580890](https://www.openstreetmap.org/way/1419580890) |
| Open water |  | water | 0.06 | 0% | -122.10776, 37.32025 | [way/69546037](https://www.openstreetmap.org/way/69546037) |
| Open water | Blue Heron Lake | lake | 0.06 | 0% | -122.47523, 37.76922 | [relation/12908](https://www.openstreetmap.org/relation/12908) |
| Open water | Martinez Reservoir | reservoir | 0.06 | 0% | -122.10754, 38.00942 | [way/33106468](https://www.openstreetmap.org/way/33106468) |
| Open water |  | water | 0.06 | 0% | -122.80286, 38.51702 | [way/493526854](https://www.openstreetmap.org/way/493526854) |
| Marsh |  | marsh | 0.06 | 0% | -122.07339, 38.01049 | [way/123075199](https://www.openstreetmap.org/way/123075199) |
| Open water |  | reservoir | 0.06 | 0% | -121.71316, 38.48957 | [way/402285909](https://www.openstreetmap.org/way/402285909) |
| Open water |  | wastewater | 0.06 | 2% | -121.41788, 37.77455 | [way/82590285](https://www.openstreetmap.org/way/82590285) |
| Open water |  | water | 0.06 | 0% | -121.99734, 37.56461 | [way/38197713](https://www.openstreetmap.org/way/38197713) |
| Open water |  | pond | 0.06 | 0% | -122.11907, 37.61261 | [way/1381850977](https://www.openstreetmap.org/way/1381850977) |
| Open water |  | water | 0.06 | 0% | -121.15251, 37.89057 | [relation/4046493](https://www.openstreetmap.org/relation/4046493) |
| Open water |  | river | 0.06 | 0% | -122.29984, 38.21265 | [way/1497424550](https://www.openstreetmap.org/way/1497424550) |
| Open water |  | water | 0.06 | 0% | -122.35967, 38.1687 | [way/43194980](https://www.openstreetmap.org/way/43194980) |
| Open water |  | pond | 0.05 | 0% | -121.11716, 38.49518 | [relation/19481890](https://www.openstreetmap.org/relation/19481890) |
| Open water |  | water | 0.06 | 3% | -121.88561, 38.1017 | [way/1286433031](https://www.openstreetmap.org/way/1286433031) |
| Open water |  | water | 0.05 | 0% | -122.22159, 38.36096 | [way/43194375](https://www.openstreetmap.org/way/43194375) |
| Marsh |  | saltmarsh | 0.05 | 0% | -122.2207, 37.70955 | [way/1086397753](https://www.openstreetmap.org/way/1086397753) |
| Open water |  | basin | 0.05 | 0% | -122.06932, 38.03242 | [way/602341004](https://www.openstreetmap.org/way/602341004) |
| Open water |  | water | 0.05 | 0% | -121.28691, 38.24549 | [way/1462272644](https://www.openstreetmap.org/way/1462272644) |
| Open water |  | water | 0.05 | 0% | -122.28515, 38.17836 | [way/1201187261](https://www.openstreetmap.org/way/1201187261) |
| Open water |  | river | 0.05 | 0% | -121.93675, 37.11965 | [way/1277976731](https://www.openstreetmap.org/way/1277976731) |
| Open water |  | reservoir | 0.05 | 0% | -121.98191, 38.04742 | [way/460260817](https://www.openstreetmap.org/way/460260817) |
| Marsh |  | saltmarsh | 0.05 | 0% | -122.10438, 37.45689 | [way/1141834128](https://www.openstreetmap.org/way/1141834128) |
| Open water |  | water | 0.05 | 0% | -121.71227, 38.06258 | [way/1446044234](https://www.openstreetmap.org/way/1446044234) |
| Marsh |  | marsh | 0.06 | 12% | -121.56126, 37.94348 | [way/82590762](https://www.openstreetmap.org/way/82590762) |
| Marsh |  | marsh | 0.05 | 0% | -121.48461, 37.89506 | [way/82590547](https://www.openstreetmap.org/way/82590547) |
| Open water |  | water | 0.05 | 0% | -122.52768, 38.10153 | [way/953894746](https://www.openstreetmap.org/way/953894746) |
| Open water |  | water | 0.05 | 0% | -122.10352, 38.02694 | [way/465297636](https://www.openstreetmap.org/way/465297636) |
| Open water | Sunset Lake East | lake | 0.05 | 0% | -121.31495, 37.78926 | [way/184370314](https://www.openstreetmap.org/way/184370314) |
| Open water |  | canal | 0.05 | 0% | -121.57404, 38.50428 | [way/744513196](https://www.openstreetmap.org/way/744513196) |
| Marsh |  | marsh | 0.05 | 0% | -121.47567, 37.89857 | [way/82590552](https://www.openstreetmap.org/way/82590552) |
| Open water | Pomponio Reservoir | reservoir | 0.05 | 0% | -122.31201, 37.28865 | [way/100844624](https://www.openstreetmap.org/way/100844624) |
| Open water |  | basin | 0.05 | 0% | -121.24201, 37.91387 | [way/1562455035](https://www.openstreetmap.org/way/1562455035) |
| Open water | Fern Lake | reservoir | 0.05 | 0% | -122.53356, 38.34486 | [way/33292964](https://www.openstreetmap.org/way/33292964) |
| Open water | Bel Marin Keys Dredged Material Management Site | basin | 0.05 | 0% | -122.53262, 38.07855 | [way/398834159](https://www.openstreetmap.org/way/398834159) |
| Open water |  | reservoir | 0.05 | 0% | -121.53637, 37.70583 | [way/1581634289](https://www.openstreetmap.org/way/1581634289) |
| Marsh |  | saltmarsh | 0.05 | 0% | -122.49606, 37.92224 | [relation/17772071](https://www.openstreetmap.org/relation/17772071) |
| Marsh |  | marsh | 0.05 | 0% | -122.25411, 38.14141 | [way/1521074461](https://www.openstreetmap.org/way/1521074461) |
| Open water |  | water | 0.05 | 0% | -122.66094, 38.62586 | [way/1083787027](https://www.openstreetmap.org/way/1083787027) |
| Open water | Bass Lake | pond | 0.05 | 0% | -122.76415, 37.95071 | [way/31974415](https://www.openstreetmap.org/way/31974415) |
| Open water |  | basin | 0.05 | 0% | -121.86847, 37.57724 | [way/1284557347](https://www.openstreetmap.org/way/1284557347) |
| Open water | Marina Channel | water | 0.06 | 8% | -121.88674, 38.03759 | [way/43950601](https://www.openstreetmap.org/way/43950601) |
| Marsh |  | marsh | 0.08 | 37% | -121.61968, 38.01084 | [way/82590286](https://www.openstreetmap.org/way/82590286) |
| Open water | Lake Kittredge | reservoir | 0.05 | 0% | -122.01712, 37.19048 | [way/50372551](https://www.openstreetmap.org/way/50372551) |
| Open water |  | basin | 0.05 | 0% | -121.27782, 38.0325 | [way/1180352409](https://www.openstreetmap.org/way/1180352409) |
| Open water | Shortline Lake | reservoir | 0.05 | 0% | -121.38942, 38.43369 | [relation/173222](https://www.openstreetmap.org/relation/173222) |
| Open water |  | water | 0.05 | 0% | -121.6181, 37.9222 | [way/172600444](https://www.openstreetmap.org/way/172600444) |
| Marsh |  | marsh | 0.05 | 0% | -121.80905, 38.02613 | [relation/20006132](https://www.openstreetmap.org/relation/20006132) |
| Open water |  | reservoir | 0.05 | 0% | -121.38875, 38.09051 | [way/320109448](https://www.openstreetmap.org/way/320109448) |
| Open water |  | wastewater | 0.05 | 0% | -121.80739, 38.39198 | [way/1289239151](https://www.openstreetmap.org/way/1289239151) |
| Open water |  | water | 0.05 | 0% | -121.75357, 37.93546 | [way/82590172](https://www.openstreetmap.org/way/82590172) |
| Open water |  | water | 0.05 | 0% | -121.70152, 38.38995 | [way/1214433393](https://www.openstreetmap.org/way/1214433393) |
| Open water | Coit Lake | water | 0.05 | 0% | -121.42679, 37.13649 | [way/23983488](https://www.openstreetmap.org/way/23983488) |
| Open water |  | pond | 0.05 | 0% | -122.44017, 38.18779 | [way/1109741607](https://www.openstreetmap.org/way/1109741607) |
| Open water |  | reservoir | 0.05 | 0% | -122.6812, 38.64617 | [way/1451706042](https://www.openstreetmap.org/way/1451706042) |
| Open water |  | water | 0.05 | 0% | -121.29345, 37.77303 | [way/25056805](https://www.openstreetmap.org/way/25056805) |
| Open water |  | water | 0.05 | 2% | -122.49109, 37.9629 | [way/444852322](https://www.openstreetmap.org/way/444852322) |
| Open water | Deer Lake | reservoir | 0.05 | 0% | -122.47337, 38.59655 | [way/29466474](https://www.openstreetmap.org/way/29466474) |
| Open water |  | water | 0.05 | 0% | -122.37624, 38.15186 | [way/43195400](https://www.openstreetmap.org/way/43195400) |
| Open water | Sandy Wool Lake | reservoir | 0.05 | 0% | -121.86257, 37.45508 | [way/50372829](https://www.openstreetmap.org/way/50372829) |
| Open water |  | water | 0.05 | 0% | -121.45063, 38.4499 | [way/147942182](https://www.openstreetmap.org/way/147942182) |
| Marsh |  | marsh | 0.05 | 0% | -122.87329, 38.02446 | [relation/20611426](https://www.openstreetmap.org/relation/20611426) |
| Open water | Effluent pond | pond | 0.05 | 0% | -122.43274, 38.57968 | [way/186853815](https://www.openstreetmap.org/way/186853815) |
| Open water |  | oxbow | 0.05 | 0% | -121.11139, 37.54227 | [way/80679497](https://www.openstreetmap.org/way/80679497) |
| Open water |  | reservoir | 0.05 | 0% | -121.42367, 37.76789 | [way/82588771](https://www.openstreetmap.org/way/82588771) |
| Open water |  | water | 0.05 | 0% | -121.99146, 37.56984 | [way/155212198](https://www.openstreetmap.org/way/155212198) |
| Open water |  | stream | 0.05 | 0% | -121.39174, 38.4303 | [way/1382571980](https://www.openstreetmap.org/way/1382571980) |
| Open water |  | canal | 0.05 | 7% | -121.51685, 37.78623 | [way/82590419](https://www.openstreetmap.org/way/82590419) |
| Salt ponds |  | salt_pond | 0.05 | 3% | -122.1998, 37.50524 | [way/1180377775](https://www.openstreetmap.org/way/1180377775) |
| Marsh |  | marsh | 0.05 | 12% | -121.6688, 38.09259 | [way/82590959](https://www.openstreetmap.org/way/82590959) |
| Marsh |  | marsh | 0.07 | 40% | -121.77491, 38.02954 | [way/157804487](https://www.openstreetmap.org/way/157804487) |
| Marsh |  | marsh | 0.07 | 38% | -121.44357, 38.0082 | [way/82590025](https://www.openstreetmap.org/way/82590025) |
| Open water | Mission Creek | river | 0.06 | 34% | -122.3942, 37.77366 | [way/579720319](https://www.openstreetmap.org/way/579720319) |
| Open water |  | water | 0.06 | 38% | -121.72705, 38.29129 | [way/1365784244](https://www.openstreetmap.org/way/1365784244) |
| Marsh |  | marsh | 0.05 | 33% | -121.62551, 38.04941 | [way/82591146](https://www.openstreetmap.org/way/82591146) |
| Marsh |  | marsh | 0.06 | 47% | -121.4683, 38.07583 | [way/82589920](https://www.openstreetmap.org/way/82589920) |
| Marsh |  | marsh | 0.06 | 48% | -121.62974, 38.04808 | [way/82590823](https://www.openstreetmap.org/way/82590823) |

## Islands the mesh treats as water (37)

Mapped islands with half or more of their land inside the mesh's triangles: its water flows over them.

| Name | Area, km² | In the mesh | Where (lon, lat) | OSM |
|---|---|---|---|---|
| Red Rock Island | 0.03 | 70% | -122.43091, 37.92913 | [relation/11730820](https://www.openstreetmap.org/relation/11730820) |
| West Marin Island | 0.01 | 50% | -122.47277, 37.96589 | [way/161075090](https://www.openstreetmap.org/way/161075090) |
| Bird Island | 0.01 | 100% | -122.53698, 37.82404 | [way/40500791](https://www.openstreetmap.org/way/40500791) |
| Stormy Stack | 0.01 | 100% | -122.78514, 37.94714 | [way/40500793](https://www.openstreetmap.org/way/40500793) |
| East Brother Island | 0.00 | 80% | -122.43337, 37.96329 | [way/161075091](https://www.openstreetmap.org/way/161075091) |
| West Brother Island | 0.00 | 100% | -122.43521, 37.96275 | [way/161075092](https://www.openstreetmap.org/way/161075092) |
|  | 0.00 | 93% | -121.99196, 38.08044 | [way/664714465](https://www.openstreetmap.org/way/664714465) |
|  | 0.00 | 100% | -122.49736, 37.66716 | [way/40500805](https://www.openstreetmap.org/way/40500805) |
|  | 0.00 | 100% | -122.96349, 37.99 | [way/934994250](https://www.openstreetmap.org/way/934994250) |
|  | 0.00 | 100% | -121.97836, 38.07301 | [way/664704259](https://www.openstreetmap.org/way/664704259) |
|  | 0.00 | 100% | -122.50407, 37.87595 | [way/1309570143](https://www.openstreetmap.org/way/1309570143) |
|  | 0.00 | 100% | -122.51748, 37.78035 | [way/969197374](https://www.openstreetmap.org/way/969197374) |
|  | 0.00 | 100% | -122.9654, 37.98914 | [way/934994253](https://www.openstreetmap.org/way/934994253) |
| Seal Rocks | 0.00 | 100% | -122.5165, 37.77836 | [way/969197373](https://www.openstreetmap.org/way/969197373) |
|  | 0.00 | 100% | -121.99161, 38.08107 | [way/664714464](https://www.openstreetmap.org/way/664714464) |
|  | 0.00 | 100% | -122.51477, 37.77967 | [way/969197371](https://www.openstreetmap.org/way/969197371) |
| Bird Island | 0.00 | 100% | -122.35925, 37.89576 | [way/157449982](https://www.openstreetmap.org/way/157449982) |
|  | 0.00 | 100% | -122.78683, 37.94902 | [way/275414188](https://www.openstreetmap.org/way/275414188) |
| Seal Rocks | 0.00 | 100% | -122.51571, 37.77818 | [way/969197372](https://www.openstreetmap.org/way/969197372) |
|  | 0.00 | 100% | -122.96497, 37.9896 | [way/934994252](https://www.openstreetmap.org/way/934994252) |
| Rat Rock Island | 0.00 | 100% | -122.46201, 38.00436 | [way/38226380](https://www.openstreetmap.org/way/38226380) |
| Lobos Rock | 0.00 | 100% | -122.51047, 37.78715 | [way/969197375](https://www.openstreetmap.org/way/969197375) |
| Chimney Rock | 0.00 | 100% | -122.96375, 37.98974 | [way/934994251](https://www.openstreetmap.org/way/934994251) |
|  | 0.00 | 87% | -122.51397, 37.78257 | [way/969211340](https://www.openstreetmap.org/way/969211340) |
|  | 0.00 | 100% | -122.81563, 37.98799 | [way/1223097223](https://www.openstreetmap.org/way/1223097223) |
| Point Blunt Rock | 0.00 | 100% | -122.41822, 37.8526 | [way/1176577345](https://www.openstreetmap.org/way/1176577345) |
|  | 0.00 | 100% | -122.41842, 37.85361 | [way/1176577344](https://www.openstreetmap.org/way/1176577344) |
| Mile Rock | 0.00 | 100% | -122.51034, 37.79276 | [way/32289180](https://www.openstreetmap.org/way/32289180) |
|  | 0.00 | 100% | -122.81574, 37.98781 | [way/1223097222](https://www.openstreetmap.org/way/1223097222) |
|  | 0.00 | 100% | -122.36493, 37.80748 | [way/1224029688](https://www.openstreetmap.org/way/1224029688) |
| Black Head Rock | 0.00 | 100% | -122.50783, 37.7884 | [way/61009342](https://www.openstreetmap.org/way/61009342) |
|  | 0.00 | 100% | -122.36511, 37.80756 | [way/1224029687](https://www.openstreetmap.org/way/1224029687) |
| Pyramid Rock | 0.00 | 100% | -122.50675, 37.78945 | [way/32289185](https://www.openstreetmap.org/way/32289185) |
| Little Mile Rock | 0.00 | 100% | -122.50984, 37.79252 | [way/32289183](https://www.openstreetmap.org/way/32289183) |
|  | 0.00 | 100% | -122.50665, 37.78948 | [way/61009327](https://www.openstreetmap.org/way/61009327) |
|  | 0.00 | 100% | -122.96593, 37.9894 | [way/934994254](https://www.openstreetmap.org/way/934994254) |
|  | 0.00 | 100% | -122.36346, 37.80744 | [way/1224029690](https://www.openstreetmap.org/way/1224029690) |

## The sea inside the coastline

OpenStreetMap maps the Bay and its tidal arms as sea, bounded by its coastline (715 ways here), not as water
areas. Points every 100 m within 3 km of it, in the meshes' box
(-122.970, 37.080, -121.771, 38.499), are sea or land by which side of the nearest coastline they lie.

| | km² |
|---|---|
| Sea near the coast | 1,417.88 |
| Covered by a reach | 1,151.07 |
| Not covered | 266.81 |
| Land inside the mesh (behind the coastline and in no mapped open water) | 28.82 |

### Sea no reach covers, pieces of 5 ha or more (89)

| Area, km² | Where (lon, lat) |
|---|---|
| 191.99 | -122.43876, 37.35354 |
| 28.60 | -122.90555, 38.16468 |
| 10.93 | -122.96191, 38.14222 |
| 9.04 | -122.93273, 38.05261 |
| 4.22 | -122.67962, 37.91879 |
| 0.56 | -121.97059, 37.45553 |
| 0.52 | -122.40446, 38.14521 |
| 0.45 | -121.78, 38.02128 |
| 0.24 | -122.3973, 37.96443 |
| 0.23 | -122.93254, 38.08821 |
| 0.21 | -122.9676, 38.31339 |
| 0.20 | -122.34613, 37.58798 |
| 0.19 | -122.96805, 38.19918 |
| 0.19 | -122.96967, 38.25001 |
| 0.16 | -122.22015, 37.49645 |
| 0.16 | -122.42392, 37.8084 |
| 0.16 | -121.78857, 38.05307 |
| 0.15 | -121.99422, 37.46864 |
| 0.15 | -122.4979, 37.97178 |
| 0.15 | -121.78832, 38.03293 |
| 0.14 | -122.13505, 37.56815 |
| 0.13 | -122.02617, 37.47842 |
| 0.13 | -122.15634, 38.04437 |
| 0.12 | -122.38326, 37.76224 |
| 0.12 | -122.48341, 37.94675 |
| 0.11 | -122.38733, 37.74733 |
| 0.11 | -122.65052, 37.90455 |
| 0.11 | -121.96266, 38.04386 |
| 0.10 | -122.10738, 37.45488 |
| 0.10 | -122.01702, 37.48195 |
| 0.10 | -122.01144, 37.49805 |
| 0.10 | -122.19489, 37.51315 |
| 0.10 | -122.18761, 37.51846 |
| 0.10 | -122.2832, 37.79212 |
| 0.10 | -121.77816, 38.03062 |
| 0.10 | -121.85269, 38.07892 |
| 0.10 | -122.01531, 38.08683 |
| 0.09 | -121.99748, 37.47925 |
| 0.09 | -122.29374, 37.57248 |
| 0.09 | -122.49618, 37.92301 |
| 0.09 | -121.84145, 38.0759 |
| 0.08 | -122.10962, 37.45823 |
| 0.08 | -122.03153, 37.48487 |
| 0.08 | -122.21162, 37.52601 |
| 0.08 | -122.24234, 37.74815 |
| 0.07 | -122.44743, 37.80686 |
| 0.07 | -122.37687, 37.90861 |
| 0.07 | -122.52725, 37.94137 |
| 0.07 | -122.77874, 37.94702 |
| 0.07 | -122.50709, 37.9672 |
| 0.07 | -122.03791, 38.09182 |
| 0.06 | -122.23514, 37.51762 |
| 0.06 | -122.15187, 37.63708 |
| 0.06 | -122.39066, 37.63963 |
| 0.06 | -122.39199, 37.70003 |
| 0.06 | -122.30967, 37.81979 |
| 0.06 | -122.30607, 37.82639 |
| 0.06 | -122.30076, 38.01105 |
| 0.06 | -122.06652, 38.05287 |
| 0.06 | -122.28843, 38.08854 |
| 0.05 | -121.96001, 37.44202 |
| 0.05 | -122.09543, 37.4449 |
| 0.05 | -122.09247, 37.44759 |
| 0.05 | -122.1018, 37.45227 |
| 0.05 | -122.23722, 37.55209 |
| 0.05 | -122.12843, 37.55803 |
| 0.05 | -122.28684, 37.57512 |
| 0.05 | -122.31802, 37.58897 |
| 0.05 | -122.36377, 37.62782 |
| 0.05 | -122.37902, 37.65947 |
| 0.05 | -122.37993, 37.66631 |
| 0.05 | -122.27728, 37.76739 |
| 0.05 | -122.38744, 37.78322 |
| 0.05 | -122.29867, 37.79041 |
| 0.05 | -122.32576, 37.80103 |
| 0.05 | -122.39791, 37.80157 |
| 0.05 | -122.51057, 37.88664 |
| 0.05 | -122.35421, 37.91254 |
| 0.05 | -122.47848, 37.91668 |
| 0.05 | -122.48758, 37.92082 |
| 0.05 | -122.53356, 37.94222 |
| 0.05 | -122.51375, 37.96794 |
| 0.05 | -122.36013, 37.99096 |
| 0.05 | -122.3665, 38.01327 |
| 0.05 | -122.13776, 38.02658 |
| 0.05 | -121.95819, 38.03989 |
| 0.05 | -121.97321, 38.04762 |
| 0.05 | -122.49213, 38.05571 |
| 0.05 | -122.04149, 38.0701 |

### Land inside the mesh, pieces of 5 ha or more (67)

| Area, km² | Where (lon, lat) |
|---|---|
| 2.36 | -121.86257, 38.03885 |
| 1.90 | -122.96402, 38.03232 |
| 1.75 | -121.84883, 38.04171 |
| 1.09 | -122.03356, 37.46654 |
| 1.03 | -122.38041, 38.14111 |
| 0.82 | -121.99049, 38.12732 |
| 0.46 | -122.27779, 38.05798 |
| 0.39 | -122.00764, 37.46382 |
| 0.36 | -122.27588, 38.07235 |
| 0.26 | -122.96366, 38.1838 |
| 0.24 | -122.07345, 38.02592 |
| 0.21 | -121.80267, 38.03306 |
| 0.17 | -121.98037, 37.46851 |
| 0.16 | -121.85279, 38.05639 |
| 0.15 | -122.34723, 37.90847 |
| 0.13 | -122.9686, 37.99207 |
| 0.11 | -122.03466, 37.45145 |
| 0.11 | -122.024, 37.46085 |
| 0.11 | -122.16377, 37.67015 |
| 0.11 | -122.31347, 37.83849 |
| 0.11 | -121.81058, 38.0437 |
| 0.10 | -122.67592, 37.90643 |
| 0.10 | -122.06539, 38.11795 |
| 0.09 | -122.49567, 37.66911 |
| 0.09 | -122.32143, 37.87425 |
| 0.09 | -122.31916, 37.88964 |
| 0.09 | -122.40792, 37.93301 |
| 0.09 | -122.39604, 37.95759 |
| 0.08 | -121.96169, 37.4625 |
| 0.08 | -121.97008, 37.46778 |
| 0.08 | -121.80848, 38.03953 |
| 0.08 | -122.22058, 38.0574 |
| 0.07 | -121.97662, 37.45946 |
| 0.07 | -122.37736, 37.70883 |
| 0.07 | -122.33021, 37.78206 |
| 0.07 | -122.4975, 37.87893 |
| 0.07 | -122.4141, 37.9627 |
| 0.07 | -122.06994, 38.12316 |
| 0.06 | -122.12266, 37.47595 |
| 0.06 | -122.21389, 37.70048 |
| 0.06 | -122.19948, 37.70468 |
| 0.06 | -122.3093, 37.77797 |
| 0.06 | -122.43941, 37.8817 |
| 0.06 | -122.32864, 37.90838 |
| 0.06 | -122.41968, 37.94705 |
| 0.06 | -122.3129, 38.11057 |
| 0.05 | -122.04945, 37.49274 |
| 0.05 | -122.2024, 37.52026 |
| 0.05 | -122.23495, 37.5494 |
| 0.05 | -122.13776, 37.59292 |
| 0.05 | -122.37628, 37.75066 |
| 0.05 | -122.38266, 37.77333 |
| 0.05 | -122.28388, 37.79491 |
| 0.05 | -122.53014, 37.81883 |
| 0.05 | -122.51831, 37.82549 |
| 0.05 | -122.48098, 37.82657 |
| 0.05 | -122.35922, 37.90984 |
| 0.05 | -122.36377, 37.91884 |
| 0.05 | -122.41225, 37.93628 |
| 0.05 | -122.42613, 37.96488 |
| 0.05 | -122.81214, 37.98629 |
| 0.05 | -122.91319, 38.02873 |
| 0.05 | -122.08246, 38.03215 |
| 0.05 | -122.25884, 38.05122 |
| 0.05 | -122.0185, 38.09636 |
| 0.05 | -122.05924, 38.13791 |
| 0.05 | -122.06539, 38.15824 |
