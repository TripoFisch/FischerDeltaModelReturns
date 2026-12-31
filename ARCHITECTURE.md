# Sturgeon architecture

Sturgeon publishes time-varying water fields. A visitor's browser turns those fields into a map and moves particles through them locally. One published cycle can therefore serve many independent playback clocks, releases and backtraces. A change to the underlying model goes through a separate, authenticated what-if job.

This guide describes the source in this checkout. See the [2.1.6 release notes](docs/release-2.1.6.md) for that checkpoint. Read [what the live model covers](docs/current-model.md), the [complete documentation](docs/README.md) and the [maintenance review](docs/quality/code-review-2.1.md). A change in this checkout reaches the public site only after deployment.

## Delta map and comparison archive

The public Bay–Delta map and editor read `current/versions/ours`. Each
full cycle computes both the DSM2 reference and Sturgeon. The latter
uses the gate rules and starts with the reference water, then solves
flow and transports conductivity on its own network. The publisher
samples both ends of each channel on UTC quarter hours. A missing
Sturgeon version does not authorize substituting the reference on the map.

The [version contract](docs/format.md#model-versions-172) keeps the
reference under `live` and the main solver under `live:ours` for
historical comparisons. A changed river boundary gets a distinct series.
Gauge matching respects documented channel ids near gates and the
existing spatial and ownership checks for both solvers.

### Water quality and the issue clock

The [Delta worker](python/fdmr_runner/delta.py) fixes the issue at the last complete UTC quarter hour for publication. It cuts off measured inputs before interpolation. A stand-alone historical replay can request an exact time. A timestamp cutoff alone cannot establish when an agency first delivered a reading. Keep original receipt times when [recovering CDEC gaps](python/fdmr_adapters/cdec.py). The [OpenET poller](python/fdmr_runner/openet_poll.py) reserves a request slot before fetching so the regional schedule can continue independently of a failed or delayed update.

The optional [water quality calculation](python/fdmr_plugins/dsm2/operated_quality.py) reads prepared inputs in `operated-quality.json` and transports heat and fine sediment with the Sturgeon water solution. The [publisher](python/fdmr_runner/solver_publish.py) lists available fields in `quality_fields`. The viewer checks this list for each run. A missing layer stays unavailable. The [file specification](docs/format.md) distinguishes private station samples from public channel means. Cycle assembly filters out the samples and their status, including for existing cached reach folders. Scoring uses channel means. The [input cutoff test](tools/validation/delta_issue_cutoff_20261230/plan.md) and [sediment comparisons](tools/validation/delta_holland_remap_20261230/README.md) describe the limits.

### Flooded areas and playback

The [network](crates/fdmr-compute/src/network/mod.rs) reads pool volumes at the playback clock. The [worker](ui/src/compute/worker.ts) transfers wet-cell support to the map. [Floodplain display](ui/src/compute-interface/floodplain.ts) uses stored volume and plan area separately from the permanent shoreline. Do not infer a connection from the map colour. [Particle routing](crates/fdmr-compute/src/network/routing.rs) needs covered volume intervals to infer transfers between pools. [Coverage checks](tools/validation/delta_gap_checks_20261230/README.md) exercise partial days, gaps and cache eviction.

### Reading forecast errors

The [tidal archive](python/fdmr_runner/tidal_scores.py) keeps gauge roles and matched observations. [Tidal history](python/fdmr_runner/tidal_history.py) adds dated cells to the issue-by-target calendar. Those cells are separate from river entries in the [forecast ledger](python/fdmr_runner/ledger.py). An issue date one day before a target date does not guarantee 24 hours of lead.

The [review calculations](ui/src/ui/review/data.ts) distinguish holding the last reading from the source estimate before corrections. The source can be internal or external. If only some readings have a comparison, the calendar can show the archived skill on that subset. Separate error bars require the same observations for both estimates. See the [pairing controls](tools/validation/forecast_pairing_20261230/README.md).

### Twice-daily publication and the 14-day comparison

In the [hosted configuration](runner/README.md#hosted-schedule), the compute worker prepares forecasts and scores. The publishing host owns the active release, the forecast receipts and the observation archive. A shared solver input, a station reading, the nominal issue, the actual publication and a scoring cutoff have distinct clocks. Retain all of them when available.

The [native watershed adapter](python/fdmr_runner/native/README.md) describes the existing field files as Sturgeon cells with independent time axes, layer interfaces and units. It preserves the numerical sources. The Bay and ocean can still carry externally calculated fields. An identical reconstruction is a migration check. A claim of better tides, salt or currents requires a separate experiment against measurements.

The regional scorecard compares [forecasts with observations](tools/validation/forecast_evidence_20261231/README.md). Inside the Delta the [paired score](tools/validation/delta_halfday_20261231/README.md) compares Sturgeon and the DSM2 reference on the same measurement times. Only the Delta belongs to that comparison. In the daily viewer, the reference archive also holds shared results from rivers, the Bay and the coast. The [publication lookup](tools/validation/delta_issue_editions_20261231/README.md) identifies each tested release from its own receipt. A reader may see a newer version in the viewer.

## Follow a forecast

```mermaid
flowchart TD
    region["Region, environment and reach files"] --> plan["Schedule and cycle planner"]
    sources["Gauges, surveys and forecast providers"] --> adapters["Python adapters"]
    adapters --> store["Observation store and cached forcing"]
    store --> drivers["Reach drivers, plug-ins and Rust via PyO3"]
    plan --> drivers
    drivers --> publish["Route rivers, assemble fields and check joins"]
    publish --> current["Versioned cycle and current pointer"]
    current --> worker["Browser worker and Rust via WebAssembly"]
    current --> verify["Forecast ledger and verification"]
    worker --> map["Svelte, MapLibre and canvas"]
    verify --> scores["Regional forecast review"]
    edits["Authorised model edit"] --> copy["Job with a region copy"]
    copy --> separate["Separate what-if publication"]
    separate --> worker
```

1. **Select the domain.** Each [region](docs/regions/README.md) has a `region.toml` for reaches, connections, sources and schedule, an `environment.toml` for its physical setting, and files for the selected solvers. Keep site names, station IDs, timezone, map extent and datum here. An absent optional data set and a measured zero have different meanings.
2. **Plan the work.** [schedule.py](python/fdmr_runner/schedule.py) validates calendars and produces timers. [cycle.sh](runner/schedule/cycle.sh) takes the shared cycle lock. [cycle.py](python/fdmr_runner/cycle.py) and [drivers.py](python/fdmr_runner/drivers.py) turn configured kinds and dependencies into a plan. The planner indexes successors once, releases a dependent only after its prerequisites finish and preserves the existing priority and configuration order on ties. Use `python -m fdmr_runner.cycle hourly regions/columbia --plan` to inspect it without collecting data.
3. **Collect inputs.** [fetch.py](python/fdmr_runner/fetch.py) dispatches provider requests. [Adapters](python/fdmr_adapters) translate provider records, [geospatial helpers](python/fdmr_geo) handle geometry and the [store](python/fdmr_store) holds observations. Keep units, time support, missingness, vertical datum and provenance explicit when joining records. Display time follows the region. Check the cycle clock before comparing observations.
4. **Compute each reach.** [Plug-ins](python/fdmr_plugins) handle model-specific inputs and calculations. The [Python bindings](crates/fdmr-py) expose shared Rust methods. A bay with a coastal join must pass [grid preflight](python/fdmr_runner/coastal_grid.py) before fetching. Its source and window must match the recorded cache. The coast driver owns cache creation.
5. **Publish a coherent view.** [publish.py](python/fdmr_runner/publish.py) routes rivers inline, joins available outputs, records assumptions and failures and assembles the [file format](docs/format.md). A region can report degraded coverage. Check individual reach availability as well as overall status. A failed replacement must leave the previous usable cycle available. Readers should follow the manifest and its named files from the same version.
6. **Play, trace and verify.** The [browser](ui/README.md) consumes a cycle. The [ledger](python/fdmr_runner/ledger.py) evaluates issued forecasts against subsequent readings. Regions with `tidal_scores.toml` also run [tidal verification](python/fdmr_runner/tidal_scores.py) after publication. It saves the public channel fields before rotation and compares them with later gauges. The separate regional SQLite archive under `store/` retains issues for the 30-day scoring window plus 14 days of forecast lead. The daily calendar shows up to two days of lead. Longer verification uses the archived predictions at the leads actually available. A missing radar response leaves prior readings intact. Shared [baselines](python/fdmr_runner/baselines.py) keep live comparisons and archived comparisons consistent. The [field scorecard](tools/validation/scorecard_20261225/eighteenth/README.md) records separate experiments with their own acceptance rules. A fast display or a successful cycle alone says nothing about field accuracy.

## Boundaries that matter

[seams.toml](seams.toml) declares the allowed project dependencies for **18 modules**. [check_seams.py](tools/check_seams.py) checks the graph and place and provider restrictions. Read the file before adding an import. Tests, generated assets, CLI entry points, notebook evidence and deployment scripts have different scopes. Static checks cannot follow arbitrary runtime dispatch or prove that two models agree about a physical quantity.

| Owner | Responsibility | Contract across the boundary |
| --- | --- | --- |
| [math](crates/fdmr-math) and [format](crates/fdmr-format) | Numerical kernels and file structures | Units, layout, boundary behaviour and [math tests](docs/maths.md) |
| [compute](crates/fdmr-compute) | Sampling, time series, transport and particle motion | Shared by PyO3 and [Wasm](crates/fdmr-wasm). Neither display geometry nor a region name belongs in the kernels. |
| [Runner](python/fdmr_runner) | Acquisition, planning, orchestration, publication and validation | Plug-ins can depend on bindings, geography and storage. A plug-in calling the runner back would recreate a cycle. |
| [Worker interface](ui/src/compute-interface) | Worker construction and typed requests and replies | Both the [worker](ui/src/compute) and [UI](ui/src/ui) depend on the interface. Transfer each backing buffer once. |
| [Text](text), [substances](substances) and [regions](regions) | Display strings, sourced physical properties and regional inputs | Data only. Review generated copies and the [block contract](docs/contract.md) when changing inputs. |
| [Schedule](runner/schedule) and [compute operations](runner/compute) | Live cycles and isolated experiments | Separate locks, limits and outputs. Experimental results require explicit review before promotion. |

### Water crossing an interface

- [River handoffs](python/fdmr_runner/river_handoffs.py) order the routed river graph upstream first. Edits select **all** affected downstream branches. Split changes use the two measured shares and assign the remainder to the second branch so the signed changes sum to the input. Reject inconsistent or incomplete splits. A routed river cycle is an error. Tidal networks can reverse or loop. Each individual channel walk must be simple at stored precision. A [route correction](tools/validation/scorecard_20261225/twentieth/README.md) can change the walk without changing the solver distance. Only validated changes also update hydraulic length and section positions.
- An upstream tributary already included in a receiving gauge must never be added twice. Below the last gauge, use its complete routed mouth flow on the common clock. Validate the join against a usable receiving sample. See [handoff tests](python/tests/test_river_handoffs.py).
- Mesh edges, mapped shoreline, network cross sections and a hydraulic connection carry different information. [Exchange geometry](python/fdmr_runner/exchange.py) supplies the shared mouth orientation. [Join tests](python/tests/test_nearshore_join.py) cover the paired meshes. Never infer a tracer transfer merely because two painted polygons touch.
- Preserve the distinction between ambient markers, which can be masked for display, and tracked pollutant mass, whose losses, exits and unsupported connections must remain observable. A stationary particle can indicate slack water, missing support or a stalled playback clock. Inspect the sampled velocity and model time first.

## What runs where

| Path or process | Owner and lifecycle |
| --- | --- |
| `/sturgeon/<slug>/` | The [website edge](https://github.com/TripoFisch/tripofischwebpage/blob/main/deploy/web-edge.Caddyfile) forwards regional routes to the [viewer server](runner/web/Caddyfile). The Bay slug is `bay-delta` and its data ID is `sf-bay-delta`. The landing page belongs to the website repository. |
| Relative `data/` and `basemap/` | `/srv/fdmr-data/publish` and `/srv/fdmr-data/basemap`. Revalidate changing data. Serve PMTiles by range. An app rollback and a forecast rollback have separate lifecycles. |
| App HTML and hashed assets | `/srv/fdmr-data/app/current`. Build the Wasm bindings before Vite. Release HTML, worker, Wasm, JS and styles together. Keep the previous working bundle for rollback. |
| Relative `runner/` | [What-if service](python/fdmr_runner/whatif.py) on loopback. A queued specification runs against a copy and publishes beneath `data/<region>/whatif/`. Routine map playback and tracing need no runner writes. |
| [Research compute](runner/compute/README.md) | The [CLI](python/fdmr_runner/compute.py) and [remote client](python/fdmr_runner/compute_remote.py) use a common [archive contract](python/fdmr_runner/compute_archive.py). Job dispatch, river operations and budget accounting have separate owners. Validate bundle provenance and limits before consuming results. |
| [Lab notebook](docs/lab-notebook/README.md) | Generated pages and hash-addressed evidence are published independently. Preserve archived trials, including rejected ones. |

Use the [runner runbook](runner/README.md) for installation, release checks and recovery. Observe the deployment guard in [require_main.py](runner/require_main.py). Keep the runner's data, previous release, manifests and experiment evidence outside routine build cleanup.

## Extending the system

| Change | Start here | Demonstrate before shipping |
| --- | --- | --- |
| Region or reach | [Regional inventory](docs/regions/README.md), [current model](docs/current-model.md), [drivers](python/fdmr_runner/drivers.py) | Validate schedules and each plan, review bank alignment, joins, support and both flow directions. Add the website route for a new public region. |
| Provider or physical process | [Adapters](python/fdmr_adapters), [plug-ins](python/fdmr_plugins), [maths](docs/maths.md), [parameters](docs/parameters.md) | Test missing inputs, units, conservation and numerical limits. Compare held-out observations on the same clock. A performance change needs output comparisons. |
| File or message field | [Format](docs/format.md), [bindings](crates/fdmr-py), [messages](ui/src/compute-interface/messages.ts) | Check writer and both readers, version compatibility, empty and aliased arrays, transfer ownership and errors. |
| Display layer | [Browser guide](ui/README.md) | Exercise playback, pause, day boundaries, zoom, map alignment, error recovery and cancellation in a built browser. |

For local commands and generated documentation see the [developer guide](docs/README.md). The [review report](docs/quality/code-review-2.1.md) records what was measured and which gaps remain.
