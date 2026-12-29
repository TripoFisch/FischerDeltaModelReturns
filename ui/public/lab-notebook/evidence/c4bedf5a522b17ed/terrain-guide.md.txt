# Test of crossing points on the post-construction surface

The [DWR Zone 2 service](https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone2_Hydroflattened_2025_LIDAR/ImageServer)
is referenced to NAD83(2011) California State Plane Zone 2 (EPSG 6418).
Horizontal and vertical units are US survey feet. Heights use NAVD88.
One US survey foot equals exactly 1200/3937 metres in this experiment.
The service describes a 1 ft grid of bare-earth elevations with
hydroflattened water. The nearest available surface pixel at each
1 m analysis point is used. No model channel depth is inferred.

**Rules fixed before inspecting any elevations.** The five extracts
are 1600 by 1600 nominal one-foot pixels each, centered on the
design and aligned with the original grid. The first file's CRS
and pixel metadata were checked before writing these details.
Reject absent, non-finite or physically unsupported values outside
−15 to +30 m. Never fill a gap in the primary test.

Each profile measures the highest mapped surface for every station
along the levee over ±40 m across its estimated center. A test
interval is one continuous stretch of crossing profiles below the
chosen level. Check whether the flanking slopes each reach at least
0.5 m above the interval's representative crest. Use the median
crest of the interval and the 90th percentile across the 100 m
immediately to either side. Require at least 20 full profiles on
each side. A low notch that reaches the observation-window edge
cannot be checked on both sides. The 100 m controls read the crest
of the local profile even if that point lies inside the candidate.
The width is a projected span at this sampling resolution.

Require the primary 1.5 m raw interval to be at least 10 m wide,
contact the ±60 m central search window and overlap at least half
of the shorter interval in either 25 or 55 m checks meeting the
same conditions. Also show the effect of a 3 by 3 pixel median.
For the secondary search, erode the two-dimensional mask using
four-connected neighbors before cropping to the central window,
so that erosions do not delete the endpoints being tested. Find
paths that reach from −40 to +40 m with respect to the path outward
normal. For the 2024 check, include mapped tidal mud and ditches
as well as tidal open water. Use the independent contact centers
and the same transverse band. This map cannot verify water depths.

Run the registered engineering survey first. In retrieval scratch
run `python -Bu fetch_terrain.py`, then offline in the validation
environment `python -Bu terrain_paths.py`. The final image is a
derived figure of the topographic survey. Its unit, uncertainty and
hydroflattening caveats apply to each crossing.
