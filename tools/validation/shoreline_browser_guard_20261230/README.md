# Pool bank edits in the built viewer

The map retains its original water polygons. The optional bank files affect only pool movement in the viewer. Each file uses the existing bank packet order, including four coverage edges. A change to the shape, coordinates, order or endianness invalidates its lookup. Vite loads the asset URL as a string. A browser without a matching input, digest support, a timely response or a verified result uses the complete original packet.

## Reproduction

First follow the [pool replay instructions](../shoreline_pool_replay_20261230/README.md) to populate OUT/walk. Use the full verified geometry archive for ARCHIVE. Regenerate the four assets into a fresh comparison folder. Use a separate empty BUILD folder for Vite, an absolute path to a compatible Chromium for CHROME_BIN, Python Playwright, Node 22 and the installed UI dependencies and WebAssembly bindings. From the project root run the following checks.

```sh
D=tools/validation/shoreline_browser_guard_20261230
python "$D/generate.py" "$OUT/walk" "$OUT/compare"
diff -qr "$OUT/compare/banks" ui/src/ui/banks
cmp "$OUT/compare/bankManifest.json" ui/src/ui/bankManifest.json
(cd ui && node --experimental-strip-types --test "src/**/*.test.ts" "tests/*.test.js")
(cd ui && node_modules/.bin/svelte-check --tsconfig ./tsconfig.json)
(cd ui && node_modules/.bin/vite build --outDir "$BUILD")
python "$D/browser.py" "$BUILD" "$ARCHIVE" "$OUT/worker.json"
```

Compare the tests in worker.json to chromium.json. The browser version may differ. The fixture supplies an offline index and a receiving worker in place of a full forecast. It loads the built application, the nine real shoreline assets, the geometry from the pinned archive and the compiled WebAssembly bank constructor. A receipt is sent back within the test only after WebAssembly accepts the transferred edges. The changed-geometry case reconstructs the expected unedited packet independently. No network response comes from a live site. No field measurements, map sources, forecasts or stored cycle files are overwritten.

The archived generator checks only the four eligible masks in this experiment. A new mask requires repeating the geometry and movement tests. The input credit and licensing information remains in the regional map and the [original archive study](../water_support_20261230/replay.md).
