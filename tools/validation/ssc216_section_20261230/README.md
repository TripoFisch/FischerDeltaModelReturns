# The Benicia monitor and the inlet to channel 441

Read the [survey plan](protocol.md), [counts and inputs](results.json) and [survey](section.py). This is a geometric test. It does not simulate currents or tidal elevations.

## Evidence

The earlier [terrain survey](../delta_turner_maps_20261230/README.md) documents the DWR centerlines and [March 2025 ten-metre Delta terrain](https://data.cnra.ca.gov/dataset/f902e012-7d8d-429c-8a1a-2bf5b4312532/resource/d10040a8-4880-4f0e-90e7-86f57556bd9d). Coordinates are in NAD83 UTM zone 10N and elevations in metres relative to NAVD88. We took the USGS station position from the NAD83 location fields in the earlier [Benicia sample archive](../delta_ssc_field_20261230/sources.json). This survey reads only the station metadata. The coordinate transform treats regional geographic longitudes and latitudes together at the ten-metre terrain scale.

The closed water polygon comes from [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Protomaps](https://protomaps.com/). The [California Department of Fish and Wildlife environmental sensitivity shoreline](https://services2.arcgis.com/Uq9r85Potqm3MfRV/ArcGIS/rest/services/biosds3115_fnu/FeatureServer/0) provides a separate bank location check. The extracted lines were clipped and projected for distance measurements under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The lines do not form a closed water mask. No independent satellite image was available in this offline comparison.

Only wet cells connected to a seed near the stage count. Coordinates refer to grid centers and cells must share a side. A path deeper than 19 ft requires this connection independently at that depth. The reported lower half of all connected water assumes two equal thicknesses. The deeper passage counts the water below 19 ft of depth and is a different quantity. No observed depth profile establishes that split.

The union of nominal model channel strips provides an overlap screen. The individual overlap counts can intersect, so do not add them. Even the calculation that ignores the model footprint leaves the lower half of the four-kilometre corridor well short of the larger proposed volume. The visible water cannot be appropriated as a second inlet reservoir.

## Reproduction

Use the pinned local archives. INPUTS contains the original extract.zip and dem.zip. WEB is the directory holding the original 11455780.csv with the SHA-256 in the report. OUT is empty private scratch. Start at the repository root with the earlier geospatial environment, including rasterio, pyproj, scipy and shapely.

~~~sh
V=tools/validation
D=$V/ssc216_section_20261230
export PYTHONPATH="$D:$V/delta_turner_maps_20261230:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$D/check_section.py"
python -B "$D/section.py" "$INPUTS" "$WEB" "$OUT/section.json"
cmp "$D/results.json" "$OUT/section.json"
~~~
