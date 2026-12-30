# New Hope and West of Snodgrass experiments

30 December 2026 UTC. Private compute workspace at base bac46efdce3f08a0c78f3aa712ed290d44c2248f plus the local display changes in the source receipt. The records here distinguish simulated storage, map symbols and actual pixel classifications. They do not validate an observed flood. No protected verification archive was used.

## Hydraulic controls

Run from the repository root with the repository Python environment, native fdmr_py extension, NumPy and the private inputs. Set CACHE to the local network.pickle freshly generated with tools/validation/delta_heat_mud_20261230/water.py from the already studied 19 November 2026 12 UTC archive. Never use a downloaded pickle. The two consumers require the local receipt hash in archive.json. The six controlled cases run without the archive.

```sh
D=tools/validation/new_hope_20261230
python "$D/stages.py"
python "$D/archive.py" "$CACHE"
python "$D/returns.py" "$CACHE"
```

The two actual terrain blocks use idealized exterior connectors for the controlled trials. All exterior nodes see a common imposed stage for each block. The initial dry case peaks 5 cm below the lowest bank. The overtopping case peaks 50 cm above it. The separate drawdown starts level 30 cm above the lowest bank. Reported depths are volume divided by whole cell area. The below-sill volume assumes a level surface without obstructions. It does not assert that every cell is connected.

[San Joaquin LAFCO, reclamation districts, section 6.3 and Exhibit 6-3](https://www.sjlafco.org/files/01ede9790/final-msr-county-reclamation-districts.pdf#page=101) describes the drainage network and pump stations. This supplies destinations but no timeseries to route a flood. Do not equate district pumps with nearby agricultural return nodes.

## Viewer

Build the changed viewer. Set GEOMETRY to the captured sf-bay-delta/delta.json pinned by the adjacent water_support_20261230 study. Set DAY to the private 2026-11-20.nodes.fdf from the 19 November reconstruction, WEB to a new scratch directory and SHELL_BIN to a local Chromium headless shell. The hash of DAY is in browser.json. Use Node with TypeScript stripping and Python with Playwright. The offline Chromium harness runs the actual WASM field reader and TypeScript selector. It does not compare full-page map screenshots.

```sh
wasm-pack build crates/fdmr-wasm --target web --out-dir ../../ui/src/compute/pkg
python "$D/fixture.py" "$WEB" "$GEOMETRY"
python "$D/view.py" "$WEB" "$DAY"
node --experimental-strip-types "$D/support.mjs" "$WEB"
cargo test -p fdmr-compute --lib current_pool_fields_exclude_junctions_and_require_real_support
```

The diagnostic EC field encodes the cell index to detect ordering errors. The old map comparison counts eligible centres rather than random particles. A one-centimetre threshold marks active stored water. It does not define flood hazards, measured shoreline or true subcell wet extent.

## Image coverage

Use Python with rasterio and pyproj. SAT_CACHE is a satellite scratch directory. SHORE_CACHE contains the captured monthly catalog responses used by the adjacent water_support_20261230 study. Keep scene IDs and raster hashes fixed for exact comparisons. Catalog searches can change.

```sh
python "$D/satellite.py" "$SAT_CACHE"
python "$D/satellite.py" "$SAT_CACHE" "$SHORE_CACHE"
```

Contains modified Copernicus Sentinel data 2025 and 2026. [Earth Search](https://earth-search.aws.element84.com/v1) supplies Sentinel-2 L2A assets under the [Copernicus Sentinel terms](https://cds.climate.copernicus.eu/licences/ec-sentinel). We used [scene classification labels](https://custom-scripts.sentinel-hub.com/custom-scripts/sentinel-2/scene-classification/) 4 and 5 for land and 6 for water. Other labels are missing evidence. A cell must have usable labels over at least half its pixels. Report majority and at least 90% water among usable pixels. Earlier seasonal dates are context only.
