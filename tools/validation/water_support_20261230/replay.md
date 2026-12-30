# Bank and marsh studies, 30 December 2026 UTC

These are local placement checks for ambient water. They do not forecast water levels, change solver inputs or compare with other models. The controls use the 2.1.4 implementation at 1194c3aae756e811de8766539a78a645bff24d0e and published geometry retrieved on 30 December. The boundaries are [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Protomaps](https://protomaps.com/). The map is an operational reference for bank crossings and may itself be wrong. Contains modified Copernicus Sentinel data 2025 and 2026. Source [Element 84 Earth Search](https://earth-search.aws.element84.com/v1), [SCL classes](https://custom-scripts.sentinel-hub.com/custom-scripts/sentinel-2/scene-classification/), [licence](https://cds.climate.copernicus.eu/licences/ec-sentinel).

The CSV uses counts of test points in each declared display reach. A zero denominator means no such geometry was tested. Missing excludes outside extent. Dry means no mapped support. It does not prove dry ground. These are fixed positions, independent of flow, stage, hidden reaches, the visit time and zoom. An omitted dot is not a lost unit of mass. The one-hour probes use the final map for both walkers in regions.csv. The earlier pool-results.json compares the walks on the unmodified map. Each step is one minute. Repeated misses by one walker count separately. A wet-to-wet crossing is a control step between two supported positions that touches a polygon edge, possibly a conservative tile boundary. Guarded steps touching any edge are rejected. The probe uses Gaussian kicks from a repeatable generator, paired by starting point and time. It reproduces the motion test with the actual pool sample lookup and segment test. It does not replay a live particle history.

## Reproduction

From repository root use Python with NumPy, rasterio, scipy, pyproj and Shapely, Rust and Node 22. Use an empty private working directory for CACHE and a separate checkout of the control for BASE. Keep any matching pre-existing geometry cached under CACHE/data/region/reach.json. If the public current URL now serves different geometry, the receipt check stops. An exact rerun then requires archived matching geometry. Satellite acquisitions are separately identified and hashed. The publication omits full tiles and cached model inputs.

```sh
D=tools/validation/water_support_20261230
python "$D/pin.py" "$CACHE/data"
node --experimental-strip-types "$D/static.mjs" "$BASE" "$CACHE" "$CACHE/before.json"
node --experimental-strip-types "$D/static.mjs" . "$CACHE" "$CACHE/streams.json"
node --experimental-strip-types "$D/static.mjs" . "$CACHE" "$CACHE/networks.json" networks
python "$D/run_probe.py" "$CACHE"
python "$D/marsh.py" "$CACHE"
# For the rejected first map, point the region file in a disposable copy
# at CACHE/candidate.json and replay with --marsh instead of --hull.
python "$D/marsh.py" "$CACHE" --hull
cmp "$CACHE/candidate.json" regions/sf-bay-delta/display_water.json
node --experimental-strip-types "$D/check_indices.mjs" "$CACHE"
node --experimental-strip-types "$D/static.mjs" . "$CACHE" "$CACHE/after.json" networks --marsh
node --experimental-strip-types "$D/check_cells.mjs" . "$CACHE" "$CACHE/check-cells.json"
node --experimental-strip-types "$D/bend.mjs" "$CACHE"
python "$D/run_probe.py" "$CACHE" --hull
python "$D/table.py"
```

Compare the four static files to static-before, static-streams, static-networks and static-after. Check the receipt hashes before treating positions as identical. The final mask occupies only six polygons inside the two sample envelopes. It deliberately does not infer water elsewhere.
