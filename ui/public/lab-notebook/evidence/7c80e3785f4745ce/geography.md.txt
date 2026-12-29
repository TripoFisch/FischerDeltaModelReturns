# What counts as Bay water?

The comparison uses [NOAA’s archived January 2021 grid](../bay_fvcom_20261229/mesh-requests.json) and Sturgeon's existing geographic exclusions. The grid is a model of water. The polygon overlay and the aerial image checks ask how well that footprint represents the landscape.

## A failed search is different from an absent wet triangle

The model normally tests the twelve nearest triangle centres. Where a point is near a long edge, its true containing triangle can rank lower. Two of the 164 missed [original centre probes](location.json) lay in triangles whose centres ranked **thirteenth**. An independent triangular locator agreed. A broader nearest-centre search happened to fix these two cases. Its success depends on the triangle geometry.

Our [second test](locate.py) only revisits misses. It retrieves all triangle bounding boxes covering the point and tests containment with boundary points included. It preserves every earlier hit. For the archived coarsening this left 162 genuine misses among 101,404 source probes. Four of those are disconnected, outside the large pressure domain. All [four identities](baseline.json) remain excluded. There is no new hydraulic link.

## Which coastline is retained?

The [interior simplification](cavity.py) fixes every existing boundary segment, every earlier retained vertex in the pressure domain and the vertices of any partly dry triangle. It removes independent interior stars in batches and triangulates each surrounding polygon without crossing the ring. The second alternative, called **sleeve** in the files, also preserves one ring of interior vertices along the shore. All source depths were positive on this connected cut. The dry-element safeguard did not encounter actual dry vertices in this case.

| Mesh | Vertices | Triangles | Grid water omitted, km² | Added, km² | Missed source centres after search | Worst shape ratio |
|---|---:|---:|---:|---:|---:|---:|
| [Earlier simplification](edges-original.json) | 8,429 | 13,163 | 6.986 | 7.761 | 162 | 34803.78 |
| [Connected source](edges-full.json) | 53,626 | 101,400 | 0.000 | 0.000 | 4 | 3.18 |
| [Interior only](edges-cavity.json) | 10,554 | 15,256 | 0.000 | 0.000 | 4 | 10.44 |
| [Keep a shore ring](edges-sleeve.json) | 13,998 | 22,144 | 0.000 | 0.000 | 4 | 8.92 |

The shape ratio is the longest side squared divided by twice the triangle area. Long thin triangles give larger ratios. The earlier simplification covered four of the 40 excluded island-cell centres. Neither new method covers any of those centres. All ten measurement placements pass the strict water-path screen at both resolutions.

One difference remained. The interior-only grid put **two new triangle centres inside island outlines**. It passed the first test against the forty original probes. The [stronger island check](overlap.json) independently flagged those two new centres in Montezuma and Ogilvie islands. The shore-ring variant passed both. Neither variant repairs an error already present in the source. The connected source, interior-only and shore-ring meshes each put 0.093 km² of water inside the three explicit island outlines, compared with 0.148 km² in the earlier simplification.

## Storage and local speed

Using only retained corner depths changed the wet volume by 0.350% without the extra ring and 0.274% with it. For a [second calculation](prisms.py), intersect each new triangle with every fine triangle it overlaps. Linear depth averaged over the overlap polygon equals the value at its area centroid. Summing those pieces restores the original wet volume to floating-point precision. The largest local area accounting discrepancy was below 0.000001 m². The check also covers crossed diagonals on a sloped bed.

The table gives mean absolute differences in the complex response from the full grid. The tide is the lunar semidiurnal wave normalized to 1 m at San Francisco. Each velocity error combines both components. The steady river test introduces 1 m³/s at the eastern boundary and requires the full amount to leave at the coast.

| Method | Tide at five gauges, cm | Tidal velocity at four meters, cm/s | Steady stage, µm | Steady velocity, µm/s |
|---|---:|---:|---:|---:|
| [Interior, corners](volume-cavity.json) | 2.081 | 9.566 | 0.579 | 2.814 |
| [Interior, integrated](volume-cavity.json) | 0.724 | 7.747 | 0.159 | 2.111 |
| [Shore ring, corners](volume-sleeve.json) | 1.057 | 8.110 | 0.545 | 2.785 |
| [Shore ring, integrated](volume-sleeve.json) | 0.476 | 7.798 | 0.090 | 2.616 |

This test compares pressure solutions to each other. Local currents remain sensitive to triangulation even after the total wet volume agrees exactly. The [measured-gauge checks](stations.md) answer the separate accuracy question.

## Beyond the model grid

We compared full projected polygons against the same [display shoreline](../bay_strait_20261229/shore.py) in UTM zone 10N. The window east of easting 544,200 m spans the entrance in our earlier survey. Projecting the outlines to the same coordinates did not create any inverted triangles. Small differences between areas here and in the first table reflect the different coordinate systems.

A simple east-of-entrance cut produced **160.52 km²** of mapped water outside the full hydraulic footprint. That number includes disconnected water and an 85.24 km² patch along the coast. We repeated the [comparison by connectivity](channels.json), taking the single polygon in each layer that contains the survey seed near Angel Island, 37.915° N, 122.427° W.

| Projected category | Earlier grid, km² | Connected source and both improved grids, km² |
|---|---:|---:|
| Connected in both | 1119.840 | 1121.162 |
| Connected on map and absent from all model water | 32.513 | 31.192 |
| Connected in model beyond any mapped water | 23.820 | 21.224 |
| Separate on map and absent from all model water | 129.286 | 129.328 |
| Connected in model and separate on map | 0.169 | 0.128 |
| Separate in model and connected on map | 0.000 | 0.000 |

Some parts of this region are represented by separate river channels or marsh storage. An absent Bay triangle does not establish that the whole model lacks water there. The [aerial audit](air.md) illustrates the distinctions.
