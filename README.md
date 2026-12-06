# Fischer Delta Model Returns

Where water goes from Shasta Dam through the Delta and the Bay, out past the Golden Gate to the shelf break: now, over the last 14 days and over the next 14, shown as moving particles on a map. A free visualization, called **Sturgeon** on TripoFisch.

**Live site: [tripofisch.com/sturgeon](https://tripofisch.com/sturgeon/)** (the project's page; the interactive viewer launches from it). The Bay-Delta's map is at [tripofisch.com/sturgeon/bay-delta/](https://tripofisch.com/sturgeon/bay-delta/). The engine serves any geography: a second region, the Rhine-Meuse delta, runs at [tripofisch.com/sturgeon/rhine-meuse/](https://tripofisch.com/sturgeon/rhine-meuse/). Each region also has a page of how its forecasts did (`validation/`) and a model editor (`editor/`), linked from its map.

![How the data flows, from public data services through the model runner to a visitor's screen](docs/data-flow.svg)

## Start here

Read these in order:

1. [What this version actually models](docs/current-model.md): current defaults, research switches, particle mathematics, interface limits and what fourteen days does and does not mean. Reviewed 5 December 2026 against code and regional settings.
2. [How it works](docs/how-it-works.md): the data-flow diagram above in words, then diagrams of one cycle, the validation and where it runs, each box naming its code.
3. [Specification](docs/specification.md), section 4: the architecture and the seams between modules. The rest of the specification says what the app does and why.
4. [The maths](docs/maths.md), kind of water by kind, each with its sources and the tests that check it.
5. [Published flow-field format](docs/format.md): what the model runner writes and the viewer reads.

Then, as needed:

- [December software and documentation audit](docs/quality/release-audit-20261205.md): scope, exact-output performance gains, corrected interfaces and remaining limits.
- [Quality work and all open issues](docs/quality/open-issue-attack-plan.md): priorities, dependencies and the evidence each improvement must pass.
- [Elevation, structures and retained pollution](docs/quality/elevation-structure-program-20261206.md): the cross-region implementation order, current code gaps and acceptance tests for issues #254–#256, linked to existing storage and initialization work.
- [Passive elevation checks](docs/quality/passive-elevation-checks.md): executable datum, support, quality and signed-gradient checks; retained SWOT product/uncertainty metadata; actual cross-region diagnostics and explicit unavailable comparisons.
- [Public lab notebook](https://tripofisch.com/sturgeon/lab-notebook/): questions, methods, measurements and decisions, one page per study or audit, including failures and work in progress. [How to maintain it](docs/lab-notebook/README.md).
- [Compute experiments](runner/compute/README.md) and [GEFS weather collection](runner/compute/GEFS.md): resource limits, reproducible jobs and the archive-only weather gate.
- [Parameters](docs/parameters.md): every number the model is set with, where it is set, and its source.
- [References](docs/references.md): every source, in full, and where it is used.
- Validation, one report per region ([Bay-Delta](docs/validation/sf-bay-delta.md), [Rhine-Meuse](docs/validation/rhine-meuse.md), and [validation rivers](docs/validation/validation-rivers.md) with measured dye studies but no published map): every check against measurements, whether its data were held out, and its numbers in the standard measures, beside published skill.
- [The block contract](docs/contract.md) (draft): what crosses between the model's blocks, depth included, and how it is extended; its registry of quantities is `contract/quantities.toml`.
- [Run times](docs/run-times.md): what each part costs on the model runner.
- [Quality improvement results](docs/quality/quality-program.md): repaired rainfall and Bay currents, the matched forecast contest, river spill passage, and measured ensemble, initialization and radar experiments. Fourteen days of displayed output is not evidence of fourteen-day forecast skill.
- [Current quality experiments](docs/quality/operations-storage-initialization.md): continuous runoff budgets, explicit reservoir and irrigation accounting, Sacramento channel storage and consistent salinity initialization; measured gains, regressions and missing observations are reported together.
- [Near-Gate current diagnosis](tools/validation/bay_current_diagnosis/RESULTS.md): verified radar support, native-source and depth comparisons, plus [independent acoustic intake](tools/validation/gate_acoustic_currents/README.md). These diagnose remaining errors; they do not establish a new current correction or forecast gain.
- Designs not yet built: [the two-layer salt-wedge block](docs/design/salt-wedge.md) for the Nieuwe Waterweg, then Carquinez and Suisun (#179).
- [History](docs/history.md): the build plan of 24 November 2026, and notes on how each piece was built.
- Release notes: [1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.0.0) and the draft for [1.1](docs/release-1.1.md).
- [runner/README.md](runner/README.md): setting up and updating the model runner. [runner/dsm2/README.md](runner/dsm2/README.md): building DWR's DSM2 on Linux.

The remaining work is in the repository's issues, by milestone. Milestone 2.0 is release 1.1 (tag v1.1.0); what is left is in milestone 3.0.

## Layout

The code is built from separate modules with explicit seams (specification section 4.3). `seams.toml` lists what each module may depend on, and `tools/check_seams.py` enforces it.

| Folder | Module | Language |
| --- | --- | --- |
| `crates/fdmr-math` | Math library: pure calculation, nothing about any place | Rust |
| `crates/fdmr-format` | Published flow-field format: binary field files, reader and writer | Rust |
| `crates/fdmr-compute` | Compute engine: parcels and flow particles through rivers, networks and meshes | Rust |
| `crates/fdmr-wasm` | The compute engine compiled to WebAssembly, for the viewer's web worker | Rust |
| `crates/fdmr-py` | Python bindings to the math library and the format (`fdmr_py`) | Rust |
| `python/` | Model runner (`fdmr_runner`), model-kind plug-ins (`fdmr_plugins`), data adapters (`fdmr_adapters`), local data store (`fdmr_store`), geography helpers (`fdmr_geo`) | Python |
| `ui/src` | The viewer: the compute interface and format types (`compute-interface`), the engine's web worker (`compute`), and the display only (`ui`, with the validation page in `ui/review` and the model editor in `ui/editor`) | TypeScript, Svelte |
| `ui/validation`, `ui/editor` | The entry pages of each region's validation page and model editor | HTML |
| `ui/public` | The reading pages beside the map: assumptions, checks, references, the sturgeon forecast, experiments, nightly runs; the substance library's and the review page's data | HTML, JavaScript, JSON |
| `regions/` | Region packages: data only | TOML, JSON |
| `substances/` | The substance library, bank types and kinds of place, shared by every region (`tools/substances.py` checks it) | TOML |
| `text/` | On-screen words: data only | JSON |
| `runner/dsm2` | Builds DWR's DSM2 natively on Linux, with our two published GTM patches | Shell, Fortran |
| `runner/schedule` | The model runner's cycles (systemd timers): rivers and the Rhine-Meuse tidal network hourly; the Delta, the Bay and the coast every 6 hours; a nightly hindcast; the queue of what-ifs | Shell |
| `runner/web` | The viewer's web server (Caddy) on the model runner, behind tripofisch.com/sturgeon/, with the owner's what-ifs at `/runner/`; `deploy_app.sh` puts a new viewer build live | Caddyfile, shell |
| `tools/` | Documentation generators, the seam check, a development server, and validation studies (`tools/validation`) | Python |
| `contract/` | The block contract's registry of quantities ([docs/contract.md](docs/contract.md)) | TOML |
| `references.toml` | Every source, once, in full; cited in the code by its key (`ref:<key>`) | TOML |
| `seams.toml` | What each module may depend on | TOML |

## Local quickstart

With Python 3.11 or later, Rust (with the `wasm32-unknown-unknown` target and `wasm-pack`) and Node 20 or later:

```sh
python -m venv .venv && . .venv/bin/activate
pip install -e 'python[test]' ./crates/fdmr-py
cd python && python -m pytest -q && cd ..
wasm-pack build crates/fdmr-wasm --target web --release --out-dir ../../ui/src/compute/pkg
cd ui && npm ci && npm run build && cd ..
```

The viewer reads a published cycle from `data/<region>/current` beside it. To serve a build with the model runner's published files (or a copy of them): `python tools/dev_server.py ui/dist --mount data=/srv/fdmr-data/publish`. Fetching live data and running the models (DSM2 among them) needs the model runner's set-up, in `runner/README.md`.

## Checks

CI (`.github/workflows/ci.yml`) runs these on every push:

```sh
# Module seams and documents
python -I tools/check_seams.py
python -I tools/references.py --check   # every ref:<key> names a reference, every reference is cited, the lists are current
python tools/maths_doc.py --check       # docs/maths.md matches the register of maths
python tools/params_doc.py --check      # docs/parameters.md matches the code and regions
python -I tools/check_contract.py --check  # every block keeps the block contract; ui/public/blocks.json is current
python -I tools/substances.py --check   # the substance library: every number sourced; ui/public/substances.json is current
python -I tools/review_data.py --check  # the validation page's catalogue of checks, ui/public/validation.json
python tools/data_flow.py --check       # docs/data-flow.svg matches its drawing
python tools/validation_doc.py --check  # docs/validation/*.md match their checks' files (needs numpy)
find runner -name '*.sh' -exec shellcheck -S warning {} +

# Python
cd python && ruff check --select F,E9 . ../tools && python -m pytest -q -rs && cd ..
python tools/validation/rhine_dye/simulate.py --check      # the dye clouds on the engine (#127)
python tools/validation/maryland_dye/check_curves.py       # the Maryland dye curves as read (#31)
python tools/validation/maryland_dye/simulate.py --check   # and on the engine

# Rust
cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test --release

# Viewer
wasm-pack build crates/fdmr-wasm --target web --release --out-dir ../../ui/src/compute/pkg
cd ui && npx svelte-check --tsconfig ./tsconfig.json && npx vite build
```

## Licence

- **The software**, everything here including the two patches to DWR's DSM2 (`runner/dsm2/gtm-sediment.patch`, `gtm-speed.patch`): the GNU General Public License, version 3 or (at your option) any later version, in `LICENSE`. DSM2 itself is GPL too and runs as a separate program (specification 9.4).
- **The written content** (the documents and the site's text): Creative Commons Attribution 4.0 (CC BY 4.0).
- **Data** keep their own terms, credited where they are used: `docs/references.md` lists every source and its licence. The published model output is made from those data, so it carries their terms; no licence of ours loosens them.
