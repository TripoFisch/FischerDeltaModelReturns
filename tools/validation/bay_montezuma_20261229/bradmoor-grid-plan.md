# Can topography and the engineering plan put all five cuts into a conservative grid?

Registered on 29 December 2026 UTC. No hydraulic comparison or new time
series here. This study uses static public terrain and the six prior model
geometries. Never access the reserved dates or a 2025 validation archive.
The [design](design-guide.md), [survey](terrain-guide.md) and
[2024 vegetation](map-method.md) were examined earlier. The two older
restoration trials improved flow and relative timing but lost individual
salt comparisons. Both missed the surveyed locations. The full 2025
surface surrounding the restoration has yet to be obtained. The small
survey windows around the five crossings are known.

## Bank and coverage

Trace the island perimeter from the 2021 pre-project plan's exterior
levee, following the **inner** side beside EB5 and EB6 where the earlier
outline cut a corner. Apply the same ten-landmark transform. Use the
physical side of the local levee from the design survey. Check the
position of each center against the polygon. Retain the bounds of
the earlier computational window. Check a strict cell-inside rule
using half a cell diagonal plus numerical margin. Keep the original
channel exclusions based on half the widest represented cross-section
at +1.5 m plus ten metres, and rule out overlap with existing pools or
blocks. No water-area or volume increase outside the levee.

Use a 60 m primary cell, one face for each of five proposed cuts.
Also check the same 60 m cells after shifting the grid northeast by
30 m and the same footprint with 45 m cells. Orientation and station
locations are fixed. Use the nearer model endpoint of the same bank's
channel. Require an actually exposed cell edge whose outward normal
projects at least 0.5 onto the design outward direction. Take the
nearest such edge to each registered opening. Compare the **edge**
offset to physical and coordinate uncertainty. Require a distinct edge
and cell for each cut, horizontal error at most two cell lengths, less
than one cell difference along the levee, same-bank node distance under
1 km, and the same connected block. The two-cell allowance includes a
cell removed for representation and up to 60 m location uncertainty.
Report any failures. A closer point on the far side of the slough
cannot substitute for a different bank. Use these rules independently
of the measured tide and salt scores.

## Terrain

Use one public [DWR Zone 2](https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone2_Hydroflattened_2025_LIDAR/ImageServer)
surface clipped over the registered footprint at 5 US survey feet
spacing. NAD83(2011) Zone 2 horizontal, NAVD88 height. Sample inside
each supported cell on a regular fine mesh. No interpolation over
missing values. Report hydroflattened and unknown support explicitly.
Do not assign a water-plane elevation to submerged ground. Where
the 2024 aerial classification identifies tidal open water or a ditch,
or the DWR product is below the permit's upper sill of 0 m, test two
hypothetical shallow floors at 0 and −0.3048 m. Both are engineering
assumptions motivated by the [permit's range of sill elevations](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=193439#page=4).
A dry bank inside a mapped water unit should remain dry when the public
surface shows a levee. Preserve all measured topography above the high
tidal level of +1.5 m. Wherever the terrain appears to be a higher
flat water plane, replace it by the same hypothetical floors and report
this separately. Never present these assumptions as a terrain survey.
Use an area mean per cell. Keep both floor scenarios on the same mask.

Exclude cells that mostly cover non-tidal ground or existing outer sloughs,
and keep mean elevations of +2.5 m or lower. Preserve the earlier cap of
470 acres (1.902 km²), removing the highest cells if necessary. Require
one connected interior. Keep the nearest five surfaces at a hypothetical
invert of 0 m and compare against the lower permit sensitivity. Measure
the resulting active area and static volume at +0.5, +1 and +1.5 m and
compare with the first restoration layouts. Report actual counts removed,
coverage and storage differences. Reject unsupported openings. If a
primary layout fails, report it separately and apply the two planned
alternatives without changing an error criterion after the fact.
Any new solver experiment needs its own registered plan. No selection
using a conductivity or hydraulic score in this study.
