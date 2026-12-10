# Fischer Delta Model Returns

Where water goes from Shasta Dam through the Delta and the Bay, out past the Golden Gate to the shelf break: now, over the last 14 days and over the next 14, shown as moving particles on a map. A free visualization, called **Sturgeon** on TripoFisch.

**Live site: [tripofisch.com/sturgeon](https://tripofisch.com/sturgeon/)** (the project's page; the interactive viewer launches from it). Four live watersheds run on the same engine today: the San Francisco Bay-Delta at [tripofisch.com/sturgeon/bay-delta/](https://tripofisch.com/sturgeon/bay-delta/), the Netherlands' Rhine-Meuse & IJsselmeer delta at [tripofisch.com/sturgeon/rhine-meuse/](https://tripofisch.com/sturgeon/rhine-meuse/), the Pacific Northwest's Columbia River estuary at [tripofisch.com/sturgeon/columbia/](https://tripofisch.com/sturgeon/columbia/), and **New York-New Jersey Harbor (opening at the Brooklyn Bridge)** at [tripofisch.com/sturgeon/ny-harbor/](https://tripofisch.com/sturgeon/ny-harbor/). Each region has its own forecast scorecard (`validation/`) and browser model editor (`editor/`), linked from its map, alongside plain-English [Release Notes & the 14-Day Bakeoff Report](https://tripofisch.com/sturgeon/release-notes/) and the [Official Lab Notebook](https://tripofisch.com/sturgeon/lab-notebook/).

![How the data flows, from public data services through the model runner to a visitor's screen](docs/data-flow.svg)

## Release 1.7.0 & What the Four-Region 14-Day Reality, Hydraulic-Structure & Severe-Weather Verification Suite Showed

Tagged release **[`v1.7.0`](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.7.0)** ([`docs/release-1.7.md`](docs/release-1.7.md), building directly atop immutable **[`v1.6.1`](docs/release-1.6.1.md)** at `a63db353` and **[`v1.6.0`](docs/release-1.6.md)** at `9fa11148`) rolls up **6 additive post-review physics, hydraulic-structure, forecast-baseline, and 14-day bakeoff studies (`C100–C105`, Lab Notebook Entries `#58–#59`; 59 Official Lab Notebook studies across `E1` + `C1–C105`)** plus vector-basemap `.pmtiles` water-lane alignment (`93.9%–95.1%` polygon coverage) across **Live Region `#4 · New York Harbor`** (`31` braided channels + `5` pools), **`62`-channel + `11`-pool + `11`-gate Netherlands**, **`55`-channel + `4`-pool + `2`-standing-culvert Lower Columbia**, and **SF Bay-Delta** (`0.0 km²` double-counting across all 4 regions) — while preserving immutable **[`v1.3.0`](docs/release-1.3.md)** (`99634e0f`), **[`v1.4.0`](docs/release-1.4.md)** (`74ef00c2`), **[`v1.5.0`](docs/release-1.5.md)** (`e7f9698e`), **[`v1.6.0`](docs/release-1.6.md)** (`9fa11148`), and **[`v1.6.1`](docs/release-1.6.1.md)** (`a63db353`):

- **Headline `v1.7.0` 4-region advances (`C100–C105`):**
  - *Live Region `#4 · New York Harbor` — Independent Jan 2024 storm (`-68%..-74%`), zero-parameter Two-Kills ADCP transfer (`0.185 / 0.158 m/s`), day-clustered Battery local-residual persistence audit & Sandy Raritan gauges (`C102, C104, C105A–B`):* with `ny-harbor` (`31` ch + `5` pools incl. `Hackensack Meadowlands`, `1.80 s`) frozen prior to scoring, Sturgeon beat NOAA Harmonics on the independent **Jan 13–14, 2024 extratropical storm** by **`-74.1%` at The Battery (`0.1260 vs. 0.4873 m`, crest `+3.3 cm`)** and **`-68.1%` at active Bergen Point (`0.1627 vs. 0.5098 m`, crest `+7.4 cm`)** while scoring **`0.0634 m` (`r = 0.9972`) at `USGS 01407081 Keansburg`** (Raritan Bay) and **`0.1765 m` (`+5.4 cm` crest) at Newark/Hackensack**; held 14-day Battery tide RMSE at **`0.0930 m` centered / `0.1113 m` total (`-60.3% / -63.1%` vs. Harmonics, `14.3 min` HW)**; cut **Kill Van Kull (`n06010`) ADCP RMSE to `0.185 m/s` (`-40.7%`, ebb `0.412 vs. 0.452 m/s`)** via zero-parameter 2D CUDEM compound conveyance (`max |int u dA - Q| = 4.5e-13 m³/s`) while matching **Newark Bay Entrance LB 18 (`n07010`) RMS within `6 mm/s` (`0.204 vs. 0.210 m/s`, `0.158 m/s` RMSE)** via local `Q/A`; documented day-clustered (`n = 14` days) `+6/+12/+24 h` Battery forecast parity with zero-cost local Battery gauge residual persistence; and separately isolated Hurricane Sandy's `-28 cm / +24 min` 1D ESE wind-funneling deficit at `USGS 01406710 South Amboy`.
  - *62-channel + 11-pool + 11-gate Netherlands — 2-hour `Maeslantkering` ballasting (`-2.9 cm` Rotterdam peak error!) & monotone `P1` 3-layer chloride (`C103, C104`):* adding `sink_duration_s = 7200 s` progressive truss ballasting (`58.57M m³` admitted) + KNMI `15.97 m/s` 1D wind setup (`+7.3 cm`) closed Storm Pia's Rotterdam Boerengat peak error from `-60.3 cm` to **`-2.9 cm` (`+2.411 vs. +2.440 m NAP`, `-95.2%` peak error; Vlaardingen `+2.9 cm`, Dordrecht `-4.4 cm`, Maassluis RMSE `-33.3%` to `0.096 m`)**; mass-conserving Van Leer `sample_p1_profile` halved 24-h Aug 2022 `mdt_bot` mooring RMSE (**`6.60 -> 3.27 psu`, `-50.5%`**), cut 14-day 62-ch 5-station median chloride RMSE to **`470.5 mg/L` (`-15.6%` vs. 62-ch 1D `SOBEK` `557.5 mg/L`; calm `-18.7%` `499.5 vs. 614.5`; Lekhaven deep `-22.5%`, contrast `-22.8%`)**, and cut Oct 2022 drought RMSE **`-25.4%` (`1,183 -> 882 mg/L`; calm `-35.6%` `1,166 -> 751 mg/L`)** alongside Kampen `-83.3%` (`0.068 m`), Lelystad `0.044 m`, and Andijk `135.5 < 150 mg/L`.
  - *55-channel + 4-pool + 2-standing-culvert Columbia — `-28.1%` Port Westward flow gain (`1,403.7 m³/s`, `r = 0.982`), surveyed 3-era Dairy Creek hydraulics & 2D Euclidean GPS drifters (`C101, C104`):* basemap-aligned Columbia centerlines + surveyed USACE Section 1135 Dairy Creek sections (`w = 6..38 m`) with standing `DatedCulvert` (`[1.0, ...]`, circular `Shape::Pipe` twin 12-ft pipes `37.14 m³/s` at `1.77 m/s`, Reeder Road `+6.7 m` weir `117.6–124.6 m³/s`, 2018 bridge `119.5 m³/s` at `1.55 m/s`, `+1.4 cm` Feb 1996 Sturgeon Lake crest) cut 14-day held-out **Port Westward flow RMSE another `-28.1%` (`1,952.0 -> 1,403.7 m³/s`, `-38.3%` vs. `v1.5.0`, `-92.2%` vs. `v1.4.0`, `r = 0.9820`)** and **Vancouver `-11.1%` (`399.9 -> 355.6 m³/s`, `r = 0.9165`)**, tightened Kalama/St Helens centered tide RMSE to **`0.140 / 0.160 m`** (`2.3–10.0 mm` from 3D NOAA SSCOFS at Skamokawa, Kalama & St Helens), held **`0.254 °C`** Dodson→Longview thermal routing, and proved **`7/10` (`+27.5%`) at `2.0 h` -> `8/10` (`+53.1%` track / `+72.1%` deploy, `2.65 vs. 9.50 km`) at `3.0 h`** true 2D Euclidean GPS drifter skill (`0` dropout).
  - *SF Bay-Delta 16-channel branch storage audit (`-67.8%` Threemile flow RMSE), `CN2-TVD` `M2` signal recovery, Carquinez compound trench + `P1` & storm mud (`C100, C104, C105C`):* unified 16-channel `SaintVenant` storage accounting (`0.0 m³/s` Node-2 residual) traced excess tidal prism to oversized `Cache/Liberty` (`46.8 -> 21.6 km²`, `-52.6%` `dV/dt`) and `Threemile` (`380 -> 195 m`, **cutting Threemile flow RMSE `-67.8%` `946.9 -> 304.7 m³/s`**, `0.888x` obs, bringing Jersey Pt `M2` to **`0.978x`**, and cutting `sv_gain = 1.0, k_scale = 1.0` Mallard & Emmaton RMSEs by `547–702 µS/cm` with `97.1%` Mallard `M2`); `CN2-TVD` scored **`1,247.0 µS/cm` 4-inland (`2,102.6 µS/cm` 5-station with Trench+`P1`, `-39.5%` vs. 1D `3,474.3 µS/cm`)**; Carquinez 5-pt CUDEM trench + `P1` cut Nov Benicia upper/lower RMSE **`-19.1% / -12.0%` (`5,525 / 7,181 µS/cm`)**; local NRCS first-flush + shoal fluff cut Feb 2024 AR Mallard mud RMSE **`-34.4%` (`23.61 -> 15.49 NTU`)**; Suisun `SMSCG` `BDL` held **`3,341 µS/cm` (`-53.9%`)**; Richmond tide **`0.0362 m` (`-37.7%` vs. 3D SFBOFS)**; and SF Bar waves **`0.3426 m`**.
  - *Floodplains vs. blind AI, winter ice roofs, mudflats & `BioSideCar` seam (`0 problems`):* mapped hillside/floodplain profiles beat blind AI by **`-34.0%`** on extreme Sacramento floods (`C39`) and cut Jan 2024 Willamette flood RMSE by **`-39.2%`** (`C78`); winter ice roofs + Beltaos's `Fr < 0.285` gate cut freeze-up stage RMSE by **`-79.5%` to `-82.0%`** (`C21, C32`); and 100% of bivalve filtration/depuration (`8.23–10.93 d`), seasonal/lunar clocks, post-scour hysteresis, and `280x` anoxic marsh `MeHg` alerts remain strictly isolated in `BioSideCar` (`check_seams.py = 0 problems`).

## Start here

Read these in order:

1. [What this version actually models](docs/current-model.md): current live defaults, selectable/opt-in physics blocks, particle mathematics, interface limits, what the `v1.7.0`, `v1.6.1`, `v1.6.0`, `v1.5.0`, `v1.4.0` & `v1.3.0` 14-day multi-climate bakeoffs showed, and what fourteen days does and does not mean. Reviewed 10 December 2026 against code and regional settings.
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
- Release notes: [1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.0.0), [1.1](docs/release-1.1.md) ([tag v1.1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.1.0)), [1.2](docs/release-1.2.md) ([tag v1.2.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.2.0)), [1.3 — Initial 14-Day Bakeoff](docs/release-1.3.md) ([tag v1.3.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.3.0)), [1.4 — Kernel Repairs & Multi-Climate Bakeoff](docs/release-1.4.md) ([tag v1.4.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.4.0)), [1.5 — Wave-2 Physics, 34-Ch Columbia & 47-Ch Netherlands Overhaul](docs/release-1.5.md) ([tag v1.5.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.5.0)), [1.6 — Live Region #4 New York Harbor, 4-Region Completeness, Severe-Weather Suite & 14-Day Bakeoff](docs/release-1.6.md) ([tag v1.6.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.6.0)), [1.6.1 — Targeted Post-1.6.0 Verification Suite & Suisun Field Archive](docs/release-1.6.1.md) ([tag v1.6.1](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.6.1)), **[1.7 — Independent Jan 2024 NY Storm, 2-h Maeslantkering Sinking, Monotone `P1` Wedge, Surveyed Dairy Creek, Delta Branch Storage Audit, Basemap Water-Lane Alignment & 14-Day Bakeoff](docs/release-1.7.md)** ([tag v1.7.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.7.0), [public release notes](https://tripofisch.com/sturgeon/release-notes/)), and [ongoing post-release notes](docs/release-next.md).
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
