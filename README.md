# Fischer Delta Model Returns

Where water goes from Shasta Dam through the Delta and the Bay, out past the Golden Gate to the shelf break: now, over the last 14 days and over the next 14, shown as moving particles on a map. A free visualization, called **Sturgeon** on TripoFisch.

**Live site: [tripofisch.com/sturgeon](https://tripofisch.com/sturgeon/)** (the project's page; the interactive viewer launches from it). Four live watersheds run on the same engine today: the San Francisco Bay-Delta at [tripofisch.com/sturgeon/bay-delta/](https://tripofisch.com/sturgeon/bay-delta/), the Netherlands' Rhine-Meuse & IJsselmeer delta at [tripofisch.com/sturgeon/rhine-meuse/](https://tripofisch.com/sturgeon/rhine-meuse/), the Pacific Northwest's Columbia River estuary at [tripofisch.com/sturgeon/columbia/](https://tripofisch.com/sturgeon/columbia/), and **New York-New Jersey Harbor (opening at the Brooklyn Bridge)** at [tripofisch.com/sturgeon/ny-harbor/](https://tripofisch.com/sturgeon/ny-harbor/). Each region has its own forecast scorecard (`validation/`) and browser model editor (`editor/`), linked from its map, alongside plain-English [Release Notes & the 14-Day Bakeoff Report](https://tripofisch.com/sturgeon/release-notes/) and the [Official Lab Notebook](https://tripofisch.com/sturgeon/lab-notebook/).

![How the data flows, from public data services through the model runner to a visitor's screen](docs/data-flow.svg)

## Release 1.6.1 & What the Four-Region 14-Day Reality, Severe-Weather & Targeted Verification Suite Showed

Tagged release **[`v1.6.1`](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.6.1)** ([`docs/release-1.6.1.md`](docs/release-1.6.1.md), building directly atop immutable **[`v1.6.0`](docs/release-1.6.md)** at `9fa11148`) adds **5 targeted discriminating verification studies (`C99A–C99E`, Lab Notebook Entry `#57`; 57 Official Lab Notebook studies across `E1` + `C1–C99`)** and the 3-arm **Aug 2018 Suisun Marsh Montezuma Slough gate replay** on [tripofisch.com/sturgeon/experiments/suisun-marsh/](https://tripofisch.com/sturgeon/experiments/suisun-marsh/), atop `v1.6.0`'s **Live Region `#4 · New York Harbor`** (`31` braided channels + `4` pools, opening at the Brooklyn Bridge), machine-checked single-counted watershed & lake/marsh accounting (`0.0 km²` double-counting across all 4 regions), **`62`-channel + `11`-pool + `10`-gate Netherlands**, and **`55`-channel + `4`-pool + `2`-culvert Lower Columbia** — while preserving immutable **[`v1.3.0`](docs/release-1.3.md)** (`99634e0f`), **[`v1.4.0`](docs/release-1.4.md)** (`74ef00c2`), **[`v1.5.0`](docs/release-1.5.md)** (`e7f9698e`), and **[`v1.6.0`](docs/release-1.6.md)** (`9fa11148`):

- **Headline `v1.6.0`–`v1.6.1` 4-region advances (`C93–C99`):**
  - *Live Region `#4 · New York Harbor` (`-60.6%` to `-63.3%` vs. NOAA Harmonics, `r = 0.945` Kill Van Kull ADCP & Hurricane Sandy outer-Bight vs. interior attribution, `C94A, C96D, C98, C99C`):* solving 31 braided channels & 4 single-counted pools from Sandy Hook, Raritan Bay, Rockaway Inlet/Jamaica Bay, Newark Bay, Kill Van Kull, Arthur Kill, East & Harlem Rivers to Troy Federal Dam (plus the non-tidal Passaic River) in `1.95 s` cut 14-day held-out **The Battery (`8518750`) tide RMSE to `0.0922 m` centered / `0.1106 m` total (`-60.6%` / `-63.3%` vs. NOAA Harmonics `0.2340 / 0.3016 m`; Apr 2026 holdout `0.1232 m`)**, tracked 3,476 Kill Van Kull (`n06010`) ADCP readings at **`r = 0.9451`**, verified opposite 6-hour Brooklyn Bridge particle trajectories, and during **Hurricane Sandy** nailed Kings Point's `02:06 UTC` crest (`0.0 min`, `r = 0.989`) while proving on a unified 6-min UTC clock (`C99C`) that `C⁰`-continuous post-`23:36 UTC` NY Bight Apex continuation closes the shared `~47 cm` Battery/Bergen Point crest deficit (`-0.32 -> +0.17 m`) whereas the `+30.0 min` Bergen–Battery lag is invariant to outer-Bight forcing (isolating simultaneity to interior Arthur Kill / Newark Bay wind stress).
  - *62-channel + 11-pool + 10-gate Netherlands lakes, fresh 14-day Rotterdam chloride & 3,450-point ship CTD upper-interface sweep (`C95B, C95C, C98, C99B, C99E`):* combining single-counted `1,100 km²` IJsselmeer, `700 km²` Markermeer, and `17 km²` RWS Zwarte Meer pools with `Stevinsluizen` + `Lorentzsluizen` target-level sluices cut **Kampen stage RMSE by `-83.3%` (`0.408 -> 0.068 m`)** in the `2×2` factorial, eliminated a false `1,200.9 mg/L` Andijk drinking-water alarm (**`135.5 < 150 mg/L`**), cut **Storm Pia** Maassluis RMSE `-25.8%` and **July 2021 Meuse** RMSE `-16%`, beat fresh 62-channel 1D `SOBEK` on the 14-day **Rotterdam 5-station chloride bakeoff by `-16.2%` overall (`449.0 vs. 536.0 mg/L`, `-22.3%` on windy hours `307.5–320.0 vs. 395.5 mg/L`, `C99B`)**, matched 3,450 Aug 2022 WUR ship CTD points at **`r = 0.873` (`10 psu` toe `-0.97..-1.23 km` vs. `-7.75 km` in 1D)**, and proved via `C99E` that upper-interface (`0<->1`) mixing cuts 19-cast contrast RMSE `-20.1%` (`9.31 -> 7.44 psu`) while isolating near-mouth bottom excess to lower-interface (`1<->2`) `Ri_g` shear dilution.
  - *55-channel + 4-pool + 2-culvert Columbia completeness, matched 10-track 2013 USGS GPS drifters & true Feb 1996 Dairy Creek closure (`C94C, C96A, C96B, C97, C98, C99A, C99D`):* placing Skipanon directly at Warrenton, attaching single-counted Baker/Youngs flats, 3-connection **Vancouver Lake** (`0.0%` flap-gate leakage, `53.6% vs. 53.0%` `SIR 2014-5201` flood share), and **Sturgeon Lake** cut 14-day held-out **Port Westward flow RMSE to `1,952.0 m³/s` (`-14.2%` vs. `v1.5.0`, `-89.2%` vs. `v1.4.0`, `r = 0.940`; Apr 2026 `1,202 m³/s`)**, cut **Vancouver flow RMSE to `399.9 m³/s` (`r = 0.892`)**, slashed **Kalama/St Helens high-water timing MAE from `96/64 min` to `15.6/17.4 min`**, proved on the **fixed 10-drifter `>=3 h` USGS cohort (`0` track dropout, `C99D`)** that skill crosses above persistence at `~1.6 h` (`+56.8%` at `2.0 h`, `+75.3%` at `2.5 h`, **`+74.3%` track-mean / `+80.4%` deployment-mean at `3.0 h`**, `1,784 vs. 9,112 m`), and verified under true zero-flow `DatedCulvert` closure (`C99A`) that closing Dairy Creek in Feb 1996 lowers Sturgeon Lake crest by **`29.2 cm` (`8.656 -> 8.364 m`)**, cuts Gilbert River peak by `1,165 m³/s`, boosts Multnomah Channel by `+348 m³/s`, and shifts Port Westward peak by `<0.01%` (`+1.9 m³/s`).
  - *Fresh 14-day SF Bay-Delta Upwind-vs-Repaired-TVD salinity (`1,930–1,961 µS/cm`), Suisun `SMSCG` gate intervention & 4-region hidden-gauge runoff (`C93, C94B, C95A, C96C, C99B`):* on fresh 14-day `2026-11-23..12-07` (`1,344/1,344` valid observations/station, `C99B`), **Repaired Seaward-`Minmod` TVD (`k_scale = 1.25`) scored `1,960.7 µS/cm` 5-station (`1,244.3 µS/cm` 4-inland, `-43.6%` vs. 1D `3,474.3 µS/cm` and `-12.8%` vs. `v1.5.0` `2,249.2 µS/cm`)** alongside matched Upwind (`k_scale = 0.70`, `1,930.3 µS/cm`) and beat every Upwind arm at un-scaled `k_scale = 1.0` under `1,600 m` form drag (`2,527.8 vs. 2,544.0 µS/cm`); operating DWR's Aug 2018 Montezuma Slough gates (`C94B`) pumped **`68.3 m³/s`** east-to-west and cut **Belden's Landing (`BDL`) EC RMSE by `-53.9%` (`7,248 -> 3,341 µS/cm`, `r = 0.832`, `-53.3%` vs. lumped `7,151 µS/cm`)**; Richmond tide held **`0.0362 m` (`-37.7%` vs. 3D SFBOFS)**; SF Bar waves **`0.3426 m`**; and Feb 2024 storm mud **`14.12 NTU` (`-54.1%`)**.
  - *Floodplains vs. blind AI, winter ice roofs, mudflats & `BioSideCar` seam (`0 problems`):* mapped hillside/floodplain profiles beat blind AI by **`-34.0%`** on extreme Sacramento floods (`C39`) and cut Jan 2024 Willamette flood RMSE by **`-39.2%`** (`C78`); winter ice roofs + Beltaos's `Fr < 0.285` gate cut freeze-up stage RMSE by **`-79.5%` to `-82.0%`** (`C21, C32`); and 100% of bivalve filtration/depuration (`8.23–10.93 d`), seasonal/lunar clocks, post-scour hysteresis, and `280x` anoxic marsh `MeHg` alerts remain strictly isolated in `BioSideCar` (`check_seams.py = 0 problems`).

## Start here

Read these in order:

1. [What this version actually models](docs/current-model.md): current live defaults, selectable/opt-in physics blocks, particle mathematics, interface limits, what the `v1.6.0`, `v1.5.0`, `v1.4.0` & `v1.3.0` 14-day multi-climate bakeoffs showed, and what fourteen days does and does not mean. Reviewed 10 December 2026 against code and regional settings.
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
- Release notes: [1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.0.0), [1.1](docs/release-1.1.md) ([tag v1.1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.1.0)), [1.2](docs/release-1.2.md) ([tag v1.2.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.2.0)), [1.3 — Initial 14-Day Bakeoff](docs/release-1.3.md) ([tag v1.3.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.3.0)), [1.4 — Kernel Repairs & Multi-Climate Bakeoff](docs/release-1.4.md) ([tag v1.4.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.4.0)), [1.5 — Wave-2 Physics, 34-Ch Columbia & 47-Ch Netherlands Overhaul](docs/release-1.5.md) ([tag v1.5.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.5.0)), [1.6 — Live Region #4 New York Harbor, 4-Region Completeness, Severe-Weather Suite & 14-Day Bakeoff](docs/release-1.6.md) ([tag v1.6.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.6.0)), **[1.6.1 — Targeted Post-1.6.0 Verification Suite & Suisun Field Archive](docs/release-1.6.1.md)** ([tag v1.6.1](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.6.1), [public release notes](https://tripofisch.com/sturgeon/release-notes/)), and [ongoing post-release notes](docs/release-next.md).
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
