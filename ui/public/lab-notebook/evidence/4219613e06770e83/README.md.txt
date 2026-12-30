# Drawing complete pool shores

We rebuilt the six sets of source lines from OpenStreetMap contributors
(ODbL, https://www.openstreetmap.org/copyright), USGS NHD and the two
regional cell sets. See the existing regional source descriptions and
attribution in the supplement. Public services can change. Keep previous
responses outside the checkout and never replace the installed file when
a comparison fails. The grouped polygons are included for offline checks.

Run from the checkout root with the Python test extras and UI dependencies
installed. Set P to an empty private directory and D to a scratch output
directory. Use the first two network commands only for a new acquisition.

```sh
PT=tools/validation/delta_pool_topology_20261230
RG=regions/sf-bay-delta
python "$PT/get_public.py" "$RG" "$P"
python "$PT/liberty.py" "$RG" "$P"
python "$PT/reconstruct.py" "$RG" "$P"
python -m pytest -q python/tests/test_pool*.py python/tests/test_dsm2*.py python/tests/test_delta*.py
(cd ui && npm test && npm run check && npm run build)
(cd ui && node --input-type=module -e 'import { build } from "vite"; await build({configFile:false,logLevel:"error",build:{minify:false,outDir:process.argv[1],lib:{entry:"../tools/validation/delta_pool_topology_20261230/browser.js",name:"PoolTest",formats:["iife"],fileName:()=>"test.js"}}})' "$D")
python "$PT/browser.py" "$D/test.js"
```

For the browser check install Playwright and Chromium or supply SHELL_BIN.
The browser runs the viewer source hook and both editor paths with an
in-memory map object. It checks the resulting GeoJSON and rasterizes a
known island and two basins on canvas. This does not check WebGL tile
simplification or the live site. The synthetic generator tests failed on
the baseline because the open path was accepted and the separate rings
had no polygon grouping. After the repair 116 Python and 85 UI tests passed.
Svelte reported no warnings or errors and Vite built the application.

The optional `--write` on reconstruct.py creates the regional supplement
and results after matching every original sample, area and simplified
path, allowing order changes. New pool preparation writes polygons inline.
A stale supplement is skipped individually by content digest. The legacy
proxy unions the polygonal portions of repaired individual paths. It is
a diagnostic, since malformed input has no uniquely defined fill.
Areas are in California Albers (EPSG 3310). Two fixed five-decimal sample
positions fall beyond a bank by 0.328 m and 0.088 m. They stay in place.
The water surfaces do not assert contemporaneous inundation or new
hydraulic connections between separate bodies.
