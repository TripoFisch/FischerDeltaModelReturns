# Rebuilding the Bradmoor surface mesh

First reproduce the [agency alignment](design-guide.md), the [crest
survey](terrain-guide.md), the earlier 393-cell ground record and the
[VegCAMP 2024 layer](map-method.md). Use those registered engineering
positions and the original site study paths. In isolated public retrieval
scratch run `python -Bu fetch_revised.py`. In offline study scratch run

```sh
for x in survey shifted narrow
do
    python -Bu revised_grid.py "$x"
done
python -Bu grid_audit.py
```

The green exterior levee in DWR's 2016 photograph with 2021 plan
markings defines a closed ring. The original unscaled pixel list is in
[the mesh builder](revised_grid.py). The registered crossing centers
lie within 18 m of the digitized line. Keep cells farther inside this
boundary than 0.72 cell widths and at least the same distance plus
10 m beyond the previous channel exclusion. The separate review checks
every retained quadrilateral and all other channel centerlines, pools
and active ground configurations. The distant Cosumnes tributaries
902 and 903 have no nominal width field. The code requires both axes
to be more than 10 km away. The assumed 470-acre area cap uses
the model cell area. We also give the projected UTM area.

The topographic product is the public [DWR static Zone 2
survey](https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone2_Hydroflattened_2025_LIDAR/ImageServer)
exported at a five-US-survey-foot spacing. The quantity in each
ground cell is an area average of 3 m point samples. We use nearest
pixels and the common coverage ID. Exclude any cell containing an
unsupported or out-of-range height (outside −15 to +30 m). At the
sample level exclude a cell if half or more of it comprises outer
slough, unmapped or non-tidal ground. Retain mapped emergent wetland,
mudflat, ditch, other tidal vegetation and tidal open water.
Limited fractions of nominally dry ground can remain in mixed cells.

A flattened surface over open water cannot measure a channel floor.
Use an **assumed** invert for elevations below zero, any other exact
three-by-three flat area below +1.5 m, and tidal ditches or open water
below +1.5 m. The surfaces at or below zero are common in this
product. An apparent water plane may also cover actual dry depressions.
In each trial preserve the higher terrain. The last step assigns the
approach cell and its inlet the same nominal invert. Use the same
active cells and registered geometry in both sensitivity cases. Report
the initial volume and individual exchanges when connecting the grid.

The [grid review](grid-review.json) includes the two failed 60 m layouts.
The first failed the two-cell distance rule at EB5. The second failed
the along-levee displacement rule at EB8. Only the 45 m geometry
passed. The smaller grid improves registration and permits a one-face
opening inside the range in the project permit. Independent physical
widths and local water levels are still uncertain. The six historical
models couple at existing nodes hundreds of metres away.

One validation assertion stopped on a floating point rounding difference
of less than 0.000000000001 m in the lower trial. The comparison permits
that rounding error. A separate check stopped on the two outlying
Cosumnes records without width fields. The distance check above handles
these separately. Neither changed any topology, station, opening or
height.
