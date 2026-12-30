# Bridge-to-gauge distances and discharged water

The [regional configuration](../../../regions/sf-bay-delta/region.toml) associates DWR OBB with USGS 11302000 below Goodwin Dam because the previously supplied CDEC coordinates were in the Delta. It treats the release as a proxy. The [agency review](../budget216_boundary_evidence_20261230/README.md) records the state and federal sources and dates. The November 29 [Weather Service points](../../../regions/sf-bay-delta/flood_stages.toml) were checked against the [Stanislaus centerline](../../../regions/sf-bay-delta/stanislaus.json) and the [lower San Joaquin path](../../../regions/sf-bay-delta/san_joaquin.json) on December 30, 2026.

The closest segment to the federal bridge coordinate lies 19 m away, 17.19 km downstream of the configured start. The state value has a 361 m offset and gives 15.94 km. The resulting distances to the configured Ripon gauge are 49.51 and 50.76 km. The two independent Ripon coordinates themselves project 2.34 and 2.46 km above that configured position. They need a joint survey before moving either endpoint. At Vernalis, the VNSC1 point is 1.43 km in a straight line from the nearest point, the last vertex. That supports a real separation from the handoff. The omitted curve cannot be measured from a nearest endpoint.

The common mask across every speed, clock and geometry retained 2,319 of 2,352 hours. At one metre per second the error in hourly flow changes rose from 0.282 to 0.358 or 0.355 m³/s. The mean gaps remained between −2.76 and −2.80 m³/s. The timing differences were sensitive to speed. At half a metre per second the federal bridge reduced discharge RMSE from 4.40 to 3.93 m³/s but improved both gap and hourly change on only two dates. No placement alone explained the deficit. The locations in results.json include the closest projected segment candidate at least 500 m away along the line. That field is a geometry check on other segments and is not a statistical error band.

## Reproduction

Follow the [source record](../budget216_sources_20261230/README.md) and [flow ledger](../budget216_balances_20261230/README.md) setup. Use pyproj with EPSG 32610 available locally. Run the offline checks and repeat the diagnostic.

~~~sh
F=$V/budget216_bridge_20261230
python -B -m pytest -p no:cacheprovider -q "$F/check_bridge.py"
python -B "$F/bridge_check.py" "$REF" "$OUT/bridge.json"
cmp "$F/results.json" "$OUT/bridge.json"
~~~
