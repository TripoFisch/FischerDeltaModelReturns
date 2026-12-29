# Aerial evidence at three places where the maps disagree

We chose the two largest [connected mapped patches missing from the Bay mesh and the largest converse patch](channels.json). Each square is 3.6 km across, centred on an interior point of the patch. The underlying area can extend beyond the image. We viewed all three original-colour images and the projected overlays. The study includes [exact window definitions](tiles.json), [source tile identifiers and flight dates](flights.json), [pixel counts](aerial.json) and [the overlay code](coastcheck.py). The photographs remain outside Git.

## What is visible?

- **South Bay**, 37.43461° N, 122.01937° W. The 5.36 km² mapped omission includes a broad water-filled basin. Several berm-like strips separate it from neighbouring curved waterways. A diagonal line crosses the basin, and image brightness changes abruptly along a mosaic seam. A water surface is visible. Whether it exchanges freely with the waterways is unresolved.
- **Northern channel**, 38.14833° N, 121.91365° W. The 3.42 km² omission follows a large, distinct bend with smaller wet features and branches to the west. There is no main-mesh water in the comparison window. The image supports taking the channel seriously. A separate network could already carry that water. Check the river representation and channel endpoints before adding a second connection.
- **[Browns Island](https://www.ebparks.org/parks/browns-island)**, 38.03975° N, 121.86415° W. The 2.12 km² model-only area spans mostly textured and vegetated ground with smaller winding waterways. The image does not resemble a single unobstructed through-channel. It also does not establish a permanent dry mask. Tidal storage and horizontal transport need separate checks here.

## Independent brightness check

For each centre pixel we divided green brightness minus near-infrared brightness by their sum. The table gives the percentage above zero. The three classes are the disagreement patch, water connected in both model and map, and pixels outside both water geometries. We excluded separate water polygons. In the second panel for each location we also omitted pixels within 15 m of either shoreline.

| Window | Exclusion | Patch | Both wet | Both dry | Eligible |
|---|---|---:|---:|---:|---|
| South Bay | None | 100.00% | 83.37% | 47.47% | Yes |
| South Bay | 15 m | 100.00% | 96.06% | 48.95% | Yes |
| Northern channel | None | 89.67% | No pixels | 12.63% | No |
| Northern channel | 15 m | 92.77% | No pixels | 12.42% | No |
| Browns Island | None | 29.75% | 94.05% | 79.22% | No |
| Browns Island | 15 m | 30.48% | 94.61% | 79.41% | No |

The [declared rule](rims-air-plan.md) required at least a 15 percentage point difference between the two reference classes at zero. It also required the same interpretation at thresholds of −0.1 and +0.1 and with and without the edge strip. Only the South Bay patch passed. It consistently looked more like water. The northern case has no jointly wet reference pixels. At Browns Island the untrimmed references separated by slightly **less** than 15 points. The apparent contrast inside that island remains a qualitative observation.

The 'both dry' class uses the two principal connected surfaces. Independent water polygons and the landward clip can leave actual water in a nominally dry class. The high positive fraction in this reference near Browns Island illustrates the risk. These are screening values based on mosaic brightness, without a simultaneous tide record. Do not infer continuous inundation, salinity, water depth or new flow from them.

## Image source

[USDA National Agriculture Imagery Program 2022, distributed by California Department of Fish and Wildlife](https://catalog.data.gov/dataset/naip-2022-4-band-60cm-california-c05ed), [CC BY](http://www.opendefinition.org/licenses/cc-by). The official [four-band service](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022_4Band/ImageServer) provided the imagery, sampled at 3 m from its 60 cm product using nearest-neighbour selection. The analysis used all four bands and the private views show the first three. The catalog includes 19 May and 8 September 2022 acquisitions in all windows, plus 18 May 2022 near Browns Island. These are potential tile acquisition days, and the mosaic does not resolve one date for every pixel.
