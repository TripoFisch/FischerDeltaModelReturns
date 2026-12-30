# Working on the Sturgeon viewer

Use the [architecture guide](../ARCHITECTURE.md) for the whole data path and the [format reference](../docs/format.md) for published fields. The viewer is a static build with four entry pages. [Vite](vite.config.ts) builds the map, `validation/`, `editor/` and `help/` with relative URLs. The [public directory](public) also contains reading pages and generated catalogues. The separate website repository owns the landing page and regional route prefixes.

## Build and exercise locally

Run from the repository root with stable Rust, wasm-pack, a current Node 22 release or Node 24, and Python 3.11 or later. Rebuild Wasm after changing any of its Rust dependencies. Use the lockfile for JS dependencies.

```sh
rustup target add wasm32-unknown-unknown
wasm-pack build crates/fdmr-wasm --target web --release --out-dir ../../ui/src/compute/pkg
(cd ui && npm ci && npm run check && npm test && npm run build)
python tools/dev_server.py ui/dist --bind 127.0.0.1 --mount data=/srv/fdmr-data/publish --mount basemap=/srv/fdmr-data/basemap
```

Replace the two mounted paths with your local data copies. The server needs `data/<region>/current/` pointing to a complete publication. Open its printed URL with `?region=columbia`. Use the [region list](../docs/regions/README.md) for other IDs. A Vite build on its own contains neither a forecast nor the basemap tiles.

## Regional pages and privacy

[The regional page builder](discovery.mjs) writes `dist/regional/<slug>/` for each public region. The site's proxy serves those HTML pages and the Markdown guide at `/sturgeon/<slug>/index.md`. Scripts, data and tiles still resolve from the shared viewer. The Bay uses the slug `bay-delta` and the model ID `sf-bay-delta`. The map uses the page's region when the query omits it.

Each guide links to the region's scorecard, configuration and sources. The guide and the site's search index omit unsupported fish and bloom forecasts. Keep the site's route list in sync when adding a region. [Discovery tests](tests/discovery.test.js) exercise the pages against the registered regions and their installed features.

Regional pages use the site's first-party Umami and engaged-time scripts. The tracker accepts only `tripofisch.com`, honors Do Not Track and drops the query and fragment before counting page views. Panning the map therefore leaves the visit on the same page. Check the [privacy and opt-out page](https://tripofisch.com/privacy/) when changing the integration. The generic viewer used in local previews carries neither script.

## From a click to a frame

1. [App.svelte](src/ui/App.svelte) coordinates the map, clock, selected field and interaction mode. [timeline.ts](src/ui/timeline.ts) and [navigation.ts](src/ui/navigation.ts) hold reusable behaviour. Put interface text in [en.json](../text/en.json).
2. [connect.ts](src/compute-interface/connect.ts) creates the worker. [messages.ts](src/compute-interface/messages.ts) defines its requests and replies. [format.ts](src/compute-interface/format.ts) describes data on disk. Changes to these interfaces affect different consumers.
3. [worker.ts](src/compute/worker.ts) loads fields by day, drives the [Wasm bridge](../crates/fdmr-wasm) and returns frames. [days.ts](src/compute/days.ts) handles day selection. Free temporary Wasm objects even on a failed request. Keep the persistent playback engine alive across a trace.
4. [frameTransfers.ts](src/compute/frameTransfers.ts) collects transferable buffers. Speed may also be the selected value, so two typed arrays can share one buffer. Transfer it once. The sender loses access after the transfer. Test both an aliased frame and one with independent fields.
5. [map.ts](src/ui/map.ts) projects water and tracer positions. [layers.ts](src/ui/layers.ts) maps field values and confidence to colours. [particleCanvas.ts](src/ui/particleCanvas.ts) draws markers. Check the GeoJSON path too. A change to ambient support or width must leave tracer locations and mass accounting intact.
6. The [review](src/ui/review), [editor](src/ui/editor) and [help](src/ui/help) entry points share public data and text. Previewing a model edit locally is separate from sending an authenticated job to the runner.

## Regional scorecards

[Review.svelte](src/ui/review/Review.svelte) serves `validation/?region=columbia` and the other region IDs. [Scorecard.svelte](src/ui/review/Scorecard.svelte) combines the release summary with regional checks. The viewer uses its package version to load `/sturgeon/scorecards/2.1.6.json` for this release. The website builds the file from `site/sturgeon-results.mjs`. Earlier 2.1.5, 2.1.4, 2.1.3, 2.1.2 and 2.1.1 cards, including dated revisions, remain available to older viewers. A missing release file still allows local checks to load.

- `current/index.json` contains station checks for a recent replay. Review the boundary list in [scorecard.ts](src/ui/review/scorecard.ts) when changing regional inputs. Count each gauge once and exclude water levels used to drive the model from the accuracy summary.
- `validation/forecasts.json` records daily scores. Use archived live forecasts with observations for the next-day summary. For strict advance notice, check publication receipts in the separate matched contest. The calendar-day table includes older runs without receipts. Keep modelled rainfall runoff, historical replays and trial runs out of that summary. A missing match has no score. Expand the daily detail to inspect other lead times and versions where available.

## Browser checks

[check_viewer.py](../tools/check_viewer.py) runs the built viewer in a fresh desktop context for each public region. Install Python Playwright in a development environment and use a locally installed Chrome or Edge. With the local server running, use the following from the repository root.

```sh
python -m pip install playwright
python tools/check_viewer.py --channel chrome --out /tmp/sturgeon-chrome
python tools/check_viewer.py --channel msedge --out /tmp/sturgeon-edge
```

Add `--public-data` to read the public regional data and basemaps with the local build, or `--region columbia` to check one region. No runner credentials are needed. This is an opt-in browser test. It verifies local Wasm loading, a moving clock, changing particle pixels, trace cancellation and a complete 4,000-parcel trace in New York and Columbia. It records screenshots and JSON, including any displayed geometry or connection warnings. These warnings need manual interpretation. The coverage threshold assumes the supplied desktop views. Review it if changing their extents or marker sizes.

### Manual checks

- Use a production build in a desktop browser. Confirm the region, current cycle, clock and visible water, then play and pause. Inspect the console and failed requests, including the worker, Wasm and day files. Check a day boundary in both directions and test changing regions.
- Compare river mouths, islands and coastlines against the basemap at several zooms. Look at speed and a scalar field, flood and ordinary water, and momentary and tidal-average flow. Compare neighbouring particle displacements against the signed field at the same clock time before interpreting a direction change as an error.
- In **Display → Water**, choose **Where did this come from?** Playback pauses. Try a point without supported water, cancel, try supported water and wait for the trace. Inspect the reported share total and exits. Close it and resume playback. A backtrace is conditional on the published flow history.
- Exercise **Add pollutant**, time scrubbing, the validation view, editor and help. Use disposable local data for any write tests. A successful rendering check is separate from physical verification.

## Performance comparisons

From `ui/`, save `map.ts`, `layers.ts` and `reach.ts` from the same baseline revision. Run the [deterministic benchmark](tests/benchmark-viewer.mjs) with an optional network geometry file from a published cycle.

```sh
base=$(mktemp -d)
for file in map.ts layers.ts reach.ts
do
  git show "v2.1.0:ui/src/ui/$file" > "$base/$file"
done
node tests/benchmark-viewer.mjs --baseline-dir "$base" --output "$base/results.json"
```

Add `--geometry /path/to/tidal.json` for a real network. Check output equality first. These timings cover drawing data preparation. Use a browser profile to measure frame rate, map tiles, startup and worker stalls. See the [recorded measurements](../docs/quality/code-review-2.1.md).
- `validation/tidal-forecasts.json` reports flow or level comparisons for regions configured with `tidal_scores.toml`. A matching publication receipt or the first sighting of the live public cycle sets the earliest eligible time. Each target must follow that time and the network’s own clock. Measurements match by exact UTC timestamp. Forecasts of a one-hour change need two future readings. Within a lead range, count only the newest eligible prediction for each gauge and target. Next day means a completed UTC calendar day following publication. It can overlap a lead range. Version details split those same pairs by release, code, region and calibration. Avoid ranking versions on different dates.
- [Station descriptions](src/ui/review/stations.json) identify the measured boundaries and forecast context. Keep their region keys aligned with the runner configurations. Boundary checks and distant gauges do not validate the interior. [Recovered forecast diagnostics](../tools/validation/scorecard_20261225/twentieth/README.md) appear separately.

## Delta solver and scorecards

The public Bay–Delta map opens only the Sturgeon branch in
`current/versions/ours`. It ignores old browser choices and rejects a
missing or incorrect solver identity. The Delta editor uses the same
geometry. The map omits reference-only scenarios, temperature and sediment.
The solver uses DWR inputs and gate rules, starts from DSM2 water and
warms its conductivity transport on the reference run. Stage now comes
from the solver endpoints at each quarter hour. NOAA still provides
currents in the Bay and offshore. Keep DSM2 as the separate reference
for paired tests. See [model versions](../docs/format.md#model-versions-172).

For this region use `live:ours` for the primary daily series. The dated
report uses identical observations for head-to-head comparisons. Historical
replays and short samples are labelled separately. No result is implied
for stations without a supported pair. The Puget Sound three-hour outlook
appears only on that region’s page while valid predictions remain.
