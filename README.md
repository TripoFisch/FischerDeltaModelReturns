# Fischer Delta Model Returns

Where water goes from Shasta Dam through the Delta and the Bay, out past the Golden Gate to the shelf break: now, over the last 14 days and over the next 14, shown as moving particles on a map. A free visualization, called **Sturgeon** on TripoFisch.

**Live site: [tripofisch.com/sturgeon](https://tripofisch.com/sturgeon/)** (the project's page; the interactive viewer launches from it). Three live watersheds run on the same engine today: the San Francisco Bay-Delta at [tripofisch.com/sturgeon/bay-delta/](https://tripofisch.com/sturgeon/bay-delta/), the Netherlands' Rhine-Meuse delta at [tripofisch.com/sturgeon/rhine-meuse/](https://tripofisch.com/sturgeon/rhine-meuse/), and the Pacific Northwest's Columbia River estuary at [tripofisch.com/sturgeon/columbia/](https://tripofisch.com/sturgeon/columbia/). Each region has its own forecast scorecard (`validation/`) and browser model editor (`editor/`), linked from its map, alongside plain-English [Release Notes & the 14-Day Bakeoff Report](https://tripofisch.com/sturgeon/release-notes/) and the [Official Lab Notebook](https://tripofisch.com/sturgeon/lab-notebook/).

![How the data flows, from public data services through the model runner to a visitor's screen](docs/data-flow.svg)

## Release 1.5.0 & What the 14-Day Multi-Climate All-Regions Bakeoff Showed

Tagged release **[`v1.5.0`](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.5.0)** ([`docs/release-1.5.md`](docs/release-1.5.md)) rolls up 52 Official Lab Notebook studies (`E1` + `C1–C92`, preserving immutable **[`v1.3.0`](docs/release-1.3.md)** at `99634e0f` and **[`v1.4.0`](docs/release-1.4.md)** at `74ef00c2`) and ties SHA-256-locked Rust/Python physics and expanded **34-channel Columbia** & **47-channel Netherlands** open-data networks directly to the 14-day all-shipping-regions reality and competing-models bakeoff (`2026-11-23` to `2026-12-08 UTC`, [`C92`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v150-last14days-all-regions-bakeoff-and-networks-c92-20261209.html)) plus 11 multi-year drought, snowmelt, freshet, king-tide storm, and summer heatwave holdouts across `sf-bay-delta`, `columbia`, and `rhine-meuse`:

- **Major `v1.5.0` accuracy, physics & map advances over incumbent `v1.4.0`, `v1.3.0`, and agency models (`C83–C92`):**
  - *5-station Bay-Delta salinity (`-21.3%` vs. `v1.4.0`, `-31.4%` vs. 1D) & coupled `Minmod` TVD tidal excursion (`C84, C88, C90`):* proving Carquinez form drag is unnecessary once `Block::layer_aperture_above` and signed per-layer Golden Gate fluxes are active (`C84`) + driving `TransientBranchedSalinity1D` with 2nd-order Sweby `Minmod` TVD flux limiting (`tvd_minmod=True`) from absorbed `SaintVenant` tidal flows (`C88`) cut 14-day **5-station Bay-Delta salinity RMSE to `2,249.2 uS/cm` (vs. `2,856.5` in `v1.4.0`, `3,280.1` in 1D, and `8,871.1` in `v1.3.0`**; Benicia upper **`5,983.5 uS/cm`**, lower **`7,280.1 uS/cm`**; Rio Vista flow **`r = 0.883`**; Port Chicago stage **`0.208 m`**), cut **5-climate 4-station inland RMSE to `1,295.5 uS/cm` (`-18.4%`)**, beat 1D on the **Feb 2024 flood by `-34.2%` (`1,401.6 vs. 2,131.5 uS/cm`)**, rescued **Jun 2023 snowmelt to `2,281.6 uS/cm` (`-37.4%`)** via cross-estuary wind entrainment (`m_wind = 0.35`, `C90`), and bounded Mallard `M2` tidal phase within `-48..-56 deg` across all 5 climates.
  - *34-channel Columbia River overhaul — beating live 3D NOAA `SSCOFS` at all `4/4` tide gauges (`C92`):* unfolding the St Helens–Lewis mainstem reversal, confining 195-point NHD Multnomah Channel strictly to its `-1.0..-13.6 m` CUDEM thalweg past Scappoose (`+193.8 m3/s` true northward flow, `150–475 m` width), splitting the lower estuary around Grays Bay/Oneida and Puget Island (Cathlamet vs. Clifton), and adding 11 explicit tributaries with zero Columbia-fitted parameters (`manning = 0.026`) **beat live 3D NOAA `SSCOFS` at all 4/4 gauges simultaneously** (**Astoria `0.133 vs. 0.139 m`**, **Skamokawa `0.150 vs. 0.152 m`**, **Kalama `0.120 vs. 0.135 m`**, **St Helens `0.116 vs. 0.150 m`**, `-22.0%`) and cut held-out **Port Westward USGS tidal discharge RMSE by `-87.4%` (`18,106 -> 2,274 m3/s`, `r = 0.929`**, Portland `r = 0.906`, Vancouver `r = 0.879`).
  - *CUDEM-depth Columbia `#301` dam-tailwater thermal routing (`C85A`), live Freeport storm mud (`C85B`) & bar waves (`#298, C87C`):* routing live Bonneville/Dodson (`USGS 453630122021400`) + Willamette tailwater heat on surveyed CUDEM hydraulic depth (`11.4 m`) + cloud cover solved the Aug 2023 heatwave warm bias (**`1.118 -> 0.236 °C`, `-78.9%` vs. `v1.4.0`**), hit **`0.254 °C` in Nov 2026 (`-83.0%` vs. air-only)**, and hit **`0.251 / 0.212 °C`** on untouched Jun–Jul & Sep 2023 `20 °C` salmonid threshold crossings. Live Freeport (`11447650`) storm turbidity cut Feb 2024 Mallard upper RMSE **`-54.1%` (`30.79 -> 14.12 NTU`)**. Central-Bay South-Bay funnel tides beat live 3D `SFBOFS` at Richmond by **`-37.7%` (`0.0362 vs. 0.0581 m`)**, while `U = 0` bar-wave shoaling + depth-qualified `> 80 m` buoy cascade (`46050`) scored **`0.3426 m` on SF Bar (`-77.5%` vs. `v1.3.0`)** and **`0.4552 m` on Columbia Bar** (`0.596 vs. 0.828 m` on Jan 2024 storm).
  - *Rhine-Meuse top-interface wind entrainment (`412.0 mg/L`, `-26.0%` vs. 1D SOBEK) & 47-channel Netherlands canal/lake network (`C86, C89, C92`):* `Block::set_top_wind_entrainment(0.55)` (`ref:wu1982wind`) cut 14-day 5-station median Rotterdam chloride RMSE from `523.5 mg/L` (`v1.4.0`), `556.5 mg/L` (1D SOBEK), and `626.5 mg/L` (`v1.3.0`) down to **`412.0 mg/L` (`-21.3%` vs. `v1.4.0`, `-26.0%` vs. 1D)**, cut windy-day RMSE to **`265.5 mg/L`**, lifted Willmott skill to **`0.657`** in **`91.9 s` (`~15x` faster than `v1.3.0`)**, and cut 5-climate average RMSE `-13.1%` (`870.6 mg/L`). Expanding the live Dutch 1D network from `29` to **`47` channels** (Ketelmeer -> IJsselmeer -> Markermeer -> Oranjesluizen, Randmeren, Amsterdam-Rijnkanaal, Lekkanaal, Noordzeekanaal -> IJmuiden, and Gouwe/Oude Rijn -> Katwijk) held core 10-station tide RMSE identical at **`0.047 m` (`0.000` delta)** while capturing Oranjesluizen chloride (`183.4 mg/L` RMSE).
  - *Floodplains vs. blind AI, winter ice roofs, mudflats & `BioSideCar` seam (`0 problems`):* mapped hillside/floodplain profiles beat blind AI by **`-34.0%`** on extreme Sacramento floods (`C39`) and cut Jan 2024 Willamette flood RMSE by **`-39.2%`** (`C78`); winter ice roofs + Beltaos's `Fr < 0.285` gate cut freeze-up stage RMSE by **`-79.5%` to `-82.0%`** (`C21, C32`); and 100% of bivalve filtration/depuration (`8.23–10.93 d`), seasonal/lunar clocks, post-scour hysteresis, and `280x` anoxic marsh `MeHg` alerts remain strictly isolated in `BioSideCar` (`check_seams.py = 0 problems`).

## Start here

Read these in order:

1. [What this version actually models](docs/current-model.md): current live defaults, selectable/opt-in physics blocks, particle mathematics, interface limits, what the `v1.5.0`, `v1.4.0` & `v1.3.0` 14-day multi-climate bakeoffs showed, and what fourteen days does and does not mean. Reviewed 9 December 2026 against code and regional settings.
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
- Multi-layer salt-wedge design and implementation: [the salt-wedge block design](docs/design/salt-wedge.md), now implemented in `crates/fdmr-math/src/layered.rs` and `python/fdmr_plugins/layered.py` with `PortSplitMinmod`, `Block::layer_aperture_above` smooth sill-step overflow, `Ri_g` vertical water/salt/momentum braking, throat-gated symmetric map bend/squeeze drag (`set_form_drag_max_width`), zero-allocation `LayeredScratch`, `SafeguardedAndersonCoupled`, per-layer signed ocean boundaries, and constancy-preserving harbour/mudflat side-pockets (#179, #282, #293, #299; opt-in behind live 1D/DSM2 operational defaults).
- [History](docs/history.md): the build plan of 24 November 2026, and notes on how each piece was built.
- Release notes: [1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.0.0), [1.1](docs/release-1.1.md) ([tag v1.1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.1.0)), [1.2](docs/release-1.2.md) ([tag v1.2.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.2.0)), [1.3 — Initial 14-Day Bakeoff](docs/release-1.3.md) ([tag v1.3.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.3.0)), [1.4 — Kernel Repairs & Multi-Climate Bakeoff](docs/release-1.4.md) ([tag v1.4.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.4.0)), **[1.5 — Wave-2 Physics, 34-Ch Columbia & 47-Ch Netherlands Overhaul & 14-Day Bakeoff](docs/release-1.5.md)** ([tag v1.5.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.5.0), [public release notes](https://tripofisch.com/sturgeon/release-notes/)), and [ongoing post-release notes](docs/release-next.md).
- [runner/README.md](runner/README.md): setting up and updating the model runner. [runner/dsm2/README.md](runner/dsm2/README.md): building DWR's DSM2 on Linux.

The remaining work is in the repository's issues, including operational dam-tailwater thermal ingestion (#301) and milestone 3.0.

## Layout

The code is built from separate modules with explicit seams (specification section 4.3). `seams.toml` lists what each module may depend on, and `tools/check_seams.py` enforces it.

| Folder | Module | Language |
| --- | --- | --- |
| `crates/fdmr-math` | Math library: pure calculation, nothing about any place or species (`BioSideCar` isolated in `biology.rs`) | Rust |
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
| `runner/schedule` | The model runner's cycles (systemd timers): rivers and the Rhine-Meuse and Columbia tidal networks hourly; the Delta, the Bay and the coast every 6 hours; a nightly hindcast; the queue of what-ifs | Shell |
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
