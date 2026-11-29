# Water the model covers: sf-bay-delta

Built 2026-11-29 by `fdmr_runner.water_audit` from the published cycle 20261129T1615Z (its Bay reach the rebuilt mesh) and OpenStreetMap
(ref:osm; © OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright)), in the box -123.043, 37.080, -121.014, 38.669 (west, south, east, north).
How each area is tested is in the module's docstring.

The box is set by the Bay's mesh, the Delta's network and the canals (`--extent-of bay,delta,canals`), so it also takes in reservoirs and ponds behind dams near the estuary, listed below like the rest.

**The 2.0 mesh rebuild (#106, #117, #47; 29 Nov 2026).** This report is of the Bay mesh rebuilt from NOAA's: out to NOAA's own ocean edge, every island in NOAA's mesh kept as a hole and three it floods cut out, and narrow water the coarsening lost kept on NOAA's own nodes. It was run on the published cycle 20261129T1615Z with the new mesh's geometry in place of the Bay's (the same mesh the runner builds from NOAA's file). Against the same cycle with the old mesh (run the same day, in the old mesh's smaller box, -122.770, 37.080, -121.014, 38.669):

- **Water areas no longer uncovered:** 27 areas, 11.8 km² that was uncovered: the tidal Petaluma (4.6 km² of river area), the South Bay's marsh channels and sloughs (Belmont Slough, the Alviso sloughs), Suisun Slough, Islais Creek Channel, the Santa Fe Channel and the flats of San Leandro Bay.
- **The sea inside the coastline:** in the old mesh, the Oakland Estuary (3.6 km²), the Tidal Canal and San Leandro Bay (2.6 km²) and the South Bay's sloughs (about 3.5 km² in four pieces) were sea no reach covered; none of them is now. What the new mesh leaves uncovered within the meshes' box is outside NOAA's own model: the coast north of Point Reyes and south of Pacifica, the Farallones, Drakes Estero, and Bolinas Lagoon (273.9 km² in all, of which 252.0 km² in those six pieces), and slivers along the Bay's shore.
- **Land inside the mesh** (27.4 km², 23.0 km² before): mostly tidal marsh that NOAA's own mesh wets and dries, which OpenStreetMap's coastline draws as land: Browns Island (4.4 km²), the Alviso marshes, the edge of San Pablo Bay's marsh at Sonoma Creek and Grizzly Bay's. It is NOAA's water, not the coarsening's.
- **Islands the mesh treats as water:** 33 before, 45 now, none of 3 ha or more: Alcatraz, Brooks, Ogilvie, Montezuma, Chain and Red Rock (as NOAA has it) are out of the water. The rest are rocks and islets under 3 ha that NOAA's mesh runs its water over too, more of them now that the ocean part reaches Point Reyes.
- **Marsh covered** fell from 45.9 to 41.4 km²: the old mesh's coarse triangles spread over the marsh edges, the new one follows NOAA's water. The marsh plain is not in NOAA's mesh; carrying it is #134.

Each area's coverage is from 60 random points, so totals move by a km² or two between runs.

| Kind | Areas | Mapped, km² | Covered by a reach, km² | Not covered, km² | Of which in areas under 5 ha |
|---|---|---|---|---|---|
| Open water | 11123 | 727.34 | 210.29 | 517.04 | 10358 areas, 51.32 km² |
| Intertidal flats | 134 | 14.09 | 6.35 | 7.74 | 106 areas, 0.45 km² |
| Marsh | 1133 | 403.09 | 41.36 | 361.73 | 837 areas, 3.93 km² |
| Salt ponds | 46 | 24.37 | 0.04 | 24.34 | 5 areas, 0.14 km² |

## Uncovered areas of 5 ha or more (876), largest uncovered first

Covered under half. Each links to OpenStreetMap.

| Kind | Name | Tag | Area, km² | Covered | Where (lon, lat) | OSM |
|---|---|---|---|---|---|---|
| Marsh |  | marsh | 108.42 | 3% | -121.95435, 38.11547 | [relation/8419387](https://www.openstreetmap.org/relation/8419387) |
| Open water | Lake Berryessa | reservoir | 63.19 | 0% | -122.22621, 38.58467 | [relation/304026](https://www.openstreetmap.org/relation/304026) |
| Marsh |  | marsh | 64.87 | 5% | -122.33211, 38.16221 | [relation/1618965](https://www.openstreetmap.org/relation/1618965) |
| Open water | San Luis Reservoir | reservoir | 54.78 | 0% | -121.12323, 37.06212 | [relation/409593](https://www.openstreetmap.org/relation/409593) |
| Marsh |  | marsh | 49.65 | 10% | -121.98397, 38.18823 | [way/121201342](https://www.openstreetmap.org/way/121201342) |
| Open water | Camanche Reservoir | reservoir | 31.30 | 0% | -120.96419, 38.22374 | [relation/4139523](https://www.openstreetmap.org/relation/4139523) |
| Marsh |  | marsh | 12.30 | 3% | -122.29165, 38.19507 | [relation/1618962](https://www.openstreetmap.org/relation/1618962) |
| Open water | O'Neill Forebay | reservoir | 9.21 | 0% | -121.05012, 37.08021 | [way/43926709](https://www.openstreetmap.org/way/43926709) |
| Marsh |  | marsh | 9.10 | 3% | -121.8894, 38.11647 | [way/121200759](https://www.openstreetmap.org/way/121200759) |
| Marsh |  | saltmarsh | 9.52 | 20% | -122.32894, 38.11814 | [way/205013641](https://www.openstreetmap.org/way/205013641) |
| Open water |  | river | 11.79 | 42% | -122.30129, 38.13943 | [way/4897390](https://www.openstreetmap.org/way/4897390) |
| Open water |  | river | 6.56 | 0% | -122.32796, 38.15716 | [relation/12520169](https://www.openstreetmap.org/relation/12520169) |
| Open water |  | water | 6.12 | 0% | -122.31636, 38.16877 | [way/34302119](https://www.openstreetmap.org/way/34302119) |
| Open water |  | water | 5.76 | 0% | -122.11636, 37.58204 | [relation/2702717](https://www.openstreetmap.org/relation/2702717) |
| Open water | Los Vaqueros Reservoir | reservoir | 5.76 | 0% | -121.73741, 37.81985 | [relation/106233](https://www.openstreetmap.org/relation/106233) |
| Open water | A5;A7;A8;A8S | salt_pond | 5.81 | 2% | -122.00381, 37.43318 | [relation/442866](https://www.openstreetmap.org/relation/442866) |
| Open water |  | saltmarsh | 5.63 | 0% | -122.11524, 37.58299 | [way/28329543](https://www.openstreetmap.org/way/28329543) |
| Open water |  | water | 5.43 | 0% | -122.2997, 38.13364 | [way/43195214](https://www.openstreetmap.org/way/43195214) |
| Marsh |  | marsh | 5.79 | 8% | -121.92707, 38.03844 | [relation/1685990](https://www.openstreetmap.org/relation/1685990) |
| Open water |  | water | 5.31 | 0% | -122.11131, 37.55667 | [relation/2696519](https://www.openstreetmap.org/relation/2696519) |
| Open water | Calaveras Reservoir | reservoir | 5.21 | 0% | -121.81668, 37.47313 | [relation/409605](https://www.openstreetmap.org/relation/409605) |
| Open water |  | water | 5.10 | 0% | -122.35177, 38.17987 | [way/43194979](https://www.openstreetmap.org/way/43194979) |
| Marsh |  | saltmarsh | 5.02 | 0% | -122.11318, 37.55735 | [way/23631248](https://www.openstreetmap.org/way/23631248) |
| Marsh |  | marsh | 5.16 | 5% | -122.04245, 38.03835 | [relation/8415961](https://www.openstreetmap.org/relation/8415961) |
| Marsh |  | marsh | 4.90 | 2% | -122.06948, 38.04318 | [relation/8415960](https://www.openstreetmap.org/relation/8415960) |
| Open water | Anderson Reservoir | reservoir | 4.09 | 0% | -121.61652, 37.16891 | [way/50372718](https://www.openstreetmap.org/way/50372718) |
| Open water |  | water | 3.97 | 0% | -122.04105, 37.47931 | [way/154421846](https://www.openstreetmap.org/way/154421846) |
| Marsh |  | saltmarsh | 3.74 | 0% | -122.21079, 37.53456 | [way/1326469634](https://www.openstreetmap.org/way/1326469634) |
| Open water |  | water | 3.74 | 0% | -122.30642, 38.16161 | [way/43195055](https://www.openstreetmap.org/way/43195055) |
| Open water | A10;A11;A14 | pond | 3.56 | 0% | -121.99886, 37.45153 | [relation/17733293](https://www.openstreetmap.org/relation/17733293) |
| Marsh |  | saltmarsh | 3.88 | 12% | -122.08972, 37.51003 | [relation/13797492](https://www.openstreetmap.org/relation/13797492) |
| Open water | Lake Hennessey | reservoir | 3.38 | 0% | -122.37318, 38.48992 | [relation/19776350](https://www.openstreetmap.org/relation/19776350) |
| Open water | Upper San Leandro Reservoir | reservoir | 3.35 | 0% | -122.1139, 37.78282 | [relation/20574823](https://www.openstreetmap.org/relation/20574823) |
| Open water | San Antonio Reservoir | reservoir | 3.27 | 0% | -121.82647, 37.58153 | [way/114224331](https://www.openstreetmap.org/way/114224331) |
| Open water | A18 | water | 3.27 | 0% | -121.95571, 37.45149 | [way/51736950](https://www.openstreetmap.org/way/51736950) |
| Open water |  | water | 3.15 | 0% | -122.09653, 37.53812 | [way/200688927](https://www.openstreetmap.org/way/200688927) |
| Open water | Briones Reservoir | reservoir | 3.05 | 0% | -122.19837, 37.92382 | [way/619903443](https://www.openstreetmap.org/way/619903443) |
| Open water | Pond 2 | water | 3.03 | 0% | -122.33383, 38.16197 | [way/43195330](https://www.openstreetmap.org/way/43195330) |
| Marsh |  | marsh | 3.55 | 15% | -122.09388, 38.03196 | [relation/6964847](https://www.openstreetmap.org/relation/6964847) |
| Open water | Russian River | river | 2.99 | 0% | -123.04534, 38.46594 | [relation/17059703](https://www.openstreetmap.org/relation/17059703) |
| Open water |  | water | 2.99 | 0% | -122.32817, 38.17841 | [way/43195015](https://www.openstreetmap.org/way/43195015) |
| Open water | Nicasio Reservoir | reservoir | 2.99 | 0% | -122.73557, 38.08158 | [relation/12284731](https://www.openstreetmap.org/relation/12284731) |
| Open water | Lake Del Valle | reservoir | 2.78 | 0% | -121.72232, 37.59945 | [way/43985997](https://www.openstreetmap.org/way/43985997) |
| Marsh |  | marsh | 3.96 | 30% | -121.82211, 38.0508 | [relation/1240916](https://www.openstreetmap.org/relation/1240916) |
| Marsh |  | marsh | 3.23 | 17% | -121.91333, 38.05855 | [way/360463436](https://www.openstreetmap.org/way/360463436) |
| Open water |  | water | 2.65 | 0% | -122.35466, 38.17334 | [relation/304029](https://www.openstreetmap.org/relation/304029) |
| Open water |  | saltmarsh | 2.64 | 0% | -122.09626, 37.53804 | [relation/2696520](https://www.openstreetmap.org/relation/2696520) |
| Marsh |  | marsh | 3.38 | 22% | -121.80726, 38.03274 | [way/82589950](https://www.openstreetmap.org/way/82589950) |
| Open water |  | saltmarsh | 2.61 | 0% | -122.09707, 37.51698 | [relation/13797495](https://www.openstreetmap.org/relation/13797495) |
| Salt ponds | Salt Evaporators | salt_pond | 2.60 | 0% | -122.15965, 37.49025 | [relation/7352305](https://www.openstreetmap.org/relation/7352305) |
| Marsh |  | saltmarsh | 2.59 | 3% | -122.23209, 37.51237 | [way/138290755](https://www.openstreetmap.org/way/138290755) |
| Open water | Upper Crystal Springs Reservoir | reservoir | 2.50 | 0% | -122.3363, 37.49631 | [way/23782143](https://www.openstreetmap.org/way/23782143) |
| Open water | Delta-Mendota Canal | river | 2.42 | 0% | -120.9589, 37.05309 | [way/43926626](https://www.openstreetmap.org/way/43926626) |
| Salt ponds |  | salt_pond | 2.37 | 0% | -122.03574, 37.50996 | [way/154428816](https://www.openstreetmap.org/way/154428816) |
| Open water | Lower Crystal Springs Reservoir | reservoir | 2.36 | 0% | -122.36993, 37.5301 | [way/815759758](https://www.openstreetmap.org/way/815759758) |
| Open water | Lake Natoma | reservoir | 2.40 | 4% | -121.19922, 38.65001 | [relation/4618002](https://www.openstreetmap.org/relation/4618002) |
| Open water | San Pablo Reservoir | reservoir | 2.26 | 0% | -122.24276, 37.92828 | [way/618115099](https://www.openstreetmap.org/way/618115099) |
| Open water | A3W | pond | 2.22 | 2% | -122.03871, 37.435 | [way/51736700](https://www.openstreetmap.org/way/51736700) |
| Marsh | M4 | saltmarsh | 2.17 | 0% | -121.98673, 37.47376 | [way/154421839](https://www.openstreetmap.org/way/154421839) |
| Salt ponds | M13 | salt_pond | 2.16 | 0% | -122.06613, 37.5119 | [way/154428795](https://www.openstreetmap.org/way/154428795) |
| Marsh | M3 | saltmarsh | 2.16 | 0% | -122.01524, 37.47472 | [way/23628498](https://www.openstreetmap.org/way/23628498) |
| Marsh | Palo Alto Flood Basin | saltmarsh | 2.21 | 3% | -122.09933, 37.44561 | [way/31536975](https://www.openstreetmap.org/way/31536975) |
| Open water |  | water | 2.12 | 0% | -122.3206, 38.15194 | [way/43195362](https://www.openstreetmap.org/way/43195362) |
| Open water |  | water | 2.10 | 0% | -122.35803, 38.15034 | [way/43195337](https://www.openstreetmap.org/way/43195337) |
| Open water |  | salt_pond | 2.07 | 3% | -121.92897, 38.08613 | [way/603209069](https://www.openstreetmap.org/way/603209069) |
| Open water |  | saltmarsh | 2.00 | 0% | -122.1079, 37.53079 | [way/200688923](https://www.openstreetmap.org/way/200688923) |
| Open water |  | water | 1.99 | 0% | -122.10854, 37.53206 | [relation/2696518](https://www.openstreetmap.org/relation/2696518) |
| Marsh |  | marsh | 2.39 | 17% | -122.00241, 38.05131 | [relation/14483391](https://www.openstreetmap.org/relation/14483391) |
| Open water |  | saltmarsh | 1.98 | 0% | -122.0766, 37.5243 | [way/154428798](https://www.openstreetmap.org/way/154428798) |
| Intertidal flats |  | tidalflat | 1.97 | 0% | -122.50308, 38.05538 | [way/1196884823](https://www.openstreetmap.org/way/1196884823) |
| Open water | San Andreas Lake | reservoir | 1.95 | 0% | -122.42607, 37.59594 | [way/33449157](https://www.openstreetmap.org/way/33449157) |
| Marsh |  | saltmarsh | 1.88 | 0% | -122.21543, 37.51681 | [way/1326469633](https://www.openstreetmap.org/way/1326469633) |
| Marsh |  | saltmarsh | 1.91 | 2% | -122.53029, 38.14117 | [way/1109859976](https://www.openstreetmap.org/way/1109859976) |
| Marsh | M6 | saltmarsh | 1.83 | 0% | -122.00401, 37.48615 | [way/23628496](https://www.openstreetmap.org/way/23628496) |
| Salt ponds |  | salt_pond | 1.78 | 0% | -122.04958, 37.50347 | [way/154428809](https://www.openstreetmap.org/way/154428809) |
| Marsh | Wildcat Creek Marsh | marsh | 1.75 | 0% | -122.38429, 37.9592 | [way/123075484](https://www.openstreetmap.org/way/123075484) |
| Open water | Coyote Reservoir | reservoir | 1.72 | 0% | -121.5392, 37.09723 | [relation/409602](https://www.openstreetmap.org/relation/409602) |
| Marsh |  | saltmarsh | 1.71 | 0% | -122.23252, 37.52654 | [way/138290749](https://www.openstreetmap.org/way/138290749) |
| Open water | A2W | pond | 1.70 | 0% | -122.07402, 37.44177 | [relation/442857](https://www.openstreetmap.org/relation/442857) |
| Open water | Kent Lake | reservoir | 1.69 | 0% | -122.68642, 37.98277 | [way/28546460](https://www.openstreetmap.org/way/28546460) |
| Intertidal flats |  | tidalflat | 1.67 | 0% | -122.95201, 38.31253 | [relation/8843337](https://www.openstreetmap.org/relation/8843337) |
| Salt ponds | A23 | salt_pond | 1.66 | 0% | -121.96247, 37.476 | [way/154421847](https://www.openstreetmap.org/way/154421847) |
| Open water |  | water | 1.59 | 0% | -122.34923, 38.14586 | [way/43195375](https://www.openstreetmap.org/way/43195375) |
| Open water |  | wastewater | 1.57 | 0% | -121.0993, 37.53146 | [way/80679033](https://www.openstreetmap.org/way/80679033) |
| Salt ponds | M7 | salt_pond | 1.60 | 2% | -122.01501, 37.49111 | [way/32829227](https://www.openstreetmap.org/way/32829227) |
| Salt ponds | M8 | salt_pond | 1.56 | 0% | -122.02667, 37.49036 | [way/154428818](https://www.openstreetmap.org/way/154428818) |
| Marsh | M5 | saltmarsh | 1.52 | 0% | -121.9883, 37.47997 | [way/154421842](https://www.openstreetmap.org/way/154421842) |
| Open water |  | river | 1.50 | 0% | -123.0499, 38.45615 | [relation/19151177](https://www.openstreetmap.org/relation/19151177) |
| Open water | A9 | pond | 1.46 | 0% | -122.01005, 37.45859 | [way/51736827](https://www.openstreetmap.org/way/51736827) |
| Marsh |  | saltmarsh | 1.42 | 0% | -122.22589, 37.72 | [way/114224061](https://www.openstreetmap.org/way/114224061) |
| Marsh | Oro Loma Marsh | saltmarsh | 1.40 | 0% | -122.14958, 37.66068 | [way/27284790](https://www.openstreetmap.org/way/27284790) |
| Marsh |  | saltmarsh | 1.36 | 0% | -122.09631, 37.57451 | [way/28329536](https://www.openstreetmap.org/way/28329536) |
| Marsh |  | marsh | 1.38 | 2% | -121.96973, 38.04411 | [relation/7085715](https://www.openstreetmap.org/relation/7085715) |
| Marsh |  | marsh | 1.32 | 0% | -122.28957, 38.26088 | [relation/14216021](https://www.openstreetmap.org/relation/14216021) |
| Marsh |  | marsh | 1.35 | 3% | -121.44438, 38.27194 | [way/1061189500](https://www.openstreetmap.org/way/1061189500) |
| Open water | Lake Curry | reservoir | 1.29 | 0% | -122.13016, 38.36465 | [way/43202465](https://www.openstreetmap.org/way/43202465) |
| Marsh |  | saltmarsh | 1.33 | 3% | -122.50309, 38.0237 | [way/1018256965](https://www.openstreetmap.org/way/1018256965) |
| Open water |  | wetland | 1.28 | 0% | -122.50108, 38.05523 | [relation/13633629](https://www.openstreetmap.org/relation/13633629) |
| Open water |  | river | 1.26 | 0% | -122.29781, 38.22924 | [relation/14213695](https://www.openstreetmap.org/relation/14213695) |
| Marsh |  | saltmarsh | 1.24 | 0% | -121.96952, 37.43636 | [relation/7356543](https://www.openstreetmap.org/relation/7356543) |
| Open water |  | water | 1.24 | 0% | -122.39149, 38.15579 | [way/43195351](https://www.openstreetmap.org/way/43195351) |
| Open water | A2E | pond | 1.22 | 0% | -122.05709, 37.4383 | [way/51736707](https://www.openstreetmap.org/way/51736707) |
| Open water |  | water | 1.19 | 0% | -122.12796, 37.58898 | [way/28329539](https://www.openstreetmap.org/way/28329539) |
| Open water |  | water | 1.18 | 0% | -122.33721, 38.19901 | [way/43194991](https://www.openstreetmap.org/way/43194991) |
| Open water | Lake Chabot | reservoir | 1.18 | 0% | -122.11106, 37.727 | [relation/3209503](https://www.openstreetmap.org/relation/3209503) |
| Open water | Sunnyvale WPCP West Pond | water | 1.17 | 0% | -122.02408, 37.42809 | [way/51736780](https://www.openstreetmap.org/way/51736780) |
| Open water |  | water | 1.16 | 0% | -122.34118, 38.20366 | [way/43195157](https://www.openstreetmap.org/way/43195157) |
| Marsh | A19 | saltmarsh | 1.16 | 0% | -121.95786, 37.46732 | [way/51736944](https://www.openstreetmap.org/way/51736944) |
| Open water | Arroyo Sausal Reservoir | reservoir | 1.15 | 0% | -122.7677, 38.14692 | [way/35353633](https://www.openstreetmap.org/way/35353633) |
| Open water | A1 | pond | 1.14 | 0% | -122.08721, 37.4418 | [relation/442860](https://www.openstreetmap.org/relation/442860) |
| Salt ponds | A22 | salt_pond | 1.13 | 0% | -121.96369, 37.4823 | [way/803023626](https://www.openstreetmap.org/way/803023626) |
| Open water |  | water | 1.13 | 0% | -121.86468, 38.07965 | [way/121201321](https://www.openstreetmap.org/way/121201321) |
| Open water | Lake Merced | lake | 1.12 | 0% | -122.4934, 37.72018 | [relation/16308125](https://www.openstreetmap.org/relation/16308125) |
| Open water | A4 | saltmarsh | 1.06 | 0% | -122.00681, 37.42254 | [way/51736750](https://www.openstreetmap.org/way/51736750) |
| Marsh | Rush Creek Marsh Wildlife Area | saltmarsh | 1.06 | 0% | -122.55844, 38.12726 | [way/517100683](https://www.openstreetmap.org/way/517100683) |
| Open water |  | river | 1.05 | 0% | -121.07829, 38.00602 | [relation/1250854](https://www.openstreetmap.org/relation/1250854) |
| Marsh |  | marsh | 1.23 | 15% | -121.70425, 38.00781 | [way/669427567](https://www.openstreetmap.org/way/669427567) |
| Marsh |  | marsh | 1.12 | 8% | -121.91029, 38.15082 | [way/121200870](https://www.openstreetmap.org/way/121200870) |
| Open water | Lexington Reservoir | reservoir | 1.02 | 0% | -121.989, 37.19068 | [relation/409595](https://www.openstreetmap.org/relation/409595) |
| Open water | Uvas Reservoir | reservoir | 0.98 | 0% | -121.70209, 37.07412 | [relation/409591](https://www.openstreetmap.org/relation/409591) |
| Marsh |  | saltmarsh | 0.98 | 0% | -122.4976, 38.04241 | [way/1018256970](https://www.openstreetmap.org/way/1018256970) |
| Open water | Lake I | water | 0.97 | 0% | -121.85531, 37.68675 | [way/23999316](https://www.openstreetmap.org/way/23999316) |
| Open water |  | river | 0.96 | 0% | -122.41151, 38.18766 | [way/34861467](https://www.openstreetmap.org/way/34861467) |
| Open water | Estero Americano | estuary | 0.95 | 0% | -122.97845, 38.30995 | [relation/8843336](https://www.openstreetmap.org/relation/8843336) |
| Open water | Alpine Lake | reservoir | 0.95 | 0% | -122.62892, 37.94738 | [way/25448520](https://www.openstreetmap.org/way/25448520) |
| Marsh |  | saltmarsh | 1.01 | 7% | -122.49133, 38.0116 | [relation/39025](https://www.openstreetmap.org/relation/39025) |
| Open water | A16 | water | 0.92 | 0% | -121.96997, 37.44468 | [relation/442864](https://www.openstreetmap.org/relation/442864) |
| Intertidal flats | Crittenden Marsh | tidalflat | 0.91 | 0% | -122.06079, 37.43133 | [relation/16245178](https://www.openstreetmap.org/relation/16245178) |
| Open water | Foster City Lagoon | lagoon | 0.90 | 0% | -122.26576, 37.55298 | [relation/1860958](https://www.openstreetmap.org/relation/1860958) |
| Open water | Seal Slough | river | 0.88 | 0% | -122.28584, 37.55485 | [relation/2105886](https://www.openstreetmap.org/relation/2105886) |
| Salt ponds | M12 | salt_pond | 0.88 | 0% | -122.06934, 37.50556 | [way/154428812](https://www.openstreetmap.org/way/154428812) |
| Salt ponds | M26 | salt_pond | 0.87 | 0% | -122.03753, 37.49775 | [way/154428805](https://www.openstreetmap.org/way/154428805) |
| Open water | North Stone Lake | lake | 0.87 | 0% | -121.49312, 38.3908 | [relation/19987387](https://www.openstreetmap.org/relation/19987387) |
| Marsh |  | saltmarsh | 0.89 | 5% | -122.44369, 38.1274 | [way/1109884333](https://www.openstreetmap.org/way/1109884333) |
| Open water |  | saltmarsh | 0.84 | 0% | -122.14395, 37.61439 | [way/4897992](https://www.openstreetmap.org/way/4897992) |
| Open water | Stafford Lake | lake | 0.83 | 0% | -122.64457, 38.11383 | [relation/157145](https://www.openstreetmap.org/relation/157145) |
| Open water | Abbotts Lagoon | lagoon | 0.83 | 0% | -122.95067, 38.11483 | [relation/2900805](https://www.openstreetmap.org/relation/2900805) |
| Open water | Mallard Reservoir | reservoir | 0.83 | 0% | -122.04173, 38.01743 | [way/35763832](https://www.openstreetmap.org/way/35763832) |
| Open water |  | wastewater | 0.80 | 0% | -121.09196, 37.53713 | [way/1363680127](https://www.openstreetmap.org/way/1363680127) |
| Open water | Calero Reservoir | reservoir | 0.80 | 0% | -121.78124, 37.18319 | [relation/409601](https://www.openstreetmap.org/relation/409601) |
| Marsh |  | saltmarsh | 0.80 | 2% | -122.44208, 38.12144 | [way/1109884330](https://www.openstreetmap.org/way/1109884330) |
| Marsh |  | marsh | 1.25 | 38% | -122.11047, 38.07557 | [way/110608833](https://www.openstreetmap.org/way/110608833) |
| Open water |  | water | 0.76 | 0% | -122.29582, 38.19057 | [way/43195048](https://www.openstreetmap.org/way/43195048) |
| Open water | Cope Lake | water | 0.75 | 0% | -121.84116, 37.68223 | [way/23999304](https://www.openstreetmap.org/way/23999304) |
| Marsh | Lynwood Stormwater Basin | marsh | 0.74 | 0% | -122.54387, 38.08801 | [way/1173176260](https://www.openstreetmap.org/way/1173176260) |
| Open water |  | basin | 0.74 | 0% | -121.33648, 37.93199 | [way/25267694](https://www.openstreetmap.org/way/25267694) |
| Salt ponds |  | salt_pond | 0.72 | 0% | -122.20585, 37.50453 | [way/1180377756](https://www.openstreetmap.org/way/1180377756) |
| Marsh | Deer Island Basin | marsh | 0.72 | 0% | -122.54505, 38.09875 | [way/355758509](https://www.openstreetmap.org/way/355758509) |
| Marsh |  | marsh | 0.85 | 15% | -122.03332, 38.0722 | [relation/9240885](https://www.openstreetmap.org/relation/9240885) |
| Marsh |  | marsh | 0.90 | 22% | -122.00639, 38.08227 | [way/664728603](https://www.openstreetmap.org/way/664728603) |
| Open water | Loch Lomond Reservoir | reservoir | 0.70 | 0% | -122.06464, 37.11492 | [relation/15067940](https://www.openstreetmap.org/relation/15067940) |
| Marsh |  | marsh | 0.69 | 0% | -122.09988, 38.02235 | [relation/8184697](https://www.openstreetmap.org/relation/8184697) |
| Open water |  | water | 0.69 | 0% | -122.09043, 37.56943 | [relation/50910](https://www.openstreetmap.org/relation/50910) |
| Marsh |  | marsh | 0.76 | 10% | -121.81729, 38.02767 | [way/82588656](https://www.openstreetmap.org/way/82588656) |
| Open water | AB2 | pond | 0.68 | 0% | -122.04854, 37.44006 | [relation/442855](https://www.openstreetmap.org/relation/442855) |
| Salt ponds |  | salt_pond | 0.66 | 0% | -122.18457, 37.49104 | [way/1180377769](https://www.openstreetmap.org/way/1180377769) |
| Open water |  | lake | 0.66 | 0% | -121.05796, 38.46619 | [way/25435161](https://www.openstreetmap.org/way/25435161) |
| Open water |  | river | 0.66 | 0% | -121.36802, 38.00153 | [relation/1968287](https://www.openstreetmap.org/relation/1968287) |
| Open water | A3N | pond | 0.66 | 2% | -122.03935, 37.44773 | [way/51736799](https://www.openstreetmap.org/way/51736799) |
| Open water |  | reservoir | 0.63 | 0% | -121.34919, 37.93753 | [way/82589998](https://www.openstreetmap.org/way/82589998) |
| Open water | Bel Marin Keys Lagoon | reservoir | 0.63 | 0% | -122.51375, 38.07893 | [relation/5876041](https://www.openstreetmap.org/relation/5876041) |
| Open water | Lake Merritt | lagoon | 0.63 | 0% | -122.25736, 37.80444 | [relation/34513](https://www.openstreetmap.org/relation/34513) |
| Marsh | A21 | saltmarsh | 0.62 | 0% | -121.97932, 37.46542 | [way/51736943](https://www.openstreetmap.org/way/51736943) |
| Open water | Chesbro Reservoir | reservoir | 0.62 | 0% | -121.71037, 37.12218 | [way/50372639](https://www.openstreetmap.org/way/50372639) |
| Open water | Rancho Seco Lake | lake | 0.62 | 0% | -121.09522, 38.33737 | [way/32685221](https://www.openstreetmap.org/way/32685221) |
| Marsh | San Pablo Creek Marsh | saltmarsh | 0.74 | 17% | -122.37721, 37.97408 | [way/669442930](https://www.openstreetmap.org/way/669442930) |
| Open water |  | river | 0.61 | 0% | -122.28237, 38.29577 | [way/127587348](https://www.openstreetmap.org/way/127587348) |
| Open water |  | water | 0.61 | 0% | -121.6303, 38.01523 | [way/236866991](https://www.openstreetmap.org/way/236866991) |
| Open water |  | pond | 0.60 | 0% | -122.06092, 37.4432 | [relation/11790068](https://www.openstreetmap.org/relation/11790068) |
| Open water | Loch Lomond | reservoir | 0.58 | 0% | -122.06495, 37.11502 | [way/29042501](https://www.openstreetmap.org/way/29042501) |
| Open water | Coyote Creek Lagoon | water | 0.57 | 0% | -121.94571, 37.47136 | [way/28694631](https://www.openstreetmap.org/way/28694631) |
| Open water |  | river | 1.08 | 47% | -121.42709, 38.07713 | [relation/1969092](https://www.openstreetmap.org/relation/1969092) |
| Marsh |  | saltmarsh | 0.56 | 0% | -122.51151, 38.02437 | [way/1018256961](https://www.openstreetmap.org/way/1018256961) |
| Open water | A17 | water | 0.56 | 0% | -121.97065, 37.45533 | [relation/7354069](https://www.openstreetmap.org/relation/7354069) |
| Open water | Alameda Creek | river | 0.87 | 36% | -122.06782, 37.57108 | [way/232957913](https://www.openstreetmap.org/way/232957913) |
| Marsh |  | marsh | 0.55 | 0% | -121.67321, 38.00207 | [way/1445742903](https://www.openstreetmap.org/way/1445742903) |
| Open water | Laguna Lake | lake | 0.54 | 0% | -122.74942, 38.21319 | [way/35354278](https://www.openstreetmap.org/way/35354278) |
| Open water | Bon Tempe Lake | lake | 0.54 | 0% | -122.60582, 37.9539 | [way/28483005](https://www.openstreetmap.org/way/28483005) |
| Marsh |  | marsh | 0.61 | 12% | -122.01939, 38.08099 | [way/664728611](https://www.openstreetmap.org/way/664728611) |
| Salt ponds |  | salt_pond | 0.53 | 0% | -122.18363, 37.50071 | [way/1180377771](https://www.openstreetmap.org/way/1180377771) |
| Open water |  | river | 0.53 | 0% | -121.94899, 38.1547 | [way/36163772](https://www.openstreetmap.org/way/36163772) |
| Open water | Weeks Lake | reservoir | 0.52 | 0% | -122.40759, 38.65165 | [way/43195904](https://www.openstreetmap.org/way/43195904) |
| Open water | Bethany Reservoir | reservoir | 0.87 | 41% | -121.61205, 37.7791 | [way/36343773](https://www.openstreetmap.org/way/36343773) |
| Open water | Mosher Slough | river | 0.51 | 0% | -121.38552, 38.04148 | [relation/1968288](https://www.openstreetmap.org/relation/1968288) |
| Open water | Brisbane Lagoon | lagoon | 0.50 | 0% | -122.39286, 37.68364 | [relation/17673316](https://www.openstreetmap.org/relation/17673316) |
| Open water |  | basin | 0.50 | 0% | -121.35285, 37.93024 | [way/25267828](https://www.openstreetmap.org/way/25267828) |
| Marsh | Tolay Lake | marsh | 0.49 | 0% | -122.51955, 38.20878 | [way/506574873](https://www.openstreetmap.org/way/506574873) |
| Open water | White Slough | shallow | 0.49 | 0% | -122.26198, 38.12804 | [relation/19981388](https://www.openstreetmap.org/relation/19981388) |
| Open water |  | basin | 0.49 | 0% | -121.34478, 37.93103 | [way/25267788](https://www.openstreetmap.org/way/25267788) |
| Marsh |  | marsh | 0.53 | 8% | -121.73918, 38.01564 | [way/123074800](https://www.openstreetmap.org/way/123074800) |
| Open water | Pond SF2 | pond | 0.48 | 0% | -122.13123, 37.49216 | [relation/7526976](https://www.openstreetmap.org/relation/7526976) |
| Marsh |  | marsh | 0.48 | 0% | -121.21936, 37.65516 | [relation/19287716](https://www.openstreetmap.org/relation/19287716) |
| Open water |  | reservoir | 0.47 | 0% | -122.28319, 38.22937 | [way/43194937](https://www.openstreetmap.org/way/43194937) |
| Open water |  | water | 0.47 | 0% | -121.0268, 38.06551 | [relation/1250869](https://www.openstreetmap.org/relation/1250869) |
| Open water | Bel Marin Keys Lagoon | reservoir | 0.46 | 0% | -122.51957, 38.08446 | [relation/2002104](https://www.openstreetmap.org/relation/2002104) |
| Open water |  | wastewater | 0.46 | 0% | -121.08675, 37.52815 | [way/80679358](https://www.openstreetmap.org/way/80679358) |
| Marsh |  | saltmarsh | 0.45 | 0% | -122.1381, 37.61646 | [way/190828788](https://www.openstreetmap.org/way/190828788) |
| Open water | Stone Lake | lake | 0.45 | 0% | -121.50055, 38.42412 | [relation/19981088](https://www.openstreetmap.org/relation/19981088) |
| Open water | Horseshoe Lake | lake | 0.45 | 0% | -122.00182, 37.57418 | [way/156135383](https://www.openstreetmap.org/way/156135383) |
| Marsh | Cogswell Marsh | saltmarsh | 0.45 | 0% | -122.14674, 37.63506 | [way/28458950](https://www.openstreetmap.org/way/28458950) |
| Open water |  | wastewater | 0.45 | 0% | -121.08337, 37.52948 | [relation/1210878](https://www.openstreetmap.org/relation/1210878) |
| Open water | Oakwood Lake | reservoir | 0.44 | 0% | -121.29233, 37.77738 | [way/82588827](https://www.openstreetmap.org/way/82588827) |
| Intertidal flats |  | tidalflat | 0.44 | 0% | -122.29646, 38.25116 | [way/1066538010](https://www.openstreetmap.org/way/1066538010) |
| Open water |  | water | 0.43 | 0% | -122.08468, 38.03845 | [way/24271777](https://www.openstreetmap.org/way/24271777) |
| Open water |  | water | 0.43 | 0% | -122.31911, 38.20064 | [relation/304028](https://www.openstreetmap.org/relation/304028) |
| Marsh |  | marsh | 0.49 | 12% | -121.83347, 38.02159 | [relation/1240926](https://www.openstreetmap.org/relation/1240926) |
| Open water |  | wastewater | 0.43 | 0% | -121.08158, 37.52885 | [way/80678665](https://www.openstreetmap.org/way/80678665) |
| Open water |  | lake | 0.42 | 0% | -121.08128, 38.52023 | [way/147946905](https://www.openstreetmap.org/way/147946905) |
| Marsh | Hayward Marsh | saltmarsh | 0.42 | 0% | -122.14093, 37.62889 | [way/27284832](https://www.openstreetmap.org/way/27284832) |
| Open water | Volanti Slough | river | 0.41 | 0% | -122.0333, 38.1811 | [way/4896958](https://www.openstreetmap.org/way/4896958) |
| Open water |  | water | 0.41 | 0% | -122.30368, 38.20419 | [way/43195155](https://www.openstreetmap.org/way/43195155) |
| Marsh |  | marsh | 0.43 | 7% | -121.68331, 38.00498 | [way/1445742893](https://www.openstreetmap.org/way/1445742893) |
| Open water |  | water | 0.40 | 0% | -122.28877, 38.19191 | [way/43195047](https://www.openstreetmap.org/way/43195047) |
| Open water | Corte Madera Creek | river | 0.52 | 22% | -122.52721, 37.94277 | [relation/7508217](https://www.openstreetmap.org/relation/7508217) |
| Open water | Charleston Slough | water | 0.40 | 0% | -122.09289, 37.4415 | [relation/442859](https://www.openstreetmap.org/relation/442859) |
| Marsh |  | saltmarsh | 0.41 | 3% | -122.48753, 38.09068 | [way/1109874338](https://www.openstreetmap.org/way/1109874338) |
| Marsh |  | marsh | 0.39 | 0% | -122.29714, 38.25169 | [relation/14216061](https://www.openstreetmap.org/relation/14216061) |
| Marsh |  | saltmarsh | 0.39 | 0% | -122.13129, 37.61918 | [way/190828787](https://www.openstreetmap.org/way/190828787) |
| Open water |  | wastewater | 0.39 | 0% | -121.07771, 37.52926 | [way/80679640](https://www.openstreetmap.org/way/80679640) |
| Open water | Pilarcitos Lake | lake | 0.39 | 0% | -122.4276, 37.55247 | [way/25775690](https://www.openstreetmap.org/way/25775690) |
| Marsh |  | marsh | 0.38 | 0% | -122.05149, 38.22977 | [way/1254191116](https://www.openstreetmap.org/way/1254191116) |
| Marsh |  | saltmarsh | 0.41 | 7% | -122.49138, 38.0983 | [way/1109874336](https://www.openstreetmap.org/way/1109874336) |
| Open water | South Stone Lake | lake | 0.38 | 0% | -121.49886, 38.34274 | [way/33678447](https://www.openstreetmap.org/way/33678447) |
| Open water | Lafayette Reservoir | reservoir | 0.38 | 0% | -122.14204, 37.88158 | [way/27877916](https://www.openstreetmap.org/way/27877916) |
| Marsh |  | marsh | 0.40 | 7% | -122.01097, 38.0779 | [way/664728610](https://www.openstreetmap.org/way/664728610) |
| Open water | Sunnyvale WPCP East Pond | water | 0.37 | 0% | -122.01366, 37.42924 | [way/51736765](https://www.openstreetmap.org/way/51736765) |
| Salt ponds |  | salt_pond | 0.37 | 0% | -122.18456, 37.49629 | [way/1180377770](https://www.openstreetmap.org/way/1180377770) |
| Open water |  | lake | 0.37 | 0% | -122.01249, 38.32933 | [relation/147395](https://www.openstreetmap.org/relation/147395) |
| Open water |  | basin | 0.37 | 0% | -121.41469, 38.10288 | [way/218170585](https://www.openstreetmap.org/way/218170585) |
| Marsh |  | saltmarsh | 0.37 | 0% | -122.68837, 37.91949 | [way/908930636](https://www.openstreetmap.org/way/908930636) |
| Open water |  | pond | 0.37 | 0% | -122.85203, 38.54295 | [way/253130255](https://www.openstreetmap.org/way/253130255) |
| Open water | Shadow Cliffs Lake | water | 0.37 | 0% | -121.83659, 37.66979 | [way/43986029](https://www.openstreetmap.org/way/43986029) |
| Open water |  | reservoir | 0.36 | 0% | -122.28821, 38.22592 | [way/43194920](https://www.openstreetmap.org/way/43194920) |
| Marsh |  | marsh | 0.37 | 2% | -122.24741, 37.54658 | [way/935174515](https://www.openstreetmap.org/way/935174515) |
| Open water | Stevens Creek Reservoir | reservoir | 0.36 | 0% | -122.07842, 37.29466 | [relation/409604](https://www.openstreetmap.org/relation/409604) |
| Open water |  | reservoir | 0.36 | 0% | -122.82669, 38.44665 | [way/115915960](https://www.openstreetmap.org/way/115915960) |
| Marsh |  | marsh | 0.39 | 8% | -122.12883, 38.02733 | [way/123075176](https://www.openstreetmap.org/way/123075176) |
| Open water | Lake Herman | lake | 0.36 | 0% | -122.15486, 38.09453 | [way/35469679](https://www.openstreetmap.org/way/35469679) |
| Salt ponds |  | salt_pond | 0.36 | 0% | -122.20024, 37.4938 | [way/1180377766](https://www.openstreetmap.org/way/1180377766) |
| Marsh |  | marsh | 0.35 | 0% | -121.53541, 37.70248 | [way/1047001904](https://www.openstreetmap.org/way/1047001904) |
| Open water | Russian River | river | 0.35 | 0% | -122.81946, 38.62638 | [relation/10271085](https://www.openstreetmap.org/relation/10271085) |
| Open water | Lake Elizabeth | reservoir | 0.35 | 0% | -121.96206, 37.54871 | [relation/11092109](https://www.openstreetmap.org/relation/11092109) |
| Open water | Lake Madigan | reservoir | 0.35 | 0% | -122.19503, 38.30979 | [way/43202469](https://www.openstreetmap.org/way/43202469) |
| Open water |  | water | 0.34 | 0% | -122.2933, 38.20937 | [way/43195133](https://www.openstreetmap.org/way/43195133) |
| Open water | Al McNabney Marsh | water | 0.34 | 0% | -122.09963, 38.02261 | [way/465280792](https://www.openstreetmap.org/way/465280792) |
| Open water |  | water | 0.34 | 0% | -121.32632, 38.34143 | [way/147944869](https://www.openstreetmap.org/way/147944869) |
| Open water |  | canal | 0.55 | 38% | -121.55279, 38.56363 | [relation/19919628](https://www.openstreetmap.org/relation/19919628) |
| Salt ponds |  | salt_pond | 0.34 | 0% | -122.19622, 37.49321 | [way/1180377767](https://www.openstreetmap.org/way/1180377767) |
| Marsh |  | marsh | 0.37 | 8% | -121.44937, 38.00783 | [way/82588700](https://www.openstreetmap.org/way/82588700) |
| Marsh |  | marsh | 0.37 | 10% | -121.56458, 37.94835 | [way/4908854](https://www.openstreetmap.org/way/4908854) |
| Marsh |  | marsh | 0.44 | 25% | -121.77696, 38.03382 | [relation/20006128](https://www.openstreetmap.org/relation/20006128) |
| Open water |  | water | 0.33 | 0% | -122.30109, 38.20975 | [way/43195134](https://www.openstreetmap.org/way/43195134) |
| Marsh | Hoffman Marsh | saltmarsh | 0.33 | 0% | -122.32095, 37.90613 | [way/546896631](https://www.openstreetmap.org/way/546896631) |
| Open water | Stockton Diverting Canal | canal | 0.38 | 14% | -121.24827, 37.98101 | [way/372260295](https://www.openstreetmap.org/way/372260295) |
| Marsh |  | marsh | 0.32 | 0% | -122.10264, 38.11934 | [way/1286888605](https://www.openstreetmap.org/way/1286888605) |
| Marsh |  | marsh | 0.32 | 0% | -121.99203, 37.41398 | [way/28640930](https://www.openstreetmap.org/way/28640930) |
| Marsh |  | marsh | 0.36 | 10% | -121.53877, 38.06091 | [way/82588850](https://www.openstreetmap.org/way/82588850) |
| Marsh |  | marsh | 0.32 | 0% | -121.67393, 38.00858 | [way/1445746233](https://www.openstreetmap.org/way/1445746233) |
| Open water | Redwood Shores Lagoon | pond | 0.32 | 0% | -122.25466, 37.52987 | [relation/1838347](https://www.openstreetmap.org/relation/1838347) |
| Open water | Rector Reservoir | reservoir | 0.32 | 0% | -122.33968, 38.44177 | [way/43194191](https://www.openstreetmap.org/way/43194191) |
| Salt ponds |  | salt_pond | 0.32 | 0% | -122.13791, 37.48643 | [way/1046300670](https://www.openstreetmap.org/way/1046300670) |
| Open water |  | reservoir | 0.32 | 0% | -122.29523, 38.22465 | [way/43194932](https://www.openstreetmap.org/way/43194932) |
| Open water | Lago Los Osos | water | 0.32 | 0% | -121.99695, 37.56988 | [relation/4430075](https://www.openstreetmap.org/relation/4430075) |
| Open water |  | water | 0.32 | 0% | -122.28885, 38.18315 | [way/43195063](https://www.openstreetmap.org/way/43195063) |
| Open water |  | water | 0.31 | 0% | -121.31469, 37.7762 | [way/23980858](https://www.openstreetmap.org/way/23980858) |
| Open water |  | water | 0.31 | 0% | -121.30874, 37.77822 | [way/23980861](https://www.openstreetmap.org/way/23980861) |
| Salt ponds |  | salt_pond | 0.31 | 0% | -122.19239, 37.49383 | [way/1180377768](https://www.openstreetmap.org/way/1180377768) |
| Open water |  | saltmarsh | 0.31 | 0% | -122.10062, 37.57952 | [way/28329531](https://www.openstreetmap.org/way/28329531) |
| Open water | Pacheco Pond | reservoir | 0.31 | 0% | -122.52803, 38.0734 | [relation/5980307](https://www.openstreetmap.org/relation/5980307) |
| Salt ponds | M27 | salt_pond | 0.30 | 0% | -122.02036, 37.50459 | [way/154428813](https://www.openstreetmap.org/way/154428813) |
| Open water |  | water | 0.30 | 0% | -122.37013, 38.61323 | [way/43202556](https://www.openstreetmap.org/way/43202556) |
| Open water | Bell Canyon Reservoir | reservoir | 0.30 | 0% | -122.48588, 38.55879 | [way/43193469](https://www.openstreetmap.org/way/43193469) |
| Marsh |  | saltmarsh | 0.30 | 0% | -122.49073, 38.06457 | [way/1196882887](https://www.openstreetmap.org/way/1196882887) |
| Open water | Redwood Shores Lagoon | pond | 0.29 | 0% | -122.24189, 37.54103 | [relation/1838348](https://www.openstreetmap.org/relation/1838348) |
| Open water |  | pond | 0.29 | 0% | -122.85739, 38.57132 | [way/238067243](https://www.openstreetmap.org/way/238067243) |
| Open water | Guadalupe Reservoir | reservoir | 0.29 | 0% | -121.87523, 37.19508 | [way/50372620](https://www.openstreetmap.org/way/50372620) |
| Open water | Lake Elsman | water | 0.29 | 0% | -121.92369, 37.12857 | [way/50372578](https://www.openstreetmap.org/way/50372578) |
| Marsh | Knapp Tract | saltmarsh | 0.29 | 0% | -122.02719, 37.45263 | [relation/442862](https://www.openstreetmap.org/relation/442862) |
| Open water |  | reservoir | 0.29 | 0% | -121.94872, 38.03983 | [way/35971450](https://www.openstreetmap.org/way/35971450) |
| Open water |  | water | 0.28 | 0% | -121.81979, 37.68005 | [way/23999374](https://www.openstreetmap.org/way/23999374) |
| Open water |  | stream | 0.28 | 0% | -122.83678, 38.44121 | [way/1463731411](https://www.openstreetmap.org/way/1463731411) |
| Marsh |  | marsh | 0.34 | 17% | -121.78487, 38.02264 | [relation/12405020](https://www.openstreetmap.org/relation/12405020) |
| Open water |  | river | 0.28 | 0% | -122.55884, 38.16886 | [way/4896904](https://www.openstreetmap.org/way/4896904) |
| Open water |  | reservoir | 0.28 | 0% | -122.29174, 38.22934 | [way/43194942](https://www.openstreetmap.org/way/43194942) |
| Open water | Valley Glen Drainage Pond | basin | 0.28 | 0% | -121.83473, 38.4278 | [relation/10116039](https://www.openstreetmap.org/relation/10116039) |
| Open water |  | water | 0.27 | 0% | -122.30559, 38.22323 | [relation/304027](https://www.openstreetmap.org/relation/304027) |
| Open water |  | water | 0.28 | 2% | -121.11194, 38.1947 | [way/26967151](https://www.openstreetmap.org/way/26967151) |
| Open water |  | water | 0.27 | 0% | -122.29618, 38.11554 | [way/205898846](https://www.openstreetmap.org/way/205898846) |
| Open water |  | water | 0.27 | 0% | -121.28815, 37.78068 | [way/25056620](https://www.openstreetmap.org/way/25056620) |
| Open water | Lake Benoist | reservoir | 0.27 | 0% | -122.86396, 38.51358 | [way/253129909](https://www.openstreetmap.org/way/253129909) |
| Marsh |  | saltmarsh | 0.28 | 2% | -122.48992, 38.1142 | [way/1109883174](https://www.openstreetmap.org/way/1109883174) |
| Open water | Mather Lake | reservoir | 0.27 | 0% | -121.25374, 38.55606 | [way/37048035](https://www.openstreetmap.org/way/37048035) |
| Open water |  | river | 0.27 | 0% | -121.76669, 38.04515 | [way/35972470](https://www.openstreetmap.org/way/35972470) |
| Open water |  | river | 0.30 | 11% | -122.01386, 37.43033 | [way/51960839](https://www.openstreetmap.org/way/51960839) |
| Open water |  | canal | 0.27 | 0% | -121.65548, 38.63284 | [way/36869660](https://www.openstreetmap.org/way/36869660) |
| Open water | Noyce Slough | river | 0.26 | 0% | -121.97542, 38.09454 | [way/603472196](https://www.openstreetmap.org/way/603472196) |
| Open water |  | lake | 0.26 | 0% | -121.31678, 38.52993 | [way/972496409](https://www.openstreetmap.org/way/972496409) |
| Open water |  | basin | 0.26 | 0% | -121.20678, 37.97144 | [way/958960377](https://www.openstreetmap.org/way/958960377) |
| Open water | Lake H | water | 0.26 | 0% | -121.84485, 37.68832 | [way/23999297](https://www.openstreetmap.org/way/23999297) |
| Marsh |  | marsh | 0.27 | 3% | -122.03267, 38.23203 | [way/121200635](https://www.openstreetmap.org/way/121200635) |
| Marsh | Triangle Marsh | saltmarsh | 0.31 | 17% | -121.9787, 37.45781 | [way/51736958](https://www.openstreetmap.org/way/51736958) |
| Open water | North Lagoon | lagoon | 0.26 | 0% | -122.29952, 37.85743 | [relation/38687](https://www.openstreetmap.org/relation/38687) |
| Marsh |  | marsh | 0.26 | 0% | -121.68796, 38.00091 | [way/1445742899](https://www.openstreetmap.org/way/1445742899) |
| Open water |  | water | 0.26 | 2% | -122.01463, 38.49155 | [relation/6027449](https://www.openstreetmap.org/relation/6027449) |
| Marsh | A20 | saltmarsh | 0.26 | 0% | -121.97103, 37.4649 | [way/51736942](https://www.openstreetmap.org/way/51736942) |
| Open water |  | water | 0.25 | 0% | -121.82498, 37.68651 | [way/23999369](https://www.openstreetmap.org/way/23999369) |
| Open water | Quail Lake | lake | 0.25 | 0% | -121.33577, 37.98989 | [way/25704702](https://www.openstreetmap.org/way/25704702) |
| Open water | Belvedere Lagoon | water | 0.25 | 0% | -122.46692, 37.87807 | [relation/3226333](https://www.openstreetmap.org/relation/3226333) |
| Open water | Contra Loma Reservoir | reservoir | 0.25 | 0% | -121.82629, 37.97432 | [way/35837042](https://www.openstreetmap.org/way/35837042) |
| Open water | Ogier Ponds | water | 0.25 | 0% | -121.68858, 37.17958 | [relation/409594](https://www.openstreetmap.org/relation/409594) |
| Open water | Lake Greenhaven | lake | 0.25 | 0% | -121.53547, 38.50854 | [way/32496373](https://www.openstreetmap.org/way/32496373) |
| Open water | Santa Rosa Creek Reservoir | reservoir | 0.25 | 0% | -122.65314, 38.4549 | [relation/270024](https://www.openstreetmap.org/relation/270024) |
| Marsh |  | marsh | 0.25 | 0% | -122.01411, 38.08365 | [way/664728604](https://www.openstreetmap.org/way/664728604) |
| Open water |  | pond | 0.25 | 0% | -122.39109, 37.96306 | [way/1153598503](https://www.openstreetmap.org/way/1153598503) |
| Marsh |  | marsh | 0.25 | 0% | -121.53536, 37.70614 | [way/1047001905](https://www.openstreetmap.org/way/1047001905) |
| Open water |  | water | 0.25 | 0% | -122.52686, 38.0086 | [relation/13591892](https://www.openstreetmap.org/relation/13591892) |
| Open water |  | water | 0.24 | 0% | -122.30772, 38.1958 | [way/43194990](https://www.openstreetmap.org/way/43194990) |
| Open water |  | salt_pond | 0.24 | 0% | -121.94716, 38.08346 | [way/603472194](https://www.openstreetmap.org/way/603472194) |
| Open water |  | lake | 0.24 | 0% | -121.06803, 38.50583 | [way/147942159](https://www.openstreetmap.org/way/147942159) |
| Open water |  | water | 0.24 | 0% | -122.28563, 38.1855 | [way/43195064](https://www.openstreetmap.org/way/43195064) |
| Open water |  | water | 0.24 | 0% | -122.30218, 38.19665 | [way/43194982](https://www.openstreetmap.org/way/43194982) |
| Marsh |  | reedbed | 0.24 | 0% | -122.06362, 37.42605 | [way/124334679](https://www.openstreetmap.org/way/124334679) |
| Open water |  | water | 0.24 | 0% | -122.08586, 37.5388 | [way/23628961](https://www.openstreetmap.org/way/23628961) |
| Intertidal flats |  | tidalflat | 0.24 | 0% | -122.49741, 38.06318 | [way/1196882900](https://www.openstreetmap.org/way/1196882900) |
| Marsh |  | marsh | 0.39 | 38% | -121.48544, 38.03101 | [relation/1240907](https://www.openstreetmap.org/relation/1240907) |
| Salt ponds |  | salt_pond | 0.24 | 0% | -122.20585, 37.49465 | [way/1180377764](https://www.openstreetmap.org/way/1180377764) |
| Open water |  | pond | 0.23 | 0% | -122.03621, 38.04212 | [relation/9200601](https://www.openstreetmap.org/relation/9200601) |
| Open water |  | water | 0.23 | 0% | -121.79587, 37.65169 | [way/24299458](https://www.openstreetmap.org/way/24299458) |
| Open water |  | water | 0.23 | 0% | -122.2966, 38.19853 | [way/43194994](https://www.openstreetmap.org/way/43194994) |
| Intertidal flats |  | mud | 0.23 | 0% | -122.02626, 37.45838 | [way/51736890](https://www.openstreetmap.org/way/51736890) |
| Open water |  | pond | 0.23 | 0% | -122.86111, 38.57792 | [way/238067239](https://www.openstreetmap.org/way/238067239) |
| Marsh |  | marsh | 0.23 | 0% | -122.36203, 37.97721 | [way/828262080](https://www.openstreetmap.org/way/828262080) |
| Open water |  | water | 0.23 | 0% | -121.25569, 38.45367 | [way/147942369](https://www.openstreetmap.org/way/147942369) |
| Salt ponds |  | salt_pond | 0.23 | 0% | -122.20821, 37.49553 | [way/1180377761](https://www.openstreetmap.org/way/1180377761) |
| Marsh |  | marsh | 0.29 | 22% | -122.06321, 38.00719 | [relation/8414028](https://www.openstreetmap.org/relation/8414028) |
| Open water |  | water | 0.23 | 0% | -121.82674, 38.27083 | [way/1366090682](https://www.openstreetmap.org/way/1366090682) |
| Open water |  | water | 0.23 | 0% | -122.38841, 38.60363 | [way/33868251](https://www.openstreetmap.org/way/33868251) |
| Open water |  | basin | 0.22 | 0% | -121.48449, 38.60444 | [way/147937500](https://www.openstreetmap.org/way/147937500) |
| Marsh |  | saltmarsh | 0.22 | 0% | -122.47722, 38.11664 | [way/1109883175](https://www.openstreetmap.org/way/1109883175) |
| Marsh | Freeman Island | marsh | 0.33 | 33% | -121.98661, 38.07985 | [way/664705358](https://www.openstreetmap.org/way/664705358) |
| Open water |  | water | 0.22 | 0% | -122.29966, 38.19777 | [way/43194988](https://www.openstreetmap.org/way/43194988) |
| Open water | Blodgett Reservoir | reservoir | 0.22 | 0% | -121.21041, 38.52021 | [way/32759995](https://www.openstreetmap.org/way/32759995) |
| Salt ponds | M28 | salt_pond | 0.22 | 0% | -122.02121, 37.50067 | [way/154428807](https://www.openstreetmap.org/way/154428807) |
| Marsh |  | marsh | 0.22 | 0% | -121.36067, 37.99496 | [way/82589407](https://www.openstreetmap.org/way/82589407) |
| Open water |  | water | 0.22 | 0% | -122.30988, 38.19395 | [way/43194985](https://www.openstreetmap.org/way/43194985) |
| Open water |  | water | 0.22 | 0% | -122.30196, 38.18921 | [way/43195024](https://www.openstreetmap.org/way/43195024) |
| Marsh |  | saltmarsh | 0.22 | 0% | -122.13407, 37.62663 | [way/27284780](https://www.openstreetmap.org/way/27284780) |
| Open water |  | water | 0.22 | 0% | -122.77451, 38.37037 | [way/34032649](https://www.openstreetmap.org/way/34032649) |
| Open water | Antioch Municipal Reservoir | reservoir | 0.22 | 0% | -121.80743, 37.97481 | [way/31552297](https://www.openstreetmap.org/way/31552297) |
| Intertidal flats |  | mud | 0.21 | 0% | -122.2909, 38.25925 | [way/1066479418](https://www.openstreetmap.org/way/1066479418) |
| Salt ponds | M10A | salt_pond | 0.21 | 0% | -122.02895, 37.50201 | [way/154428792](https://www.openstreetmap.org/way/154428792) |
| Open water | McCoy Basin | water | 0.21 | 0% | -121.99318, 38.27631 | [way/121201315](https://www.openstreetmap.org/way/121201315) |
| Salt ponds |  | salt_pond | 0.21 | 0% | -122.20356, 37.49419 | [way/1180377765](https://www.openstreetmap.org/way/1180377765) |
| Open water |  | river | 0.25 | 17% | -122.50584, 38.09096 | [way/392014214](https://www.openstreetmap.org/way/392014214) |
| Open water | Rainbow Lake | lake | 0.21 | 0% | -122.00865, 37.5726 | [way/156135386](https://www.openstreetmap.org/way/156135386) |
| Salt ponds |  | salt_pond | 0.21 | 0% | -122.01999, 37.51013 | [way/1097037161](https://www.openstreetmap.org/way/1097037161) |
| Open water | Vasona Reservoir | reservoir | 0.21 | 0% | -121.96755, 37.24426 | [relation/409592](https://www.openstreetmap.org/relation/409592) |
| Marsh |  | marsh | 0.21 | 0% | -121.37978, 38.04428 | [way/82589839](https://www.openstreetmap.org/way/82589839) |
| Open water | Almaden Reservoir | reservoir | 0.20 | 0% | -121.83337, 37.16257 | [way/50372591](https://www.openstreetmap.org/way/50372591) |
| Open water |  | water | 0.20 | 0% | -122.29372, 38.19894 | [way/43194993](https://www.openstreetmap.org/way/43194993) |
| Open water |  | water | 0.20 | 0% | -121.49247, 38.4277 | [relation/19983303](https://www.openstreetmap.org/relation/19983303) |
| Salt ponds |  | salt_pond | 0.20 | 0% | -122.02749, 37.51377 | [way/154428793](https://www.openstreetmap.org/way/154428793) |
| Open water | Felt Lake | reservoir | 0.20 | 0% | -122.18434, 37.39151 | [way/50372756](https://www.openstreetmap.org/way/50372756) |
| Salt ponds |  | salt_pond | 0.20 | 0% | -122.19631, 37.51003 | [way/1180377774](https://www.openstreetmap.org/way/1180377774) |
| Open water | Lake Cunningham | lake | 0.20 | 0% | -121.80882, 37.33607 | [relation/409596](https://www.openstreetmap.org/relation/409596) |
| Open water |  | water | 0.20 | 0% | -121.5851, 38.08431 | [way/123075261](https://www.openstreetmap.org/way/123075261) |
| Marsh | Cogswell Marsh | saltmarsh | 0.20 | 0% | -122.15035, 37.63321 | [way/27284837](https://www.openstreetmap.org/way/27284837) |
| Open water |  | water | 0.21 | 5% | -122.30768, 38.18883 | [way/43194977](https://www.openstreetmap.org/way/43194977) |
| Marsh |  | marsh | 0.25 | 18% | -121.52981, 37.92816 | [way/82588936](https://www.openstreetmap.org/way/82588936) |
| Marsh |  | saltmarsh | 0.23 | 13% | -122.06694, 37.44028 | [way/1202279443](https://www.openstreetmap.org/way/1202279443) |
| Marsh |  | marsh | 0.20 | 0% | -122.05739, 38.01987 | [relation/8414026](https://www.openstreetmap.org/relation/8414026) |
| Marsh |  | saltmarsh | 0.20 | 0% | -122.15377, 37.65398 | [way/27284786](https://www.openstreetmap.org/way/27284786) |
| Open water |  | water | 0.20 | 0% | -121.30009, 37.76378 | [way/82590542](https://www.openstreetmap.org/way/82590542) |
| Open water | Miller Lake | lake | 0.20 | 0% | -121.20992, 37.66807 | [relation/19131493](https://www.openstreetmap.org/relation/19131493) |
| Marsh |  | saltmarsh | 0.20 | 0% | -122.45934, 38.11945 | [way/1109884336](https://www.openstreetmap.org/way/1109884336) |
| Marsh |  | marsh | 0.28 | 30% | -121.49611, 38.03113 | [way/82588820](https://www.openstreetmap.org/way/82588820) |
| Intertidal flats |  | tidalflat | 0.19 | 0% | -122.51866, 38.06743 | [relation/16186569](https://www.openstreetmap.org/relation/16186569) |
| Open water |  | water | 0.19 | 0% | -121.36281, 38.30681 | [way/147947223](https://www.openstreetmap.org/way/147947223) |
| Intertidal flats |  | tidalflat | 0.19 | 0% | -122.29628, 38.25835 | [way/1066534247](https://www.openstreetmap.org/way/1066534247) |
| Marsh | H.A.R.D. Marsh | saltmarsh | 0.19 | 0% | -122.14269, 37.62585 | [way/27284787](https://www.openstreetmap.org/way/27284787) |
| Open water | Lake Chabot | lake | 0.19 | 0% | -122.23483, 38.13636 | [way/32910719](https://www.openstreetmap.org/way/32910719) |
| Open water | Shoreline Lake | reservoir | 0.19 | 0% | -122.09182, 37.43273 | [relation/409589](https://www.openstreetmap.org/relation/409589) |
| Marsh |  | saltmarsh | 0.20 | 3% | -122.49863, 38.11461 | [way/1109883171](https://www.openstreetmap.org/way/1109883171) |
| Salt ponds |  | salt_pond | 0.19 | 0% | -122.19438, 37.49989 | [way/1180377758](https://www.openstreetmap.org/way/1180377758) |
| Open water |  | water | 0.19 | 0% | -121.91087, 38.03854 | [way/35734772](https://www.openstreetmap.org/way/35734772) |
| Open water | Lake Lincoln | lake | 0.19 | 0% | -121.36319, 37.99962 | [way/25862705](https://www.openstreetmap.org/way/25862705) |
| Open water |  | basin | 0.19 | 0% | -121.87178, 37.57991 | [way/1284557168](https://www.openstreetmap.org/way/1284557168) |
| Marsh |  | saltmarsh | 0.25 | 23% | -122.24855, 37.55348 | [way/138290985](https://www.openstreetmap.org/way/138290985) |
| Marsh |  | marsh | 0.21 | 12% | -121.96308, 38.07781 | [relation/13645792](https://www.openstreetmap.org/relation/13645792) |
| Marsh |  | marsh | 0.19 | 0% | -121.95829, 38.04543 | [way/123075455](https://www.openstreetmap.org/way/123075455) |
| Marsh | Harvey Marsh | marsh | 0.19 | 0% | -121.98377, 37.41577 | [way/709287508](https://www.openstreetmap.org/way/709287508) |
| Open water | Alameda Creek | river | 0.19 | 0% | -121.97713, 37.5727 | [relation/5150327](https://www.openstreetmap.org/relation/5150327) |
| Salt ponds |  | salt_pond | 0.19 | 0% | -122.02573, 37.51581 | [way/1097037167](https://www.openstreetmap.org/way/1097037167) |
| Marsh |  | marsh | 0.18 | 0% | -122.14296, 37.48319 | [way/28571494](https://www.openstreetmap.org/way/28571494) |
| Open water |  | water | 0.18 | 0% | -121.36285, 37.98289 | [way/25879108](https://www.openstreetmap.org/way/25879108) |
| Marsh |  | marsh | 0.18 | 0% | -121.04964, 37.50569 | [way/1366091158](https://www.openstreetmap.org/way/1366091158) |
| Open water |  | river | 0.18 | 0% | -121.32562, 37.96322 | [way/884225147](https://www.openstreetmap.org/way/884225147) |
| Marsh |  | marsh | 0.19 | 5% | -122.06368, 38.19102 | [way/1278917870](https://www.openstreetmap.org/way/1278917870) |
| Open water |  | water | 0.18 | 0% | -122.30491, 38.1957 | [way/43194986](https://www.openstreetmap.org/way/43194986) |
| Open water | Lake Frey | reservoir | 0.18 | 0% | -122.18951, 38.29246 | [way/570581424](https://www.openstreetmap.org/way/570581424) |
| Salt ponds |  | salt_pond | 0.18 | 0% | -122.01854, 37.5121 | [way/1097037162](https://www.openstreetmap.org/way/1097037162) |
| Open water |  | reservoir | 0.18 | 0% | -121.45418, 38.21506 | [way/232061745](https://www.openstreetmap.org/way/232061745) |
| Open water |  | saltmarsh | 0.18 | 0% | -122.10535, 37.51616 | [way/266512683](https://www.openstreetmap.org/way/266512683) |
| Marsh | Whittel Marsh | saltmarsh | 0.18 | 3% | -122.35566, 38.00697 | [relation/37672](https://www.openstreetmap.org/relation/37672) |
| Marsh |  | marsh | 0.29 | 40% | -121.52956, 38.0493 | [way/82589346](https://www.openstreetmap.org/way/82589346) |
| Salt ponds |  | salt_pond | 0.17 | 0% | -122.20051, 37.50064 | [way/1180377757](https://www.openstreetmap.org/way/1180377757) |
| Salt ponds |  | salt_pond | 0.18 | 5% | -121.87932, 38.08838 | [way/1284223935](https://www.openstreetmap.org/way/1284223935) |
| Intertidal flats |  | tidalflat | 0.17 | 0% | -122.49322, 38.06093 | [way/1196882918](https://www.openstreetmap.org/way/1196882918) |
| Open water |  | water | 0.17 | 0% | -122.30496, 38.18807 | [way/43195018](https://www.openstreetmap.org/way/43195018) |
| Open water | Lake Wilson | pond | 0.17 | 0% | -122.85748, 38.51916 | [way/253129911](https://www.openstreetmap.org/way/253129911) |
| Open water |  | lake | 0.17 | 0% | -121.47183, 38.41085 | [way/32006099](https://www.openstreetmap.org/way/32006099) |
| Open water |  | water | 0.17 | 0% | -121.53674, 37.80283 | [way/172600448](https://www.openstreetmap.org/way/172600448) |
| Open water |  | saltmarsh | 0.17 | 0% | -122.02587, 37.42476 | [way/51736766](https://www.openstreetmap.org/way/51736766) |
| Marsh |  | reedbed | 0.17 | 0% | -122.52937, 38.07557 | [relation/5980308](https://www.openstreetmap.org/relation/5980308) |
| Open water |  | water | 0.16 | 0% | -122.37492, 38.14867 | [way/43195195](https://www.openstreetmap.org/way/43195195) |
| Open water | Rodeo Lagoon | lagoon | 0.16 | 0% | -122.53166, 37.83079 | [relation/11498133](https://www.openstreetmap.org/relation/11498133) |
| Marsh |  | saltmarsh | 0.16 | 0% | -122.51203, 38.01731 | [relation/13592117](https://www.openstreetmap.org/relation/13592117) |
| Open water | Grant Lake | water | 0.16 | 0% | -121.71889, 37.34554 | [relation/409597](https://www.openstreetmap.org/relation/409597) |
| Open water |  | water | 0.16 | 0% | -122.66041, 37.90679 | [way/28410382](https://www.openstreetmap.org/way/28410382) |
| Marsh |  | marsh | 0.16 | 0% | -121.50164, 38.01267 | [way/82590710](https://www.openstreetmap.org/way/82590710) |
| Open water |  | water | 0.15 | 0% | -121.62062, 38.48875 | [way/145660320](https://www.openstreetmap.org/way/145660320) |
| Marsh |  | saltmarsh | 0.15 | 0% | -122.08274, 37.4394 | [way/1202278005](https://www.openstreetmap.org/way/1202278005) |
| Marsh |  | marsh | 0.25 | 38% | -121.52866, 37.95303 | [way/82589264](https://www.openstreetmap.org/way/82589264) |
| Marsh |  | marsh | 0.21 | 28% | -121.62371, 38.00411 | [way/82590427](https://www.openstreetmap.org/way/82590427) |
| Salt ponds |  | salt_pond | 0.15 | 0% | -122.02449, 37.51787 | [way/1097037166](https://www.openstreetmap.org/way/1097037166) |
| Open water |  | river | 0.15 | 0% | -121.502, 38.25698 | [way/33786783](https://www.openstreetmap.org/way/33786783) |
| Open water | Grant Lake | water | 0.15 | 0% | -121.71898, 37.34574 | [way/50372813](https://www.openstreetmap.org/way/50372813) |
| Open water | Lodi Lake | lake | 0.15 | 0% | -121.29626, 38.14727 | [way/142507792](https://www.openstreetmap.org/way/142507792) |
| Marsh |  | marsh | 0.17 | 12% | -121.50115, 38.05005 | [relation/1240906](https://www.openstreetmap.org/relation/1240906) |
| Open water |  | pond | 0.15 | 0% | -122.03843, 38.05074 | [relation/9200600](https://www.openstreetmap.org/relation/9200600) |
| Salt ponds |  | salt_pond | 0.15 | 0% | -122.01708, 37.51396 | [way/1097037163](https://www.openstreetmap.org/way/1097037163) |
| Open water |  | water | 0.15 | 0% | -122.30783, 38.18783 | [way/43195016](https://www.openstreetmap.org/way/43195016) |
| Intertidal flats |  | mud | 0.15 | 0% | -122.02272, 37.4525 | [way/51736896](https://www.openstreetmap.org/way/51736896) |
| Open water |  | water | 0.15 | 0% | -121.18571, 38.37198 | [way/147945466](https://www.openstreetmap.org/way/147945466) |
| Open water | Lynwood Stormwater Basin | water | 0.15 | 0% | -122.55103, 38.0925 | [relation/5875997](https://www.openstreetmap.org/relation/5875997) |
| Marsh | Farmers Basin | swamp | 0.15 | 0% | -122.53452, 38.09101 | [way/355758892](https://www.openstreetmap.org/way/355758892) |
| Marsh |  | marsh | 0.15 | 0% | -122.07905, 38.00851 | [relation/6947034](https://www.openstreetmap.org/relation/6947034) |
| Open water | Milliken Reservoir | reservoir | 0.15 | 0% | -122.22898, 38.38158 | [way/43194316](https://www.openstreetmap.org/way/43194316) |
| Marsh |  | saltmarsh | 0.15 | 0% | -122.44343, 38.12583 | [way/1109884332](https://www.openstreetmap.org/way/1109884332) |
| Marsh | South Marsh | marsh | 0.15 | 0% | -122.08611, 37.54762 | [way/28316405](https://www.openstreetmap.org/way/28316405) |
| Open water | Russian River | river | 0.15 | 0% | -122.85872, 38.56633 | [relation/6486857](https://www.openstreetmap.org/relation/6486857) |
| Open water |  | wastewater | 0.14 | 0% | -121.08236, 37.52281 | [relation/18766343](https://www.openstreetmap.org/relation/18766343) |
| Intertidal flats | Horseshoe Pond | tidalflat | 0.14 | 0% | -122.95226, 38.03394 | [way/28925802](https://www.openstreetmap.org/way/28925802) |
| Open water |  | pond | 0.14 | 0% | -122.51981, 38.12693 | [way/1109860823](https://www.openstreetmap.org/way/1109860823) |
| Marsh |  | marsh | 0.14 | 0% | -121.69101, 38.00286 | [way/1445742901](https://www.openstreetmap.org/way/1445742901) |
| Open water |  | water | 0.14 | 0% | -121.286, 37.73836 | [relation/1240922](https://www.openstreetmap.org/relation/1240922) |
| Open water | Coyote Pond | lake | 0.14 | 0% | -121.75656, 37.23134 | [way/50418946](https://www.openstreetmap.org/way/50418946) |
| Salt ponds |  | salt_pond | 0.14 | 0% | -122.02254, 37.51898 | [way/1097037165](https://www.openstreetmap.org/way/1097037165) |
| Open water |  | river | 0.15 | 5% | -122.32149, 38.19955 | [way/1496822110](https://www.openstreetmap.org/way/1496822110) |
| Marsh |  | marsh | 0.18 | 20% | -121.56985, 37.95594 | [way/82588801](https://www.openstreetmap.org/way/82588801) |
| Open water |  | lake | 0.14 | 0% | -121.07514, 38.51037 | [way/147942355](https://www.openstreetmap.org/way/147942355) |
| Marsh |  | marsh | 0.14 | 0% | -122.28078, 38.01714 | [way/1165291965](https://www.openstreetmap.org/way/1165291965) |
| Marsh |  | saltmarsh | 0.15 | 8% | -122.08908, 37.44885 | [way/1202270999](https://www.openstreetmap.org/way/1202270999) |
| Marsh |  | marsh | 0.18 | 23% | -121.45557, 38.0035 | [way/82588844](https://www.openstreetmap.org/way/82588844) |
| Open water |  | water | 0.14 | 0% | -121.72793, 38.29691 | [way/1365784247](https://www.openstreetmap.org/way/1365784247) |
| Open water | Arroyo de los Frijoles | reservoir | 0.14 | 0% | -122.36425, 37.20132 | [way/30242121](https://www.openstreetmap.org/way/30242121) |
| Marsh |  | marsh | 0.14 | 0% | -121.65098, 38.0151 | [relation/1240919](https://www.openstreetmap.org/relation/1240919) |
| Open water |  | water | 0.14 | 0% | -121.20832, 38.37125 | [way/147945964](https://www.openstreetmap.org/way/147945964) |
| Open water |  | water | 0.14 | 0% | -122.26338, 37.76507 | [way/43985964](https://www.openstreetmap.org/way/43985964) |
| Marsh |  | saltmarsh | 0.14 | 0% | -122.49282, 37.62578 | [way/1127916788](https://www.openstreetmap.org/way/1127916788) |
| Open water |  | water | 0.14 | 0% | -121.4849, 38.02843 | [way/82589383](https://www.openstreetmap.org/way/82589383) |
| Open water |  | water | 0.13 | 0% | -121.48482, 38.44042 | [way/147944338](https://www.openstreetmap.org/way/147944338) |
| Open water | Moskowitz Reservoir | reservoir | 0.13 | 0% | -122.19161, 38.45775 | [way/43195700](https://www.openstreetmap.org/way/43195700) |
| Marsh | Cogswell Marsh | saltmarsh | 0.13 | 0% | -122.15041, 37.63996 | [way/28458949](https://www.openstreetmap.org/way/28458949) |
| Marsh |  | marsh | 0.13 | 0% | -121.53343, 38.02951 | [way/82591022](https://www.openstreetmap.org/way/82591022) |
| Marsh |  | marsh | 0.13 | 0% | -122.81305, 38.06037 | [way/1458844942](https://www.openstreetmap.org/way/1458844942) |
| Marsh |  | saltmarsh | 0.15 | 13% | -122.52347, 37.88859 | [way/544282885](https://www.openstreetmap.org/way/544282885) |
| Open water |  | water | 0.13 | 0% | -121.25462, 38.55593 | [way/938234379](https://www.openstreetmap.org/way/938234379) |
| Marsh |  | marsh | 0.13 | 0% | -121.23849, 38.53626 | [way/147935883](https://www.openstreetmap.org/way/147935883) |
| Salt ponds |  | salt_pond | 0.13 | 0% | -122.01591, 37.51578 | [way/1097037164](https://www.openstreetmap.org/way/1097037164) |
| Open water | Lake Lucerne | reservoir | 0.13 | 0% | -122.40145, 37.22413 | [way/30240715](https://www.openstreetmap.org/way/30240715) |
| Open water |  | canal | 0.13 | 0% | -121.40116, 38.0926 | [way/184369504](https://www.openstreetmap.org/way/184369504) |
| Open water |  | river | 0.13 | 0% | -121.34938, 38.04308 | [way/480473305](https://www.openstreetmap.org/way/480473305) |
| Open water | Mississippi Lake | water | 0.13 | 0% | -121.41917, 37.20108 | [way/70393673](https://www.openstreetmap.org/way/70393673) |
| Marsh |  | marsh | 0.13 | 0% | -121.20277, 37.65287 | [relation/19314332](https://www.openstreetmap.org/relation/19314332) |
| Open water | Lake Dalwigk | lake | 0.13 | 0% | -122.24201, 38.09254 | [way/43195271](https://www.openstreetmap.org/way/43195271) |
| Open water | O'Neill Slough | river | 0.13 | 0% | -122.26522, 37.53216 | [way/484988076](https://www.openstreetmap.org/way/484988076) |
| Open water |  | water | 0.13 | 0% | -121.82515, 37.67854 | [way/23999306](https://www.openstreetmap.org/way/23999306) |
| Open water |  | water | 0.13 | 0% | -121.87329, 38.10514 | [way/1286316721](https://www.openstreetmap.org/way/1286316721) |
| Open water |  | water | 0.13 | 0% | -122.53047, 38.09963 | [way/355604696](https://www.openstreetmap.org/way/355604696) |
| Marsh | West Deer Island Basin | marsh | 0.13 | 0% | -122.55559, 38.0981 | [way/1152572395](https://www.openstreetmap.org/way/1152572395) |
| Marsh |  | marsh | 0.18 | 30% | -121.48252, 38.03635 | [relation/1240925](https://www.openstreetmap.org/relation/1240925) |
| Open water |  | pond | 0.13 | 0% | -122.03489, 38.03862 | [relation/9200602](https://www.openstreetmap.org/relation/9200602) |
| Intertidal flats |  | tidalflat | 0.13 | 0% | -122.49606, 38.06811 | [way/1196882898](https://www.openstreetmap.org/way/1196882898) |
| Open water | Almaden Lake | lake | 0.13 | 0% | -121.87161, 37.2409 | [relation/303147](https://www.openstreetmap.org/relation/303147) |
| Open water |  | water | 0.13 | 0% | -122.28059, 38.42835 | [way/43194229](https://www.openstreetmap.org/way/43194229) |
| Marsh | Harriet Mundy Marsh | marsh | 0.14 | 13% | -122.10295, 37.4602 | [way/835856939](https://www.openstreetmap.org/way/835856939) |
| Open water |  | pond | 0.13 | 0% | -122.12669, 37.61587 | [relation/19051499](https://www.openstreetmap.org/relation/19051499) |
| Open water | William B. Pond | pond | 0.12 | 0% | -121.33379, 38.58217 | [relation/173001](https://www.openstreetmap.org/relation/173001) |
| Open water |  | stream | 0.12 | 0% | -122.05261, 38.03901 | [way/602341046](https://www.openstreetmap.org/way/602341046) |
| Salt ponds |  | salt_pond | 0.12 | 0% | -122.19559, 37.50519 | [way/1180377773](https://www.openstreetmap.org/way/1180377773) |
| Open water |  | water | 0.12 | 0% | -121.5773, 38.52906 | [way/336931062](https://www.openstreetmap.org/way/336931062) |
| Open water |  | pond | 0.12 | 0% | -121.19508, 38.33937 | [relation/19466700](https://www.openstreetmap.org/relation/19466700) |
| Open water |  | water | 0.12 | 0% | -122.87532, 38.65066 | [way/28949342](https://www.openstreetmap.org/way/28949342) |
| Open water |  | water | 0.12 | 0% | -121.29724, 38.42299 | [way/499377516](https://www.openstreetmap.org/way/499377516) |
| Open water |  | water | 0.12 | 0% | -122.7714, 38.37108 | [way/34031967](https://www.openstreetmap.org/way/34031967) |
| Open water |  | water | 0.13 | 5% | -121.48924, 38.03244 | [way/82588535](https://www.openstreetmap.org/way/82588535) |
| Marsh |  | marsh | 0.17 | 28% | -122.1439, 38.02192 | [way/464443552](https://www.openstreetmap.org/way/464443552) |
| Marsh |  | marsh | 0.12 | 0% | -121.20346, 37.6492 | [relation/19339528](https://www.openstreetmap.org/relation/19339528) |
| Open water |  | water | 0.12 | 0% | -121.53937, 37.31472 | [way/43448755](https://www.openstreetmap.org/way/43448755) |
| Open water |  | water | 0.12 | 0% | -121.05624, 38.30622 | [way/147943546](https://www.openstreetmap.org/way/147943546) |
| Open water |  | basin | 0.12 | 0% | -121.84343, 37.69357 | [way/1133901892](https://www.openstreetmap.org/way/1133901892) |
| Open water |  | canal | 0.12 | 0% | -121.39488, 38.08082 | [way/184370337](https://www.openstreetmap.org/way/184370337) |
| Marsh |  | marsh | 0.16 | 25% | -121.78176, 38.02892 | [way/157804488](https://www.openstreetmap.org/way/157804488) |
| Marsh |  | saltmarsh | 0.12 | 0% | -122.06953, 37.43316 | [way/364545930](https://www.openstreetmap.org/way/364545930) |
| Open water |  | water | 0.13 | 8% | -121.67062, 38.0737 | [way/123074759](https://www.openstreetmap.org/way/123074759) |
| Open water |  | water | 0.12 | 0% | -122.38406, 37.94054 | [way/307270215](https://www.openstreetmap.org/way/307270215) |
| Open water |  | water | 0.12 | 0% | -121.04882, 38.13713 | [way/82588676](https://www.openstreetmap.org/way/82588676) |
| Marsh |  | saltmarsh | 0.11 | 0% | -123.03475, 38.31602 | [way/1287839916](https://www.openstreetmap.org/way/1287839916) |
| Open water |  | water | 0.11 | 0% | -121.83387, 37.68632 | [way/23999333](https://www.openstreetmap.org/way/23999333) |
| Marsh |  | marsh | 0.17 | 34% | -121.31777, 37.7639 | [way/82588863](https://www.openstreetmap.org/way/82588863) |
| Marsh |  | saltmarsh | 0.12 | 5% | -122.27427, 38.1172 | [way/1184765458](https://www.openstreetmap.org/way/1184765458) |
| Open water |  | water | 0.11 | 0% | -121.15902, 38.47368 | [way/147946138](https://www.openstreetmap.org/way/147946138) |
| Open water |  | water | 0.11 | 0% | -121.82235, 37.66548 | [way/43985949](https://www.openstreetmap.org/way/43985949) |
| Open water |  | river | 0.11 | 0% | -121.03913, 37.29335 | [way/76089310](https://www.openstreetmap.org/way/76089310) |
| Marsh |  | saltmarsh | 0.11 | 0% | -123.03831, 38.31883 | [way/1287839915](https://www.openstreetmap.org/way/1287839915) |
| Open water | Ogier Ponds No. 2 | water | 0.11 | 0% | -121.6907, 37.18021 | [way/884212409](https://www.openstreetmap.org/way/884212409) |
| Open water |  | pond | 0.11 | 0% | -122.11882, 37.61527 | [way/1381849732](https://www.openstreetmap.org/way/1381849732) |
| Open water |  | canal | 0.11 | 0% | -121.41175, 38.12161 | [way/184369496](https://www.openstreetmap.org/way/184369496) |
| Open water |  | wastewater | 0.11 | 0% | -121.41608, 37.77258 | [way/82589845](https://www.openstreetmap.org/way/82589845) |
| Open water | River Lake | lake | 0.11 | 0% | -121.52793, 38.4811 | [way/32539684](https://www.openstreetmap.org/way/32539684) |
| Intertidal flats |  | mud | 0.11 | 0% | -122.02536, 37.45535 | [way/51736875](https://www.openstreetmap.org/way/51736875) |
| Open water | Marsh Creek Reservoir | reservoir | 0.11 | 0% | -121.72588, 37.88747 | [way/35491574](https://www.openstreetmap.org/way/35491574) |
| Open water | Winery Lake | lake | 0.11 | 0% | -122.35329, 38.25978 | [way/33590402](https://www.openstreetmap.org/way/33590402) |
| Salt ponds |  | salt_pond | 0.11 | 0% | -122.21082, 37.49479 | [way/1180377762](https://www.openstreetmap.org/way/1180377762) |
| Open water |  | water | 0.11 | 0% | -122.31506, 38.20931 | [way/43195315](https://www.openstreetmap.org/way/43195315) |
| Marsh |  | marsh | 0.11 | 3% | -121.79489, 38.25649 | [way/1364886981](https://www.openstreetmap.org/way/1364886981) |
| Open water | Lowry Lake | lake | 0.11 | 0% | -121.34444, 37.81186 | [way/967395332](https://www.openstreetmap.org/way/967395332) |
| Open water | Lake Lagunita | basin | 0.11 | 0% | -122.17622, 37.42235 | [way/1357657104](https://www.openstreetmap.org/way/1357657104) |
| Open water |  | water | 0.11 | 0% | -122.79253, 38.40357 | [way/391691223](https://www.openstreetmap.org/way/391691223) |
| Marsh |  | marsh | 0.11 | 0% | -121.20156, 37.66951 | [relation/19131761](https://www.openstreetmap.org/relation/19131761) |
| Marsh |  | saltmarsh | 0.11 | 0% | -122.44753, 38.12426 | [way/1109884331](https://www.openstreetmap.org/way/1109884331) |
| Open water | Green Lake | lake | 0.11 | 0% | -121.5973, 38.56068 | [way/145660372](https://www.openstreetmap.org/way/145660372) |
| Marsh |  | saltmarsh | 0.11 | 0% | -122.52236, 37.88338 | [way/544283701](https://www.openstreetmap.org/way/544283701) |
| Open water |  | water | 0.11 | 0% | -121.25597, 38.36175 | [way/147946691](https://www.openstreetmap.org/way/147946691) |
| Marsh |  | marsh | 0.11 | 0% | -122.7989, 38.05496 | [way/1502552673](https://www.openstreetmap.org/way/1502552673) |
| Open water |  | water | 0.11 | 0% | -121.43356, 38.4123 | [way/37396577](https://www.openstreetmap.org/way/37396577) |
| Marsh |  | marsh | 0.11 | 0% | -121.79818, 38.26167 | [way/1365436105](https://www.openstreetmap.org/way/1365436105) |
| Open water |  | river | 0.10 | 0% | -122.94951, 38.31313 | [way/311574379](https://www.openstreetmap.org/way/311574379) |
| Marsh |  | saltmarsh | 0.10 | 0% | -122.02569, 37.42104 | [way/28617623](https://www.openstreetmap.org/way/28617623) |
| Open water |  | wastewater | 0.10 | 0% | -121.0813, 38.48329 | [way/1423141035](https://www.openstreetmap.org/way/1423141035) |
| Marsh | Breuner Marsh | saltmarsh | 0.10 | 0% | -122.35858, 37.99041 | [way/27759880](https://www.openstreetmap.org/way/27759880) |
| Open water |  | canal | 0.10 | 0% | -121.41377, 38.13204 | [way/184368604](https://www.openstreetmap.org/way/184368604) |
| Open water | Shinn Pond | pond | 0.10 | 0% | -121.98796, 37.57167 | [way/155212191](https://www.openstreetmap.org/way/155212191) |
| Open water |  | wetland | 0.10 | 0% | -122.51394, 38.06369 | [relation/16183880](https://www.openstreetmap.org/relation/16183880) |
| Open water |  | saltmarsh | 0.10 | 0% | -122.10069, 37.56792 | [way/28329524](https://www.openstreetmap.org/way/28329524) |
| Open water |  | pond | 0.10 | 0% | -122.85496, 38.53805 | [way/253130254](https://www.openstreetmap.org/way/253130254) |
| Open water | Bean Hollow Lake | reservoir | 0.10 | 0% | -122.36972, 37.20859 | [way/30242120](https://www.openstreetmap.org/way/30242120) |
| Open water |  | water | 0.10 | 0% | -122.53079, 38.09295 | [way/355603082](https://www.openstreetmap.org/way/355603082) |
| Open water |  | water | 0.10 | 0% | -121.27019, 37.67964 | [relation/1240915](https://www.openstreetmap.org/relation/1240915) |
| Open water |  | canal | 0.10 | 0% | -121.40611, 38.10268 | [way/184370726](https://www.openstreetmap.org/way/184370726) |
| Marsh |  | saltmarsh | 0.15 | 32% | -122.2817, 38.1149 | [way/1184492590](https://www.openstreetmap.org/way/1184492590) |
| Salt ponds |  | salt_pond | 0.10 | 0% | -122.19193, 37.50121 | [way/1180377772](https://www.openstreetmap.org/way/1180377772) |
| Open water |  | water | 0.10 | 0% | -121.5528, 38.64944 | [way/190858011](https://www.openstreetmap.org/way/190858011) |
| Open water |  | water | 0.10 | 0% | -121.26614, 38.36085 | [way/37293974](https://www.openstreetmap.org/way/37293974) |
| Open water |  | water | 0.10 | 0% | -121.30283, 38.37552 | [way/147945558](https://www.openstreetmap.org/way/147945558) |
| Open water | Fountaingrove Lake | reservoir | 0.10 | 0% | -122.71685, 38.48559 | [way/35137888](https://www.openstreetmap.org/way/35137888) |
| Open water | Ogier Ponds No. 3 | water | 0.10 | 0% | -121.69381, 37.18284 | [relation/12010397](https://www.openstreetmap.org/relation/12010397) |
| Open water |  | water | 0.10 | 0% | -121.80877, 37.65924 | [way/43986006](https://www.openstreetmap.org/way/43986006) |
| Open water | Dyer Reservoir | reservoir | 0.10 | 0% | -121.67349, 37.75793 | [way/244895260](https://www.openstreetmap.org/way/244895260) |
| Open water |  | water | 0.10 | 0% | -121.82258, 38.2713 | [way/1366090681](https://www.openstreetmap.org/way/1366090681) |
| Open water |  | water | 0.10 | 0% | -122.38778, 37.94854 | [way/35441431](https://www.openstreetmap.org/way/35441431) |
| Open water | Lake Somerston | pond | 0.10 | 0% | -121.32608, 37.79027 | [way/532169739](https://www.openstreetmap.org/way/532169739) |
| Open water |  | pond | 0.10 | 0% | -122.12398, 37.61584 | [relation/19051493](https://www.openstreetmap.org/relation/19051493) |
| Open water | Coyote Pond | lake | 0.10 | 0% | -121.75117, 37.22914 | [way/23805608](https://www.openstreetmap.org/way/23805608) |
| Open water |  | lake | 0.10 | 0% | -121.4885, 38.44526 | [way/147946688](https://www.openstreetmap.org/way/147946688) |
| Open water |  | lake | 0.10 | 0% | -121.10574, 38.47232 | [way/147944227](https://www.openstreetmap.org/way/147944227) |
| Open water | Meadow Lake | lake | 0.10 | 0% | -121.34209, 37.99654 | [way/25861846](https://www.openstreetmap.org/way/25861846) |
| Open water |  | pond | 0.10 | 0% | -122.86216, 38.5684 | [way/238067235](https://www.openstreetmap.org/way/238067235) |
| Open water |  | water | 0.10 | 0% | -121.36188, 38.04659 | [way/25881622](https://www.openstreetmap.org/way/25881622) |
| Open water |  | water | 0.10 | 0% | -121.07062, 37.47624 | [way/80679610](https://www.openstreetmap.org/way/80679610) |
| Open water |  | basin | 0.10 | 0% | -121.62496, 37.1074 | [way/923078337](https://www.openstreetmap.org/way/923078337) |
| Open water |  | water | 0.10 | 0% | -121.2764, 37.7249 | [way/82589891](https://www.openstreetmap.org/way/82589891) |
| Open water |  | water | 0.09 | 0% | -121.46711, 38.4209 | [way/37395291](https://www.openstreetmap.org/way/37395291) |
| Open water | Kaiser Pond | water | 0.09 | 0% | -121.98195, 37.57014 | [way/155162955](https://www.openstreetmap.org/way/155162955) |
| Open water |  | pond | 0.09 | 0% | -122.12746, 37.61172 | [way/1381854286](https://www.openstreetmap.org/way/1381854286) |
| Open water |  | water | 0.09 | 0% | -121.39873, 38.0509 | [way/1366158858](https://www.openstreetmap.org/way/1366158858) |
| Salt ponds |  | salt_pond | 0.09 | 0% | -121.88067, 38.09402 | [way/1284223936](https://www.openstreetmap.org/way/1284223936) |
| Marsh | North Marsh | marsh | 0.09 | 0% | -122.09004, 37.55966 | [relation/2836216](https://www.openstreetmap.org/relation/2836216) |
| Open water |  | water | 0.09 | 0% | -121.87893, 37.56981 | [way/1201194308](https://www.openstreetmap.org/way/1201194308) |
| Open water |  | water | 0.09 | 0% | -121.3502, 38.35753 | [way/147944892](https://www.openstreetmap.org/way/147944892) |
| Open water |  | water | 0.09 | 0% | -121.6117, 38.0976 | [way/82590699](https://www.openstreetmap.org/way/82590699) |
| Open water | West Pond | lake | 0.09 | 0% | -121.78334, 38.5579 | [way/23633687](https://www.openstreetmap.org/way/23633687) |
| Open water |  | water | 0.09 | 0% | -121.73633, 38.29219 | [way/1365639162](https://www.openstreetmap.org/way/1365639162) |
| Marsh | Scottsdale Marsh | marsh | 0.09 | 0% | -122.56346, 38.09196 | [way/1132325813](https://www.openstreetmap.org/way/1132325813) |
| Marsh |  | marsh | 0.09 | 0% | -122.9271, 38.0942 | [way/863087672](https://www.openstreetmap.org/way/863087672) |
| Marsh |  | marsh | 0.09 | 0% | -121.29208, 38.31277 | [way/147943388](https://www.openstreetmap.org/way/147943388) |
| Open water |  | river | 0.17 | 47% | -121.51749, 38.56261 | [way/25364020](https://www.openstreetmap.org/way/25364020) |
| Open water |  | reservoir | 0.09 | 0% | -122.51011, 38.21895 | [relation/11835998](https://www.openstreetmap.org/relation/11835998) |
| Open water | Lake McLaughlin | pond | 0.09 | 0% | -122.85618, 38.52322 | [way/253129910](https://www.openstreetmap.org/way/253129910) |
| Marsh |  | marsh | 0.09 | 0% | -122.31396, 37.82639 | [way/232666986](https://www.openstreetmap.org/way/232666986) |
| Open water | Cherry Flat Reservoir | reservoir | 0.09 | 0% | -121.75463, 37.39828 | [way/50372816](https://www.openstreetmap.org/way/50372816) |
| Open water | Suttonfield Lake | reservoir | 0.09 | 0% | -122.51621, 38.35571 | [way/33293140](https://www.openstreetmap.org/way/33293140) |
| Marsh |  | saltmarsh | 0.09 | 0% | -122.52933, 38.00732 | [way/1018436896](https://www.openstreetmap.org/way/1018436896) |
| Open water |  | water | 0.09 | 0% | -121.31777, 37.84454 | [way/25021057](https://www.openstreetmap.org/way/25021057) |
| Open water |  | basin | 0.09 | 0% | -121.87096, 37.5734 | [way/1284557170](https://www.openstreetmap.org/way/1284557170) |
| Open water |  | canal | 0.09 | 0% | -121.02627, 37.09752 | [way/76090589](https://www.openstreetmap.org/way/76090589) |
| Open water |  | water | 0.09 | 0% | -122.03556, 38.49798 | [way/25749842](https://www.openstreetmap.org/way/25749842) |
| Marsh |  | saltmarsh | 0.09 | 0% | -122.50083, 38.08865 | [way/394876733](https://www.openstreetmap.org/way/394876733) |
| Marsh |  | marsh | 0.09 | 0% | -121.52969, 37.71471 | [way/1047744590](https://www.openstreetmap.org/way/1047744590) |
| Open water | Dry Lake | lake | 0.09 | 0% | -121.18298, 37.15144 | [way/70378912](https://www.openstreetmap.org/way/70378912) |
| Open water |  | river | 0.09 | 0% | -122.11995, 37.59848 | [way/201157079](https://www.openstreetmap.org/way/201157079) |
| Open water |  | water | 0.09 | 0% | -121.3299, 37.77642 | [way/1193522180](https://www.openstreetmap.org/way/1193522180) |
| Open water |  | pond | 0.09 | 0% | -122.12403, 37.61131 | [relation/19051489](https://www.openstreetmap.org/relation/19051489) |
| Marsh |  | saltmarsh | 0.09 | 0% | -122.2414, 37.72268 | [way/1106230865](https://www.openstreetmap.org/way/1106230865) |
| Open water |  | water | 0.09 | 0% | -121.82103, 37.68386 | [way/23999334](https://www.openstreetmap.org/way/23999334) |
| Marsh |  | swamp | 0.09 | 0% | -122.5298, 38.06954 | [way/1196874814](https://www.openstreetmap.org/way/1196874814) |
| Open water | Summer Lake | lake | 0.09 | 0% | -121.63245, 37.98808 | [way/35799088](https://www.openstreetmap.org/way/35799088) |
| Marsh | Stivers Lagoon Nature Area | marsh | 0.09 | 0% | -121.95794, 37.5444 | [way/156339306](https://www.openstreetmap.org/way/156339306) |
| Open water |  | water | 0.09 | 0% | -122.40374, 38.22436 | [way/847032071](https://www.openstreetmap.org/way/847032071) |
| Open water | Sundance Lake | lake | 0.09 | 0% | -121.53552, 38.64676 | [way/32525374](https://www.openstreetmap.org/way/32525374) |
| Open water |  | river | 0.09 | 0% | -122.23549, 37.50342 | [way/34572352](https://www.openstreetmap.org/way/34572352) |
| Open water |  | river | 0.10 | 12% | -121.9584, 38.18289 | [way/360460931](https://www.openstreetmap.org/way/360460931) |
| Open water |  | water | 0.08 | 0% | -122.46658, 38.63583 | [way/43195465](https://www.openstreetmap.org/way/43195465) |
| Open water |  | water | 0.08 | 0% | -121.81421, 38.02915 | [relation/20006131](https://www.openstreetmap.org/relation/20006131) |
| Open water |  | wastewater | 0.08 | 0% | -121.80591, 38.39463 | [way/1289239152](https://www.openstreetmap.org/way/1289239152) |
| Open water |  | water | 0.08 | 0% | -121.0272, 38.10286 | [way/83585104](https://www.openstreetmap.org/way/83585104) |
| Open water |  | water | 0.08 | 0% | -122.40802, 37.27055 | [way/100844766](https://www.openstreetmap.org/way/100844766) |
| Open water |  | water | 0.08 | 0% | -121.76684, 38.27294 | [way/1365821527](https://www.openstreetmap.org/way/1365821527) |
| Open water |  | pond | 0.08 | 0% | -122.85806, 38.56264 | [way/493526883](https://www.openstreetmap.org/way/493526883) |
| Open water |  | pond | 0.08 | 0% | -122.85233, 38.55236 | [way/847028653](https://www.openstreetmap.org/way/847028653) |
| Open water | Lake Ralphine | reservoir | 0.08 | 0% | -122.66713, 38.45507 | [relation/17059710](https://www.openstreetmap.org/relation/17059710) |
| Open water | Lake Ilsanjo | reservoir | 0.08 | 0% | -122.63144, 38.42823 | [way/28639795](https://www.openstreetmap.org/way/28639795) |
| Open water | Frick Lake | water | 0.08 | 0% | -121.71072, 37.73049 | [way/43986015](https://www.openstreetmap.org/way/43986015) |
| Open water | Mallard Lake | water | 0.08 | 0% | -121.29588, 38.11286 | [way/51805868](https://www.openstreetmap.org/way/51805868) |
| Open water | Bear Gulch Reservoir | reservoir | 0.08 | 0% | -122.22837, 37.43327 | [way/28320915](https://www.openstreetmap.org/way/28320915) |
| Open water | Camden Pond No. 3 | water | 0.08 | 0% | -121.95128, 37.26696 | [way/50418888](https://www.openstreetmap.org/way/50418888) |
| Open water |  | water | 0.08 | 0% | -121.55296, 37.81096 | [way/172591021](https://www.openstreetmap.org/way/172591021) |
| Open water | Pond 3 | water | 0.08 | 0% | -122.51016, 38.0308 | [way/372785824](https://www.openstreetmap.org/way/372785824) |
| Open water |  | lake | 0.08 | 0% | -121.0965, 38.49936 | [way/147944708](https://www.openstreetmap.org/way/147944708) |
| Open water |  | reservoir | 0.08 | 0% | -121.67385, 37.85753 | [way/839084357](https://www.openstreetmap.org/way/839084357) |
| Open water |  | water | 0.08 | 0% | -121.38091, 38.42605 | [way/37506556](https://www.openstreetmap.org/way/37506556) |
| Marsh |  | saltmarsh | 0.08 | 0% | -122.21702, 37.49701 | [relation/14068377](https://www.openstreetmap.org/relation/14068377) |
| Open water |  | canal | 0.08 | 0% | -121.61253, 38.33792 | [way/737745638](https://www.openstreetmap.org/way/737745638) |
| Marsh |  | marsh | 0.09 | 8% | -122.1399, 38.02272 | [way/464443559](https://www.openstreetmap.org/way/464443559) |
| Open water |  | water | 0.08 | 0% | -121.82928, 38.28289 | [way/26715585](https://www.openstreetmap.org/way/26715585) |
| Open water | West Lake | lake | 0.08 | 0% | -121.5453, 38.66217 | [way/32521654](https://www.openstreetmap.org/way/32521654) |
| Marsh |  | marsh | 0.08 | 0% | -122.10227, 38.10267 | [way/1286888607](https://www.openstreetmap.org/way/1286888607) |
| Marsh |  | marsh | 0.08 | 0% | -121.42605, 37.99736 | [way/4909248](https://www.openstreetmap.org/way/4909248) |
| Open water |  | water | 0.08 | 0% | -121.2965, 37.74832 | [way/184110571](https://www.openstreetmap.org/way/184110571) |
| Open water | Carson Creek Watershed Reservoir | reservoir | 0.08 | 0% | -121.05758, 38.63685 | [way/168542443](https://www.openstreetmap.org/way/168542443) |
| Open water |  | water | 0.08 | 0% | -121.30848, 38.35176 | [way/147943723](https://www.openstreetmap.org/way/147943723) |
| Open water |  | reservoir | 0.08 | 0% | -121.09504, 37.5013 | [way/80678800](https://www.openstreetmap.org/way/80678800) |
| Open water | Sunset Lake West | lake | 0.08 | 0% | -121.31986, 37.79017 | [way/562936326](https://www.openstreetmap.org/way/562936326) |
| Open water |  | pond | 0.08 | 0% | -122.85548, 38.54979 | [way/847028654](https://www.openstreetmap.org/way/847028654) |
| Open water |  | reservoir | 0.08 | 0% | -122.09517, 37.76538 | [way/43985955](https://www.openstreetmap.org/way/43985955) |
| Open water |  | pond | 0.08 | 0% | -122.58608, 38.19977 | [way/1109161088](https://www.openstreetmap.org/way/1109161088) |
| Open water |  | water | 0.08 | 0% | -122.49256, 38.10555 | [way/33066899](https://www.openstreetmap.org/way/33066899) |
| Open water |  | pond | 0.08 | 0% | -122.1218, 37.61571 | [relation/19051500](https://www.openstreetmap.org/relation/19051500) |
| Open water |  | water | 0.08 | 0% | -121.36079, 38.01716 | [way/25866503](https://www.openstreetmap.org/way/25866503) |
| Marsh |  | marsh | 0.08 | 0% | -121.21375, 37.67012 | [relation/19127979](https://www.openstreetmap.org/relation/19127979) |
| Open water |  | water | 0.08 | 0% | -121.10756, 38.50181 | [way/1154182892](https://www.openstreetmap.org/way/1154182892) |
| Marsh |  | marsh | 0.08 | 2% | -122.29867, 37.82803 | [way/232666987](https://www.openstreetmap.org/way/232666987) |
| Open water |  | water | 0.08 | 0% | -121.60719, 38.09466 | [relation/1240923](https://www.openstreetmap.org/relation/1240923) |
| Open water |  | water | 0.08 | 0% | -121.99061, 37.41626 | [way/26027256](https://www.openstreetmap.org/way/26027256) |
| Open water |  | river | 0.08 | 0% | -122.00854, 38.19055 | [way/33725635](https://www.openstreetmap.org/way/33725635) |
| Open water | Lake Lagunitas | lake | 0.08 | 0% | -122.59545, 37.94637 | [way/28483037](https://www.openstreetmap.org/way/28483037) |
| Open water |  | water | 0.08 | 0% | -121.29071, 38.35842 | [way/147945874](https://www.openstreetmap.org/way/147945874) |
| Open water | Booze Lake | water | 0.08 | 0% | -121.51575, 37.22736 | [way/33383241](https://www.openstreetmap.org/way/33383241) |
| Open water |  | water | 0.08 | 0% | -121.27795, 37.68524 | [way/446562201](https://www.openstreetmap.org/way/446562201) |
| Open water |  | river | 0.07 | 0% | -121.81424, 38.0285 | [relation/20006133](https://www.openstreetmap.org/relation/20006133) |
| Marsh |  | swamp | 0.07 | 0% | -122.87315, 38.02892 | [relation/20611427](https://www.openstreetmap.org/relation/20611427) |
| Open water | Borrow Pit Reclamation Ponds | water | 0.07 | 0% | -121.6834, 37.17765 | [way/50372564](https://www.openstreetmap.org/way/50372564) |
| Open water |  | canal | 0.07 | 0% | -121.57058, 38.49865 | [way/744531809](https://www.openstreetmap.org/way/744531809) |
| Marsh |  | saltmarsh | 0.07 | 0% | -122.50772, 38.01941 | [way/1018256975](https://www.openstreetmap.org/way/1018256975) |
| Open water | Pear Slough | oxbow | 0.07 | 0% | -121.05413, 37.47311 | [relation/1210882](https://www.openstreetmap.org/relation/1210882) |
| Open water |  | basin | 0.07 | 0% | -121.66962, 38.59253 | [way/1347141882](https://www.openstreetmap.org/way/1347141882) |
| Marsh |  | marsh | 0.08 | 13% | -122.34428, 38.00356 | [way/27752077](https://www.openstreetmap.org/way/27752077) |
| Open water |  | canal | 0.08 | 7% | -122.40008, 37.64491 | [way/764152299](https://www.openstreetmap.org/way/764152299) |
| Open water |  | pond | 0.07 | 0% | -122.12162, 37.61168 | [relation/19051501](https://www.openstreetmap.org/relation/19051501) |
| Open water |  | water | 0.07 | 0% | -121.14554, 38.27295 | [way/147943445](https://www.openstreetmap.org/way/147943445) |
| Marsh |  | saltmarsh | 0.07 | 0% | -122.27071, 38.08207 | [way/1185220381](https://www.openstreetmap.org/way/1185220381) |
| Open water |  | water | 0.07 | 0% | -122.61394, 38.62328 | [way/43192866](https://www.openstreetmap.org/way/43192866) |
| Open water |  | reservoir | 0.07 | 0% | -121.54437, 38.55402 | [way/121183809](https://www.openstreetmap.org/way/121183809) |
| Open water |  | water | 0.07 | 0% | -121.04317, 37.09705 | [way/76122102](https://www.openstreetmap.org/way/76122102) |
| Open water | Herons Beak Pond | water | 0.07 | 0% | -122.54109, 38.09119 | [way/355605403](https://www.openstreetmap.org/way/355605403) |
| Open water | Pond 2 | water | 0.07 | 0% | -122.51184, 38.02864 | [way/372785823](https://www.openstreetmap.org/way/372785823) |
| Open water |  | oxbow | 0.07 | 0% | -121.14913, 37.60104 | [way/133348216](https://www.openstreetmap.org/way/133348216) |
| Open water |  | river | 0.07 | 0% | -122.19904, 37.73379 | [way/23250882](https://www.openstreetmap.org/way/23250882) |
| Open water |  | water | 0.07 | 0% | -121.2818, 38.36031 | [way/147943858](https://www.openstreetmap.org/way/147943858) |
| Open water |  | lake | 0.07 | 0% | -121.69964, 38.18778 | [way/232050029](https://www.openstreetmap.org/way/232050029) |
| Open water |  | pond | 0.07 | 0% | -122.734, 38.35486 | [way/903252983](https://www.openstreetmap.org/way/903252983) |
| Marsh |  | saltmarsh | 0.07 | 0% | -122.5042, 38.11238 | [way/1109874344](https://www.openstreetmap.org/way/1109874344) |
| Open water | Duvall Lake | reservoir | 0.07 | 0% | -122.47321, 38.64318 | [way/43202494](https://www.openstreetmap.org/way/43202494) |
| Open water |  | water | 0.07 | 0% | -122.31463, 37.12607 | [way/218809382](https://www.openstreetmap.org/way/218809382) |
| Marsh |  | marsh | 0.07 | 0% | -122.40289, 37.25296 | [way/100844923](https://www.openstreetmap.org/way/100844923) |
| Marsh |  | marsh | 0.07 | 0% | -121.17521, 37.67243 | [way/1422562330](https://www.openstreetmap.org/way/1422562330) |
| Marsh |  | marsh | 0.07 | 0% | -121.43707, 38.26218 | [way/1561238222](https://www.openstreetmap.org/way/1561238222) |
| Open water |  | pond | 0.07 | 0% | -121.316, 38.53379 | [way/972496408](https://www.openstreetmap.org/way/972496408) |
| Open water |  | wastewater | 0.07 | 0% | -122.81516, 38.53828 | [way/455244019](https://www.openstreetmap.org/way/455244019) |
| Open water | North Lake | lake | 0.07 | 0% | -121.3671, 38.00814 | [way/25862812](https://www.openstreetmap.org/way/25862812) |
| Open water | Searsville Lake | water | 0.07 | 0% | -122.23789, 37.40448 | [way/50372775](https://www.openstreetmap.org/way/50372775) |
| Open water |  | water | 0.07 | 0% | -122.41407, 38.48665 | [way/43194109](https://www.openstreetmap.org/way/43194109) |
| Marsh |  | marsh | 0.07 | 2% | -121.56116, 37.94587 | [way/82589477](https://www.openstreetmap.org/way/82589477) |
| Open water |  | wastewater | 0.07 | 0% | -121.78866, 38.38635 | [way/1308033001](https://www.openstreetmap.org/way/1308033001) |
| Open water |  | river | 0.13 | 47% | -122.08751, 37.51731 | [relation/13797494](https://www.openstreetmap.org/relation/13797494) |
| Open water | Peacock Lagoon | water | 0.07 | 0% | -122.47024, 37.98629 | [relation/3121889](https://www.openstreetmap.org/relation/3121889) |
| Open water | Pelican Lake | water | 0.07 | 0% | -122.77524, 37.95015 | [way/31974525](https://www.openstreetmap.org/way/31974525) |
| Open water |  | pond | 0.07 | 0% | -121.82513, 38.30633 | [way/121200854](https://www.openstreetmap.org/way/121200854) |
| Marsh |  | marsh | 0.07 | 0% | -121.80134, 38.25626 | [way/1364886982](https://www.openstreetmap.org/way/1364886982) |
| Open water |  | water | 0.07 | 0% | -122.40564, 37.26696 | [way/100844516](https://www.openstreetmap.org/way/100844516) |
| Marsh |  | marsh | 0.07 | 0% | -122.29443, 38.01465 | [way/123074847](https://www.openstreetmap.org/way/123074847) |
| Open water |  | pond | 0.07 | 0% | -122.90154, 38.05525 | [relation/3636834](https://www.openstreetmap.org/relation/3636834) |
| Open water |  | water | 0.07 | 0% | -121.10753, 38.61614 | [way/147946608](https://www.openstreetmap.org/way/147946608) |
| Open water | Lake Alhambra | lake | 0.07 | 0% | -121.79278, 38.00783 | [way/82589976](https://www.openstreetmap.org/way/82589976) |
| Marsh |  | saltmarsh | 0.10 | 33% | -122.0814, 37.4501 | [way/1202271000](https://www.openstreetmap.org/way/1202271000) |
| Open water |  | water | 0.07 | 0% | -122.49441, 37.96265 | [relation/3121832](https://www.openstreetmap.org/relation/3121832) |
| Open water |  | wastewater | 0.07 | 0% | -121.78843, 38.38462 | [way/1308032999](https://www.openstreetmap.org/way/1308032999) |
| Open water |  | wastewater | 0.07 | 0% | -121.79282, 38.38641 | [way/1308033002](https://www.openstreetmap.org/way/1308033002) |
| Open water |  | river | 0.07 | 0% | -121.9158, 37.44558 | [relation/7796225](https://www.openstreetmap.org/relation/7796225) |
| Open water |  | pond | 0.07 | 0% | -122.86576, 38.57921 | [way/238064639](https://www.openstreetmap.org/way/238064639) |
| Marsh |  | saltmarsh | 0.07 | 0% | -122.51967, 38.06618 | [way/1196884820](https://www.openstreetmap.org/way/1196884820) |
| Open water |  | wastewater | 0.07 | 0% | -121.79317, 38.38464 | [way/1308033000](https://www.openstreetmap.org/way/1308033000) |
| Marsh |  | saltmarsh | 0.07 | 0% | -122.53307, 38.0136 | [way/1018459474](https://www.openstreetmap.org/way/1018459474) |
| Open water |  | wastewater | 0.07 | 0% | -121.7888, 38.3828 | [way/1307971990](https://www.openstreetmap.org/way/1307971990) |
| Open water |  | wastewater | 0.07 | 0% | -121.79318, 38.38275 | [way/1307971989](https://www.openstreetmap.org/way/1307971989) |
| Open water |  | water | 0.07 | 0% | -121.57241, 38.57242 | [way/32500288](https://www.openstreetmap.org/way/32500288) |
| Open water |  | reservoir | 0.07 | 0% | -121.57922, 38.54173 | [relation/19536](https://www.openstreetmap.org/relation/19536) |
| Open water |  | basin | 0.07 | 0% | -122.23197, 37.54094 | [way/620218969](https://www.openstreetmap.org/way/620218969) |
| Marsh |  | marsh | 0.07 | 0% | -122.29535, 37.83127 | [way/232666988](https://www.openstreetmap.org/way/232666988) |
| Open water |  | water | 0.07 | 0% | -122.80098, 38.51987 | [way/493526855](https://www.openstreetmap.org/way/493526855) |
| Open water | Lake Ranch Reservoir | reservoir | 0.07 | 0% | -122.05125, 37.21901 | [way/50372548](https://www.openstreetmap.org/way/50372548) |
| Open water |  | water | 0.07 | 0% | -121.28897, 38.34914 | [way/147946883](https://www.openstreetmap.org/way/147946883) |
| Open water | Crystal Lake | water | 0.07 | 0% | -122.77069, 37.95584 | [relation/90404](https://www.openstreetmap.org/relation/90404) |
| Open water |  | water | 0.07 | 0% | -121.25345, 38.12198 | [way/184370664](https://www.openstreetmap.org/way/184370664) |
| Marsh | Main Marsh | marsh | 0.07 | 0% | -122.09105, 37.55533 | [way/28308421](https://www.openstreetmap.org/way/28308421) |
| Open water | Lake Henne | reservoir | 0.07 | 0% | -122.46281, 38.58824 | [way/186853816](https://www.openstreetmap.org/way/186853816) |
| Open water |  | water | 0.07 | 0% | -122.27893, 38.16455 | [way/43195326](https://www.openstreetmap.org/way/43195326) |
| Intertidal flats |  | tidalflat | 0.07 | 0% | -121.93996, 37.45441 | [relation/10988993](https://www.openstreetmap.org/relation/10988993) |
| Open water |  | lagoon | 0.07 | 0% | -122.24684, 37.72591 | [way/4896562](https://www.openstreetmap.org/way/4896562) |
| Open water | Pond 1 | water | 0.07 | 0% | -122.51543, 38.02753 | [relation/5544149](https://www.openstreetmap.org/relation/5544149) |
| Open water |  | wastewater | 0.07 | 0% | -121.78846, 38.38107 | [way/1307971986](https://www.openstreetmap.org/way/1307971986) |
| Marsh | Casey Forebay | saltmarsh | 0.06 | 0% | -122.09818, 37.43446 | [way/38169183](https://www.openstreetmap.org/way/38169183) |
| Open water |  | water | 0.06 | 0% | -121.05443, 37.20802 | [way/76124944](https://www.openstreetmap.org/way/76124944) |
| Open water |  | harbour | 0.07 | 2% | -121.58946, 38.14922 | [way/1545944708](https://www.openstreetmap.org/way/1545944708) |
| Open water |  | water | 0.06 | 0% | -122.37187, 38.1453 | [way/43195250](https://www.openstreetmap.org/way/43195250) |
| Open water |  | water | 0.06 | 0% | -121.6497, 37.94323 | [relation/15788812](https://www.openstreetmap.org/relation/15788812) |
| Open water |  | water | 0.06 | 0% | -122.52373, 37.94036 | [way/23791812](https://www.openstreetmap.org/way/23791812) |
| Open water |  | wastewater | 0.06 | 0% | -121.79316, 38.38125 | [way/1307971988](https://www.openstreetmap.org/way/1307971988) |
| Open water |  | water | 0.06 | 0% | -121.98333, 37.41646 | [way/26380086](https://www.openstreetmap.org/way/26380086) |
| Open water |  | water | 0.06 | 0% | -121.47643, 38.42292 | [way/37394998](https://www.openstreetmap.org/way/37394998) |
| Open water |  | water | 0.06 | 0% | -121.4726, 38.42141 | [way/37395034](https://www.openstreetmap.org/way/37395034) |
| Open water |  | water | 0.06 | 0% | -121.72325, 38.64267 | [way/33829215](https://www.openstreetmap.org/way/33829215) |
| Open water |  | water | 0.06 | 0% | -122.37204, 38.15526 | [way/43195372](https://www.openstreetmap.org/way/43195372) |
| Open water | Don Castro Lake | water | 0.06 | 0% | -122.05139, 37.69082 | [way/43985960](https://www.openstreetmap.org/way/43985960) |
| Intertidal flats | Crissy Marsh | tidalflat | 0.06 | 0% | -122.45683, 37.80463 | [relation/12622483](https://www.openstreetmap.org/relation/12622483) |
| Open water |  | reservoir | 0.06 | 0% | -121.18635, 37.53231 | [relation/6638231](https://www.openstreetmap.org/relation/6638231) |
| Open water |  | water | 0.06 | 0% | -121.51243, 38.26164 | [way/1346170587](https://www.openstreetmap.org/way/1346170587) |
| Marsh |  | saltmarsh | 0.06 | 0% | -122.5241, 38.01248 | [way/1015212651](https://www.openstreetmap.org/way/1015212651) |
| Open water |  | basin | 0.06 | 0% | -121.86656, 37.57294 | [way/1284557172](https://www.openstreetmap.org/way/1284557172) |
| Open water | Stonegate Lake | lake | 0.06 | 0% | -121.78992, 38.55237 | [relation/10361109](https://www.openstreetmap.org/relation/10361109) |
| Open water |  | lake | 0.06 | 0% | -121.33449, 37.80401 | [way/532169747](https://www.openstreetmap.org/way/532169747) |
| Marsh |  | marsh | 0.12 | 48% | -121.56552, 38.06933 | [way/82589580](https://www.openstreetmap.org/way/82589580) |
| Open water |  | water | 0.06 | 0% | -122.57224, 38.22082 | [way/1518655896](https://www.openstreetmap.org/way/1518655896) |
| Marsh |  | saltmarsh | 0.06 | 0% | -122.22092, 37.70967 | [way/1086397753](https://www.openstreetmap.org/way/1086397753) |
| Open water | Ogier Ponds No. 1 | water | 0.06 | 0% | -121.68823, 37.17752 | [way/50372566](https://www.openstreetmap.org/way/50372566) |
| Open water |  | water | 0.06 | 0% | -122.37911, 38.56036 | [way/43195636](https://www.openstreetmap.org/way/43195636) |
| Marsh |  | marsh | 0.06 | 0% | -121.46351, 37.90444 | [way/82588696](https://www.openstreetmap.org/way/82588696) |
| Open water |  | water | 0.06 | 0% | -122.56547, 38.32382 | [way/29426597](https://www.openstreetmap.org/way/29426597) |
| Marsh | Main Marsh | marsh | 0.06 | 0% | -122.08827, 37.55455 | [way/28308428](https://www.openstreetmap.org/way/28308428) |
| Open water |  | water | 0.06 | 0% | -121.74781, 38.28665 | [way/1365639163](https://www.openstreetmap.org/way/1365639163) |
| Open water |  | fishpond | 0.06 | 0% | -121.70201, 38.58617 | [relation/5956189](https://www.openstreetmap.org/relation/5956189) |
| Open water |  | water | 0.06 | 0% | -121.83251, 37.6652 | [way/43985961](https://www.openstreetmap.org/way/43985961) |
| Open water |  | oxbow | 0.06 | 0% | -121.04881, 37.46562 | [way/80678714](https://www.openstreetmap.org/way/80678714) |
| Open water |  | canal | 0.06 | 5% | -121.43568, 37.92939 | [way/82588628](https://www.openstreetmap.org/way/82588628) |
| Open water |  | water | 0.06 | 0% | -122.55815, 38.15789 | [way/33285733](https://www.openstreetmap.org/way/33285733) |
| Marsh |  | marsh | 0.06 | 0% | -122.52585, 38.07022 | [way/1196753219](https://www.openstreetmap.org/way/1196753219) |
| Open water |  | water | 0.06 | 0% | -121.25049, 38.51915 | [way/147941856](https://www.openstreetmap.org/way/147941856) |
| Marsh |  | marsh | 0.06 | 0% | -121.47527, 37.89873 | [way/82590552](https://www.openstreetmap.org/way/82590552) |
| Open water |  | water | 0.06 | 0% | -121.9982, 37.56464 | [way/38197713](https://www.openstreetmap.org/way/38197713) |
| Open water |  | water | 0.06 | 0% | -121.81984, 37.65721 | [way/43986030](https://www.openstreetmap.org/way/43986030) |
| Open water |  | water | 0.06 | 0% | -122.24438, 37.74046 | [way/28221950](https://www.openstreetmap.org/way/28221950) |
| Salt ponds |  | salt_pond | 0.06 | 0% | -122.03325, 37.51623 | [way/1323723759](https://www.openstreetmap.org/way/1323723759) |
| Open water | Shiloh Lake | lake | 0.06 | 0% | -122.73327, 38.54435 | [relation/14972607](https://www.openstreetmap.org/relation/14972607) |
| Marsh |  | marsh | 0.06 | 0% | -121.36919, 37.98582 | [way/82589436](https://www.openstreetmap.org/way/82589436) |
| Open water |  | pond | 0.06 | 0% | -121.97578, 38.43968 | [way/1281288221](https://www.openstreetmap.org/way/1281288221) |
| Open water | Phoenix Lake | reservoir | 0.06 | 0% | -122.5768, 37.95402 | [way/28548007](https://www.openstreetmap.org/way/28548007) |
| Open water |  | water | 0.06 | 0% | -122.22176, 38.36095 | [way/43194375](https://www.openstreetmap.org/way/43194375) |
| Open water |  | water | 0.06 | 0% | -121.09215, 38.48073 | [way/147945545](https://www.openstreetmap.org/way/147945545) |
| Open water |  | basin | 0.06 | 0% | -122.0695, 38.03256 | [way/602341004](https://www.openstreetmap.org/way/602341004) |
| Open water |  | basin | 0.06 | 0% | -121.77613, 37.67382 | [way/1126830233](https://www.openstreetmap.org/way/1126830233) |
| Open water |  | basin | 0.06 | 0% | -121.86658, 37.56599 | [way/1284557174](https://www.openstreetmap.org/way/1284557174) |
| Open water | Guadalupe Ponds | water | 0.06 | 0% | -121.86785, 37.2563 | [way/50418915](https://www.openstreetmap.org/way/50418915) |
| Open water |  | pond | 0.06 | 0% | -121.35359, 37.80067 | [way/1192487730](https://www.openstreetmap.org/way/1192487730) |
| Open water |  | fishpond | 0.06 | 0% | -121.7037, 38.58618 | [relation/5956190](https://www.openstreetmap.org/relation/5956190) |
| Marsh |  | saltmarsh | 0.06 | 7% | -122.25806, 37.53821 | [relation/1853719](https://www.openstreetmap.org/relation/1853719) |
| Open water |  | water | 0.06 | 0% | -122.86608, 38.41637 | [way/33001750](https://www.openstreetmap.org/way/33001750) |
| Marsh |  | marsh | 0.06 | 0% | -121.05529, 37.50648 | [way/80679669](https://www.openstreetmap.org/way/80679669) |
| Open water |  | water | 0.06 | 0% | -122.40889, 37.95615 | [way/35441448](https://www.openstreetmap.org/way/35441448) |
| Open water |  | water | 0.06 | 0% | -121.48301, 38.02981 | [way/82588758](https://www.openstreetmap.org/way/82588758) |
| Open water |  | water | 0.06 | 0% | -122.3912, 38.15257 | [way/43195385](https://www.openstreetmap.org/way/43195385) |
| Marsh | Tule Ponds at Tyson Lagoon | marsh | 0.06 | 0% | -121.97512, 37.55888 | [way/738056178](https://www.openstreetmap.org/way/738056178) |
| Open water |  | reservoir | 0.06 | 0% | -121.53633, 37.70587 | [way/1581634289](https://www.openstreetmap.org/way/1581634289) |
| Marsh |  | marsh | 0.06 | 0% | -121.18784, 37.66074 | [relation/19139229](https://www.openstreetmap.org/relation/19139229) |
| Open water | Five Mile Slough | slough | 0.06 | 0% | -121.36211, 38.01386 | [way/480474963](https://www.openstreetmap.org/way/480474963) |
| Open water |  | lake | 0.06 | 0% | -121.15468, 37.46262 | [way/145075125](https://www.openstreetmap.org/way/145075125) |
| Open water |  | canal | 0.06 | 0% | -121.40877, 38.1104 | [way/184368596](https://www.openstreetmap.org/way/184368596) |
| Open water |  | river | 0.06 | 0% | -122.30094, 38.21289 | [way/1497424550](https://www.openstreetmap.org/way/1497424550) |
| Marsh |  | marsh | 0.07 | 15% | -121.56124, 37.94354 | [way/82590762](https://www.openstreetmap.org/way/82590762) |
| Open water | Lakeshore Park Lake | water | 0.06 | 0% | -122.03566, 37.55357 | [relation/55787](https://www.openstreetmap.org/relation/55787) |
| Open water |  | water | 0.06 | 0% | -122.35921, 38.16859 | [way/43194980](https://www.openstreetmap.org/way/43194980) |
| Open water |  | water | 0.06 | 0% | -122.80295, 38.51704 | [way/493526854](https://www.openstreetmap.org/way/493526854) |
| Marsh |  | marsh | 0.06 | 0% | -122.28577, 38.23523 | [way/117047307](https://www.openstreetmap.org/way/117047307) |
| Open water | IPC Basin | basin | 0.06 | 0% | -121.49709, 37.73232 | [way/1419580890](https://www.openstreetmap.org/way/1419580890) |
| Open water |  | pond | 0.06 | 0% | -122.43995, 38.18783 | [way/1109741607](https://www.openstreetmap.org/way/1109741607) |
| Open water |  | reservoir | 0.06 | 0% | -121.06455, 38.02004 | [way/332359481](https://www.openstreetmap.org/way/332359481) |
| Open water |  | pond | 0.06 | 0% | -121.99261, 38.20913 | [way/1278279380](https://www.openstreetmap.org/way/1278279380) |
| Open water |  | water | 0.06 | 0% | -122.10791, 37.32025 | [way/69546037](https://www.openstreetmap.org/way/69546037) |
| Open water |  | basin | 0.06 | 0% | -121.86831, 37.5773 | [way/1284557347](https://www.openstreetmap.org/way/1284557347) |
| Open water |  | water | 0.06 | 0% | -122.52761, 38.10148 | [way/953894746](https://www.openstreetmap.org/way/953894746) |
| Open water |  | water | 0.06 | 0% | -121.53055, 37.32696 | [way/27714252](https://www.openstreetmap.org/way/27714252) |
| Open water |  | water | 0.06 | 0% | -121.56399, 37.76689 | [way/82590987](https://www.openstreetmap.org/way/82590987) |
| Open water | Martinez Reservoir | reservoir | 0.06 | 0% | -122.10754, 38.00942 | [way/33106468](https://www.openstreetmap.org/way/33106468) |
| Open water |  | wastewater | 0.06 | 2% | -121.41807, 37.77439 | [way/82590285](https://www.openstreetmap.org/way/82590285) |
| Open water |  | reservoir | 0.06 | 0% | -121.71311, 38.48951 | [way/402285909](https://www.openstreetmap.org/way/402285909) |
| Open water |  | water | 0.06 | 0% | -122.285, 38.17824 | [way/1201187261](https://www.openstreetmap.org/way/1201187261) |
| Open water |  | water | 0.06 | 0% | -121.4572, 38.44754 | [way/147942346](https://www.openstreetmap.org/way/147942346) |
| Open water |  | water | 0.05 | 0% | -121.69265, 37.83824 | [way/35566639](https://www.openstreetmap.org/way/35566639) |
| Open water |  | water | 0.05 | 0% | -121.464, 38.42205 | [way/37395351](https://www.openstreetmap.org/way/37395351) |
| Marsh |  | marsh | 0.06 | 12% | -121.80782, 38.02568 | [relation/20006132](https://www.openstreetmap.org/relation/20006132) |
| Open water |  | water | 0.05 | 0% | -121.45058, 38.44995 | [way/147942182](https://www.openstreetmap.org/way/147942182) |
| Marsh |  | marsh | 0.05 | 0% | -121.48466, 37.8951 | [way/82590547](https://www.openstreetmap.org/way/82590547) |
| Marsh |  | marsh | 0.05 | 0% | -122.07328, 38.01056 | [way/123075199](https://www.openstreetmap.org/way/123075199) |
| Open water |  | water | 0.05 | 0% | -121.75351, 37.93567 | [way/82590172](https://www.openstreetmap.org/way/82590172) |
| Open water |  | water | 0.05 | 0% | -121.63818, 37.7746 | [way/43986019](https://www.openstreetmap.org/way/43986019) |
| Open water | Bel Marin Keys Dredged Material Management Site | basin | 0.05 | 0% | -122.53255, 38.07863 | [way/398834159](https://www.openstreetmap.org/way/398834159) |
| Open water |  | basin | 0.05 | 0% | -121.27791, 38.03254 | [way/1180352409](https://www.openstreetmap.org/way/1180352409) |
| Open water |  | canal | 0.05 | 0% | -121.57447, 38.5043 | [way/744513196](https://www.openstreetmap.org/way/744513196) |
| Open water |  | wastewater | 0.05 | 0% | -121.80733, 38.39206 | [way/1289239151](https://www.openstreetmap.org/way/1289239151) |
| Marsh |  | saltmarsh | 0.05 | 0% | -122.10437, 37.45703 | [way/1141834128](https://www.openstreetmap.org/way/1141834128) |
| Open water |  | water | 0.06 | 3% | -121.88528, 38.10174 | [way/1286433031](https://www.openstreetmap.org/way/1286433031) |
| Open water |  | reservoir | 0.05 | 0% | -121.98147, 38.04719 | [way/460260817](https://www.openstreetmap.org/way/460260817) |
| Open water |  | basin | 0.05 | 0% | -121.43828, 37.67554 | [way/413701611](https://www.openstreetmap.org/way/413701611) |
| Open water |  | pond | 0.05 | 0% | -121.47981, 38.43235 | [way/1562094886](https://www.openstreetmap.org/way/1562094886) |
| Open water |  | river | 0.05 | 0% | -121.46115, 38.26634 | [way/1561450104](https://www.openstreetmap.org/way/1561450104) |
| Open water |  | pond | 0.05 | 0% | -122.11924, 37.61258 | [way/1381850977](https://www.openstreetmap.org/way/1381850977) |
| Open water | Fern Lake | reservoir | 0.05 | 0% | -122.53356, 38.34486 | [way/33292964](https://www.openstreetmap.org/way/33292964) |
| Marsh |  | marsh | 0.08 | 37% | -121.61979, 38.01091 | [way/82590286](https://www.openstreetmap.org/way/82590286) |
| Open water |  | basin | 0.05 | 0% | -121.24238, 37.91379 | [way/1562455035](https://www.openstreetmap.org/way/1562455035) |
| Open water |  | reservoir | 0.05 | 0% | -122.12255, 38.02807 | [way/465115210](https://www.openstreetmap.org/way/465115210) |
| Open water | Bass Lake | pond | 0.05 | 0% | -122.76415, 37.95071 | [way/31974415](https://www.openstreetmap.org/way/31974415) |
| Open water |  | pond | 0.05 | 0% | -121.95437, 38.23929 | [way/1278191259](https://www.openstreetmap.org/way/1278191259) |
| Open water | Effluent pond | pond | 0.05 | 0% | -122.43284, 38.57974 | [way/186853815](https://www.openstreetmap.org/way/186853815) |
| Open water |  | water | 0.05 | 0% | -121.81415, 37.66431 | [way/43985976](https://www.openstreetmap.org/way/43985976) |
| Open water | Mission Creek | river | 0.07 | 21% | -122.39434, 37.77345 | [way/579720319](https://www.openstreetmap.org/way/579720319) |
| Open water |  | canal | 0.05 | 0% | -121.06018, 37.70369 | [way/1359886971](https://www.openstreetmap.org/way/1359886971) |
| Open water | Lake Kittredge | reservoir | 0.05 | 0% | -122.01732, 37.19071 | [way/50372551](https://www.openstreetmap.org/way/50372551) |
| Open water |  | water | 0.05 | 0% | -122.38938, 38.15156 | [relation/304030](https://www.openstreetmap.org/relation/304030) |
| Open water | Pomponio Reservoir | reservoir | 0.05 | 0% | -122.31199, 37.28861 | [way/100844624](https://www.openstreetmap.org/way/100844624) |
| Open water | Coit Lake | water | 0.05 | 0% | -121.42679, 37.13649 | [way/23983488](https://www.openstreetmap.org/way/23983488) |
| Open water |  | water | 0.05 | 0% | -121.61808, 37.92226 | [way/172600444](https://www.openstreetmap.org/way/172600444) |
| Open water | Duck Bill Pond | water | 0.05 | 0% | -122.55182, 38.09562 | [way/355605300](https://www.openstreetmap.org/way/355605300) |
| Open water |  | water | 0.05 | 0% | -121.70149, 38.39025 | [way/1214433393](https://www.openstreetmap.org/way/1214433393) |
| Open water |  | water | 0.05 | 0% | -122.66102, 38.62585 | [way/1083787027](https://www.openstreetmap.org/way/1083787027) |
| Open water | Sandy Wool Lake | reservoir | 0.05 | 0% | -121.86251, 37.45508 | [way/50372829](https://www.openstreetmap.org/way/50372829) |
| Open water |  | water | 0.05 | 0% | -121.29345, 37.77303 | [way/25056805](https://www.openstreetmap.org/way/25056805) |
| Open water |  | reservoir | 0.05 | 0% | -121.38863, 38.09065 | [way/320109448](https://www.openstreetmap.org/way/320109448) |
| Open water | Deer Lake | reservoir | 0.05 | 0% | -122.47337, 38.59655 | [way/29466474](https://www.openstreetmap.org/way/29466474) |
| Open water | Storage Basin | basin | 0.05 | 0% | -121.66368, 37.15224 | [way/891274634](https://www.openstreetmap.org/way/891274634) |
| Open water |  | water | 0.05 | 0% | -121.9847, 38.55704 | [way/145660269](https://www.openstreetmap.org/way/145660269) |
| Open water |  | water | 0.05 | 0% | -121.99143, 37.56972 | [way/155212198](https://www.openstreetmap.org/way/155212198) |
| Open water |  | water | 0.05 | 0% | -121.97624, 37.43119 | [way/51736908](https://www.openstreetmap.org/way/51736908) |
| Open water |  | basin | 0.05 | 0% | -122.2545, 37.54339 | [way/1311598561](https://www.openstreetmap.org/way/1311598561) |
| Open water |  | reservoir | 0.05 | 0% | -121.12377, 38.21672 | [relation/18019765](https://www.openstreetmap.org/relation/18019765) |
| Open water | Shortline Lake | reservoir | 0.05 | 0% | -121.38942, 38.43401 | [relation/173222](https://www.openstreetmap.org/relation/173222) |
| Open water |  | pond | 0.05 | 0% | -121.1172, 38.49517 | [relation/19481890](https://www.openstreetmap.org/relation/19481890) |
| Open water |  | water | 0.05 | 0% | -122.37642, 38.15197 | [way/43195400](https://www.openstreetmap.org/way/43195400) |
| Open water |  | water | 0.05 | 0% | -122.50326, 38.08319 | [relation/5881493](https://www.openstreetmap.org/relation/5881493) |
| Open water |  | pond | 0.05 | 0% | -122.68701, 38.61708 | [relation/16732567](https://www.openstreetmap.org/relation/16732567) |
| Intertidal flats |  | mud | 0.05 | 0% | -122.0221, 37.44878 | [way/51736868](https://www.openstreetmap.org/way/51736868) |
| Open water |  | river | 0.06 | 23% | -121.58181, 37.8056 | [way/172600432](https://www.openstreetmap.org/way/172600432) |
| Marsh |  | marsh | 0.05 | 8% | -121.66858, 38.09266 | [way/82590959](https://www.openstreetmap.org/way/82590959) |
| Open water |  | water | 0.05 | 7% | -122.491, 37.96301 | [way/444852322](https://www.openstreetmap.org/way/444852322) |
| Open water | Marina Channel | water | 0.06 | 17% | -121.88658, 38.03817 | [way/43950601](https://www.openstreetmap.org/way/43950601) |
| Marsh |  | marsh | 0.06 | 42% | -121.77504, 38.02955 | [way/157804487](https://www.openstreetmap.org/way/157804487) |
| Open water |  | water | 0.05 | 42% | -121.72728, 38.29125 | [way/1365784244](https://www.openstreetmap.org/way/1365784244) |

## Islands the mesh treats as water (45)

Mapped islands with half or more of their land inside the mesh's triangles: its water flows over them.

| Name | Area, km² | In the mesh | Where (lon, lat) | OSM |
|---|---|---|---|---|
| Red Rock Island | 0.03 | 57% | -122.431, 37.92931 | [relation/11730820](https://www.openstreetmap.org/relation/11730820) |
| West Marin Island | 0.01 | 50% | -122.47292, 37.96594 | [way/161075090](https://www.openstreetmap.org/way/161075090) |
| Bird Island | 0.01 | 100% | -122.53711, 37.82402 | [way/40500791](https://www.openstreetmap.org/way/40500791) |
| Stormy Stack | 0.00 | 100% | -122.7851, 37.94716 | [way/40500793](https://www.openstreetmap.org/way/40500793) |
| East Brother Island | 0.00 | 80% | -122.43334, 37.96329 | [way/161075091](https://www.openstreetmap.org/way/161075091) |
| West Brother Island | 0.00 | 93% | -122.4353, 37.96268 | [way/161075092](https://www.openstreetmap.org/way/161075092) |
|  | 0.00 | 93% | -121.99198, 38.08041 | [way/664714465](https://www.openstreetmap.org/way/664714465) |
|  | 0.00 | 100% | -122.49736, 37.66713 | [way/40500805](https://www.openstreetmap.org/way/40500805) |
|  | 0.00 | 100% | -122.96347, 37.98999 | [way/934994250](https://www.openstreetmap.org/way/934994250) |
|  | 0.00 | 100% | -122.96539, 37.98914 | [way/934994253](https://www.openstreetmap.org/way/934994253) |
|  | 0.00 | 100% | -122.51749, 37.78034 | [way/969197374](https://www.openstreetmap.org/way/969197374) |
|  | 0.00 | 100% | -121.97836, 38.07299 | [way/664704259](https://www.openstreetmap.org/way/664704259) |
|  | 0.00 | 100% | -122.50401, 37.87597 | [way/1309570143](https://www.openstreetmap.org/way/1309570143) |
| Seal Rocks | 0.00 | 100% | -122.51648, 37.77836 | [way/969197373](https://www.openstreetmap.org/way/969197373) |
|  | 0.00 | 100% | -122.51478, 37.77966 | [way/969197371](https://www.openstreetmap.org/way/969197371) |
|  | 0.00 | 100% | -121.99162, 38.08108 | [way/664714464](https://www.openstreetmap.org/way/664714464) |
| Bird Island | 0.00 | 100% | -122.35926, 37.89577 | [way/157449982](https://www.openstreetmap.org/way/157449982) |
|  | 0.00 | 100% | -123.01127, 37.99455 | [way/1312585213](https://www.openstreetmap.org/way/1312585213) |
|  | 0.00 | 100% | -122.97635, 37.99224 | [way/934994257](https://www.openstreetmap.org/way/934994257) |
|  | 0.00 | 100% | -122.78684, 37.94903 | [way/275414188](https://www.openstreetmap.org/way/275414188) |
|  | 0.00 | 100% | -123.01607, 37.99415 | [way/1312585214](https://www.openstreetmap.org/way/1312585214) |
|  | 0.00 | 100% | -122.96497, 37.98961 | [way/934994252](https://www.openstreetmap.org/way/934994252) |
| Seal Rocks | 0.00 | 100% | -122.5157, 37.77818 | [way/969197372](https://www.openstreetmap.org/way/969197372) |
| Rat Rock Island | 0.00 | 100% | -122.46201, 38.00437 | [way/38226380](https://www.openstreetmap.org/way/38226380) |
| Chimney Rock | 0.00 | 100% | -122.96376, 37.98973 | [way/934994251](https://www.openstreetmap.org/way/934994251) |
| Lobos Rock | 0.00 | 100% | -122.51047, 37.78715 | [way/969197375](https://www.openstreetmap.org/way/969197375) |
|  | 0.00 | 100% | -122.9769, 37.9921 | [way/934994256](https://www.openstreetmap.org/way/934994256) |
| Point Blunt Rock | 0.00 | 100% | -122.41823, 37.85259 | [way/1176577345](https://www.openstreetmap.org/way/1176577345) |
|  | 0.00 | 92% | -122.51397, 37.78257 | [way/969211340](https://www.openstreetmap.org/way/969211340) |
|  | 0.00 | 58% | -122.52801, 37.82037 | [way/968896770](https://www.openstreetmap.org/way/968896770) |
|  | 0.00 | 100% | -122.81562, 37.988 | [way/1223097223](https://www.openstreetmap.org/way/1223097223) |
|  | 0.00 | 100% | -122.41842, 37.85362 | [way/1176577344](https://www.openstreetmap.org/way/1176577344) |
|  | 0.00 | 100% | -122.97481, 37.99231 | [way/934994255](https://www.openstreetmap.org/way/934994255) |
| Mile Rock | 0.00 | 100% | -122.51033, 37.79277 | [way/32289180](https://www.openstreetmap.org/way/32289180) |
|  | 0.00 | 100% | -122.97609, 37.99212 | [way/934994258](https://www.openstreetmap.org/way/934994258) |
|  | 0.00 | 100% | -123.01034, 37.99392 | [way/1312585212](https://www.openstreetmap.org/way/1312585212) |
| Black Head Rock | 0.00 | 100% | -122.50783, 37.78841 | [way/61009342](https://www.openstreetmap.org/way/61009342) |
|  | 0.00 | 100% | -122.81574, 37.98781 | [way/1223097222](https://www.openstreetmap.org/way/1223097222) |
|  | 0.00 | 100% | -122.36493, 37.80748 | [way/1224029688](https://www.openstreetmap.org/way/1224029688) |
| Pyramid Rock | 0.00 | 100% | -122.50675, 37.78945 | [way/32289185](https://www.openstreetmap.org/way/32289185) |
|  | 0.00 | 100% | -122.36511, 37.80756 | [way/1224029687](https://www.openstreetmap.org/way/1224029687) |
| Little Mile Rock | 0.00 | 100% | -122.50984, 37.79252 | [way/32289183](https://www.openstreetmap.org/way/32289183) |
|  | 0.00 | 100% | -122.96593, 37.9894 | [way/934994254](https://www.openstreetmap.org/way/934994254) |
|  | 0.00 | 100% | -122.50665, 37.78948 | [way/61009327](https://www.openstreetmap.org/way/61009327) |
|  | 0.00 | 100% | -122.36346, 37.80744 | [way/1224029690](https://www.openstreetmap.org/way/1224029690) |

## The sea inside the coastline

OpenStreetMap maps the Bay and its tidal arms as sea, bounded by its coastline (768 ways here), not as water
areas. Points every 100 m within 3 km of it, in the meshes' box
(-123.043, 37.408, -121.771, 38.233), are sea or land by which side of the nearest coastline they lie.

| | km² |
|---|---|
| Sea near the coast | 1,409.26 |
| Covered by a reach | 1,135.34 |
| Not covered | 273.92 |
| Land inside the mesh (behind the coastline and in no mapped open water) | 27.42 |

### Sea no reach covers, pieces of 5 ha or more (97)

| Area, km² | Where (lon, lat) |
|---|---|
| 92.37 | -122.99566, 38.11067 |
| 80.52 | -122.50128, 37.49871 |
| 36.60 | -123.00375, 37.69783 |
| 28.99 | -122.90687, 38.16589 |
| 9.17 | -122.93295, 38.05359 |
| 4.32 | -122.67943, 37.91875 |
| 0.52 | -121.97057, 37.45577 |
| 0.50 | -122.40472, 38.14509 |
| 0.40 | -121.77947, 38.02133 |
| 0.28 | -122.39866, 37.96526 |
| 0.23 | -122.34698, 37.58805 |
| 0.18 | -121.99449, 37.46867 |
| 0.18 | -121.78837, 38.03305 |
| 0.15 | -122.50737, 37.59764 |
| 0.15 | -121.78892, 38.05305 |
| 0.13 | -122.22077, 37.49738 |
| 0.13 | -122.19432, 37.51274 |
| 0.12 | -121.95787, 38.04057 |
| 0.12 | -122.15644, 38.04446 |
| 0.11 | -122.10742, 37.45486 |
| 0.11 | -122.65058, 37.90484 |
| 0.11 | -122.48281, 37.94679 |
| 0.11 | -122.49554, 37.97025 |
| 0.11 | -121.77872, 38.0301 |
| 0.11 | -121.8402, 38.07588 |
| 0.10 | -121.99908, 37.47902 |
| 0.10 | -122.13524, 37.56859 |
| 0.10 | -122.38195, 37.76203 |
| 0.10 | -122.42157, 37.80871 |
| 0.10 | -122.49534, 37.92274 |
| 0.09 | -122.12763, 37.55731 |
| 0.09 | -121.96065, 38.04324 |
| 0.08 | -122.02034, 37.4834 |
| 0.08 | -122.22726, 37.49846 |
| 0.08 | -122.18599, 37.51825 |
| 0.08 | -122.29386, 37.57243 |
| 0.08 | -122.2247, 37.74634 |
| 0.08 | -122.50604, 37.96723 |
| 0.08 | -122.13633, 38.02681 |
| 0.08 | -121.90493, 38.05053 |
| 0.07 | -122.10945, 37.45852 |
| 0.07 | -122.01479, 37.48088 |
| 0.07 | -122.21207, 37.52597 |
| 0.07 | -122.23793, 37.55231 |
| 0.07 | -122.38041, 37.66331 |
| 0.07 | -122.38528, 37.67783 |
| 0.07 | -122.28233, 37.79243 |
| 0.07 | -122.44904, 37.8072 |
| 0.07 | -122.4788, 37.91654 |
| 0.07 | -122.52694, 37.94159 |
| 0.07 | -122.77838, 37.94711 |
| 0.07 | -121.78336, 38.03203 |
| 0.06 | -122.05236, 37.47722 |
| 0.06 | -122.01309, 37.49925 |
| 0.06 | -122.21346, 37.50285 |
| 0.06 | -122.28765, 37.57494 |
| 0.06 | -122.34457, 37.59098 |
| 0.06 | -122.29884, 37.79063 |
| 0.06 | -122.44476, 37.80607 |
| 0.06 | -122.53375, 37.94247 |
| 0.06 | -122.4994, 37.97124 |
| 0.06 | -122.96162, 38.05488 |
| 0.06 | -122.28803, 38.08786 |
| 0.05 | -121.95947, 37.44133 |
| 0.05 | -122.00591, 37.47389 |
| 0.05 | -122.0255, 37.47749 |
| 0.05 | -122.03028, 37.48072 |
| 0.05 | -122.02459, 37.48144 |
| 0.05 | -122.16166, 37.49835 |
| 0.05 | -122.20697, 37.52371 |
| 0.05 | -122.33812, 37.59008 |
| 0.05 | -122.49955, 37.60879 |
| 0.05 | -122.15164, 37.63721 |
| 0.05 | -122.39163, 37.698 |
| 0.05 | -122.21129, 37.70843 |
| 0.05 | -122.36157, 37.73074 |
| 0.05 | -122.28598, 37.76617 |
| 0.05 | -122.27755, 37.76761 |
| 0.05 | -122.26025, 37.77876 |
| 0.05 | -122.49523, 37.78793 |
| 0.05 | -122.28848, 37.79099 |
| 0.05 | -122.41326, 37.80952 |
| 0.05 | -122.30966, 37.82013 |
| 0.05 | -122.30897, 37.87085 |
| 0.05 | -122.51094, 37.88668 |
| 0.05 | -122.51868, 37.89099 |
| 0.05 | -122.52414, 37.89513 |
| 0.05 | -122.4884, 37.92103 |
| 0.05 | -122.50001, 37.92589 |
| 0.05 | -122.51003, 37.94262 |
| 0.05 | -122.51413, 37.96816 |
| 0.05 | -122.45902, 37.99909 |
| 0.05 | -122.98363, 38.00287 |
| 0.05 | -122.29987, 38.01132 |
| 0.05 | -121.92827, 38.03794 |
| 0.05 | -122.02208, 38.07931 |
| 0.05 | -122.01479, 38.08741 |

### Land inside the mesh, pieces of 5 ha or more (73)

| Area, km² | Where (lon, lat) |
|---|---|
| 2.35 | -121.86247, 38.03883 |
| 2.04 | -121.84943, 38.04336 |
| 1.08 | -122.03421, 37.4666 |
| 1.07 | -122.3797, 38.14083 |
| 0.76 | -121.99011, 38.12701 |
| 0.40 | -122.00717, 37.46366 |
| 0.37 | -122.27827, 38.05744 |
| 0.35 | -122.27651, 38.07299 |
| 0.21 | -121.80385, 38.034 |
| 0.20 | -121.9791, 37.46872 |
| 0.17 | -122.97807, 37.99345 |
| 0.15 | -122.04698, 37.49272 |
| 0.12 | -122.02523, 37.46118 |
| 0.12 | -122.34732, 37.90829 |
| 0.11 | -122.16404, 37.67053 |
| 0.09 | -122.07273, 38.02675 |
| 0.09 | -121.81038, 38.04374 |
| 0.09 | -122.08083, 38.13057 |
| 0.08 | -122.00868, 37.44608 |
| 0.08 | -122.03301, 37.45114 |
| 0.08 | -122.23509, 37.54961 |
| 0.08 | -122.2136, 37.70081 |
| 0.08 | -122.53507, 37.94396 |
| 0.08 | -122.3959, 37.95734 |
| 0.08 | -122.06631, 38.119 |
| 0.07 | -122.3765, 37.66164 |
| 0.07 | -122.49539, 37.66755 |
| 0.07 | -122.31942, 37.88981 |
| 0.07 | -122.36788, 37.92142 |
| 0.07 | -122.81221, 37.98643 |
| 0.07 | -123.00185, 37.99388 |
| 0.07 | -122.94037, 38.03165 |
| 0.06 | -122.01195, 37.4336 |
| 0.06 | -121.9666, 37.46043 |
| 0.06 | -121.96869, 37.46777 |
| 0.06 | -122.12276, 37.47602 |
| 0.06 | -122.15369, 37.4952 |
| 0.06 | -122.14287, 37.59368 |
| 0.06 | -122.38328, 37.67207 |
| 0.06 | -122.18993, 37.6932 |
| 0.06 | -122.19714, 37.7037 |
| 0.06 | -122.32996, 37.78194 |
| 0.06 | -122.28404, 37.79513 |
| 0.06 | -122.48043, 37.8266 |
| 0.06 | -122.31421, 37.83814 |
| 0.06 | -122.32294, 37.87322 |
| 0.06 | -122.49807, 37.87846 |
| 0.06 | -122.67795, 37.90664 |
| 0.06 | -122.41193, 37.93587 |
| 0.06 | -121.80854, 38.03974 |
| 0.06 | -121.97305, 38.07452 |
| 0.06 | -122.0184, 38.0964 |
| 0.06 | -122.31478, 38.11169 |
| 0.06 | -122.07343, 38.14047 |
| 0.05 | -121.98747, 37.46436 |
| 0.05 | -122.38867, 37.70951 |
| 0.05 | -122.3832, 37.77354 |
| 0.05 | -122.41872, 37.8106 |
| 0.05 | -122.37136, 37.81024 |
| 0.05 | -122.4506, 37.87319 |
| 0.05 | -122.43899, 37.88164 |
| 0.05 | -122.70175, 37.89477 |
| 0.05 | -122.47405, 37.90934 |
| 0.05 | -122.40825, 37.93308 |
| 0.05 | -122.48999, 37.93794 |
| 0.05 | -122.52301, 37.94316 |
| 0.05 | -122.47997, 37.9428 |
| 0.05 | -122.51003, 37.94352 |
| 0.05 | -122.42715, 37.96474 |
| 0.05 | -122.48043, 37.97139 |
| 0.05 | -122.91646, 38.02895 |
| 0.05 | -121.9515, 38.07643 |
| 0.05 | -122.02846, 38.13777 |
