# Fischer Delta Model Returns

[Architecture](ARCHITECTURE.md) · [Experiment audit](docs/quality/experiment-audit-20261227.md) · [Forecast errors through day 14](tools/validation/forecast_horizons/README.md) · [Documentation](docs/README.md) · [All regions](docs/regions/README.md) · [Browser development](ui/README.md) · [Code review](docs/quality/code-review-2.1.md)

Where water goes from Shasta Dam through the Delta and the Bay, out past the Golden Gate to the shelf break: now, over the last 14 days and over the next 14, shown as moving particles on a map. A free visualization, called **Sturgeon** on TripoFisch.

**Live site: [tripofisch.com/sturgeon](https://tripofisch.com/sturgeon/)** (the project's page; the interactive viewer launches from it). Nine live watersheds run on the same engine today, each governed by a self-diagnosing `environment.toml` World Contract ([Build Your Own Model](https://tripofisch.com/sturgeon/build-a-model/)): the San Francisco Bay-Delta at [tripofisch.com/sturgeon/bay-delta/](https://tripofisch.com/sturgeon/bay-delta/), the Netherlands' 97-junction / 79-channel / 24-pool Rhine-Meuse & IJsselmeer delta at [tripofisch.com/sturgeon/rhine-meuse/](https://tripofisch.com/sturgeon/rhine-meuse/), the Pacific Northwest's Columbia River estuary at [tripofisch.com/sturgeon/columbia/](https://tripofisch.com/sturgeon/columbia/), New York-New Jersey Harbor (opening at the Brooklyn Bridge) at [tripofisch.com/sturgeon/ny-harbor/](https://tripofisch.com/sturgeon/ny-harbor/), #5 Puget Sound, Elliott Bay & Green-Duwamish at [tripofisch.com/sturgeon/puget-sound/](https://tripofisch.com/sturgeon/puget-sound/), #6 Venice Lagoon & Four MOSE Barriers at [tripofisch.com/sturgeon/venice-lagoon/](https://tripofisch.com/sturgeon/venice-lagoon/), **#7 Humboldt Bay, Eel & Mad Rivers** at [tripofisch.com/sturgeon/humboldt-bay/](https://tripofisch.com/sturgeon/humboldt-bay/), **#8 Lower Mississippi-Atchafalaya Delta** at [tripofisch.com/sturgeon/mississippi-atchafalaya/](https://tripofisch.com/sturgeon/mississippi-atchafalaya/), and **#9 Istanbul, the Bosporus & Golden Horn** at [tripofisch.com/sturgeon/bosporus/](https://tripofisch.com/sturgeon/bosporus/). Each region has its own forecast scorecard (`validation/`) and browser model editor (`editor/`), linked from its map, alongside plain-English [Release Notes & the 14-Day Bakeoff Report](https://tripofisch.com/sturgeon/release-notes/) and the [Official Lab Notebook](https://tripofisch.com/sturgeon/lab-notebook/).

![How the data flows, from public data services through the model runner to a visitor's screen](docs/data-flow.svg)

## Release 2.1.6 · Shorelines and forecast timing

[Download v2.1.6](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.6) · [Release notes](docs/release-2.1.6.md) · [Lab notebook](https://tripofisch.com/sturgeon/lab-notebook/)

Follow markers across connected water in four regions and check the age of offshore inputs separately from the river forecast. The release notes compare the salt, flow and floodplain trials with their controls and explain why the default physics stayed the same.

## Release 2.1.5 · Floodplains, water quality and forecast checks

[Download v2.1.5](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.5) · [Release notes](docs/release-2.1.5.md) · [Bay–Delta map](https://tripofisch.com/sturgeon/bay-delta/) · [Lab notebook](https://tripofisch.com/sturgeon/lab-notebook/)

Look for experimental Delta temperature and sediment in supported cycles, water on flooded ground and matched comparisons in the regional forecast calendars. Earlier measurement scores remain intact. The release notes explain where a simple last reading still did better.

## Release 2.1.4 · Bay experiments and searchable regional guides

[Download v2.1.4](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.4) · [Technical notes](docs/release-2.1.4.md) · [All nine models](https://tripofisch.com/sturgeon/) · [Lab notebook](https://tripofisch.com/sturgeon/lab-notebook/)

Read each watershed guide alongside its map and measured forecast errors. More than 2,500 experiments document what helped, what failed and which methods still need an independent test. The operational equations and the regional scorecard measurements remain unchanged.

## Release 2.1.3 · River timing, shorelines and forecast history

[Download v2.1.3](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.3) · [Technical notes](docs/release-2.1.3.md) · [Current field results](https://tripofisch.com/sturgeon/) · [Bay and Delta tests](tools/validation/bay_fork_pressure_20261228/README.md)

The map follows more of the Bay shoreline. River forecasts, alternative scenarios and ensembles use the same travel times. Daily checks recover eligible missing records while the original fields and issue receipts still exist. The regional report cards keep their measured history. See the lab notebook for the limits of the new channel and marsh calculations.

## Release 2.1.2 · Forecasts, habitats and field checks

[Download v2.1.2](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.2) · [Release notes](docs/release-2.1.2.md) · [Regional scorecards](https://tripofisch.com/sturgeon/) · [Lab notebook](docs/lab-notebook/README.md)

The Delta map and Bay habitat reports use Sturgeon. See how issued forecasts compare with measurements out to day 14 where available, which comparisons have matching times, and where habitat inputs are missing. No region has a verified two-week catch forecast.

## Release 2.1.1 · Routing, browser playback and packaging

[Download v2.1.1](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.1) · [Release notes](docs/release-2.1.1.md) · [Architecture](ARCHITECTURE.md) · [Measured changes and limitations](docs/quality/code-review-2.1.md)

This patch restores the water backtrace control, fixes worker frame transfers and routes release changes down both measured branches of a river split. It also includes the previously omitted Python plug-ins. The field grades remain unchanged from the 2.1.0 checkpoint.

## Release 2.1.0 · Nine watersheds and field validation

[Download v2.1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.0) · [Release notes](docs/release-2.1.0.md) · [Field checks](tools/validation/scorecard_20261225/eighteenth/README.md) · [Live scorecard](https://tripofisch.com/sturgeon/#section-bakeoff-release)

This checkpoint includes channel and tidal connection fixes, improved playback, separate short-range Puget Sound station forecasts and 18 rounds of benchmark evidence. The scorecard stands at 18 green, 8 amber and 0 red. The latest Rotterdam, Benicia and Keansburg experiments remain research trials. See the [runner guide](runner/README.md) for installation and the [replay instructions](tools/validation/scorecard_20261225/eighteenth/methods.md) for independent checks.

<details>
<summary>Historical 2.0.0 release and comparisons</summary>

## Release 2.0.0 — 9 Live Watersheds (`Humboldt Bay`, `Mississippi-Atchafalaya`, `Bosporus`), Opt-In Deep-Slot & Harbour-Pocket Physics, Ontogenetic Diet & Growth Dilution, Asynchronous Surge Barriers & Classic Natural Streams (`C149–C150`)

Tagged release **[`v2.0.0`](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.0.0)** ([`docs/release-2.0.0.md`](docs/release-2.0.0.md), building directly atop immutable **[`v1.9.2`](docs/release-1.9.2.md)** at `e18262ee` through **[`v1.3.0`](docs/release-1.3.md)** at `99634e0f`) expands Sturgeon from **6 to 9 complete, single-counted live watersheds** (`humboldt-bay`, `mississippi-atchafalaya`, `bosporus` — each with dedicated Protomaps `.pmtiles` basemap, real shoreline `display_water.json`, clash-free 6-minute scheduling across 10 regions, and finite 48-h `SaintVenant` checks), promotes opt-in deep-slot bed-shear entrainment (`+0.8823 psu` trench flush, `0.0 m/s` 14-day hydrostatic rest), harbour-pocket tidal-prism exchange (`+0.6171/+1.5554 psu` upper salt gain), ontogenetic whitefish diet shift (`-14.79%` overshoot) and clam somatic growth dilution (`t½ 23.9 -> 16.91 d`), asynchronous `SurgeBarrier` controls (`30.0 min` MOSE lead, standing-pier `Oosterscheldekering`), and Godfrey & Frederick's (1970) 5 classic natural streams (`0.761 vs. 1.597 log10 decades` RMSE), bringing the Official Lab Notebook to **67 studies (`E1 + C1–C150`, Entries `#66` & `#67`)** while preserving byte-exact default `fdmr-math::layered::Block` identity (`baseline-identity-b.csv`). See [`docs/release-2.0.0.md`](docs/release-2.0.0.md) for the complete `C149`–`C150` verification scorecard and [`docs/release-1.9.2.md`](docs/release-1.9.2.md) through [`docs/release-1.8.md`](docs/release-1.8.md) for prior releases:

- **Headline `v1.8.0` bioaccumulation, pollution-generalization & 4-region advances (`C106–C118`):**
  - *Hugo B. Fischer's Missouri River Dye (`1967 -> Blind 1966` Cross-Year Prediction) & `21.2×` `O(N)` Implicit Fine-Grid Diffusion (`C112, C116D, C117D, C118`):* across 107 USGS WSP 1899-G longitudinal samples (`Plattsmouth RM 590.7` reserved), refining `dx = 2000 -> 25 m` cut `upwind` fake numerical variance `67.45% -> 2.98%` while `tvd-van-leer` held `0.81%` at `500 m` and `0.000%` at `25 m` under our new `Transport(..., diffusion="implicit")` solver (**`21.2×` faster** at `25 m`, `22.98 -> 1.08 s`, `0.00013 ppb` max diff; `0.0980 ppb` blind upstream Plattsmouth RMSE, `0.0743 ppb` historical `16,100 ft²/s`), and cut Blair reserved transverse Sections `6–10` plume-width MAE by **`-84.1%` (`51.26 -> 8.14 ft`, RMSE `1.615 -> 0.635 ppb`)**. Freezing the 1967 dispersion ratio (`0.1145 × fischer_k`) and predicting **Oct 1966 (`33,400 cfs`, warm `14.5 °C` dune bed, Rhodamine BA)**, independent USACE warm dune roughness (`n = 0.0248`) + BA silt sorption cut Plattsmouth arrival error **`-4.97 -> +1.09 h` (Omaha `-3.69 -> +1.29 h`)** and matched recovered dye mass at **`69.3% vs. 69.5%` obs (`74.0% vs. 74.0%` Omaha)**, then improved **sealed Dec 1966 winter low flow (`16,200 cfs`, WT)** to `-2.12 / -3.28 h` and **`91.6% / 89.9%` vs. `91.0% / 89.0%` obs**.
  - *2007 `Cosco Busan` Storm Re-Oiling -> Blind 2009 `M/T Dubai Star` Mussel Transfer & Ballena Bay Pyrogenic Timber Flag (`C108, C114D, C116C, C117E`):* real NOAA wind drift achieved **`9/9` surveyed *Cosco Busan* sectors (`0.0 kg` clean-sector false positives)**, and `Release × Cold-Mussel` `2×2` proved zero `Dec -> Jan` mussel rebound occurs when storm wave-shear scour is OFF (`-6.38 µg/g` vs. **`+2.50..+4.38 µg/g` ON** at exposed Stege/Albany and `-0.71..-3.26 µg/g` at sheltered Tiburon). With all 2007 mussel kinetics strictly frozen (`0` retuning), driving the **Oct 30, 2009 *M/T Dubai Star* spill** (`23,494` NOAA tide & wind pts) scored **`1.636 µg/g` RMSE** across 5 non-timber shoreline sites (`Oct 30 -> Nov 5 -> Nov 19 -> Dec 11`) while **flagging Ballena Bay's washed-up timber (`16%` alkyl PAH share vs. `83–84%` bunker oil)** as a pyrogenic non-spill artifact.
  - *ELA Lake 658 Enriched `²⁰²Hg` 8-Yr Cohort Recovery (`-82.5% / -89.1%`), Pike vs. Whitefish `2×2` & `n = 18` Recaptured Pike (`C113, C116A, C117B`):* fitted strictly on `2001–2007` dosing, `CohortBioaccumulator` (`M3a`, `python/fdmr_plugins/biology/cohorts.py`) cut sealed `2008–2015` recovery RMSE to **`17.21 ng/g` (`-82.5%` vs. `M1` BAF `98.09`; `-89.1%` vs. `M2a` single-pool `157.63`; `t_1/2 = 2.75 vs. 2.97 yr`)**, attributed Northern Pike (`85.0%` vs. `76%` obs decline) vs. benthic Lake Whitefish (`22.4%` vs. `38%` obs) to `40.0 pp` benthic sediment-prey memory + `22.6 pp` cohort longevity, and beat unconstrained 2-pool clearance (`f_fast = 0.95`) by **`-53.4%` (`38.06 vs. 81.72 ng/g`)** on `n = 18` tagged recaptured adult pike where population-only fitting falsely flushed surviving adults.
  - *North Bay Clam Selenium (`2019–2020` RMP Holdout `-81.3%`), `arctan(ω/ke)/ω` Phase Clock, White Sturgeon (`-21.7%`), 3-Label Mud/`MeHg` Provenance & Breadth Cases 2–18 (`C106, C107, C109–C111, C114–C117`):* colocated Suisun `4.1` & Carquinez `8.1` `2×2` Measured-vs-Sturgeon exposure scored **`2.23–3.28 µg/g` (`r = 0.94–0.96`)**, post-$t_0$ **`2019–2020` SFEI/RMP holdout RMSE fell `8.886 -> 3.185 -> 1.659 µg/g` (`-81.3%`)**, unlocked **western Suisun White Sturgeon muscle Se improved `-21.7%` (`3.380 -> 2.647 µg/g`)**, Palo Alto clam Ag growth dilution cut RMSE **`12.16 -> 2.49 µg/g` (`-79.5%`)**, 60-d 2-class Mallard floc+fluff raised Feb AR `r = 0.086 -> 0.519` (`51.69 -> 45.08 NTU`; `56.1%` fresh Storm-2 washload / `42.2%` pre-Storm-1 mud / `1.7%` Storm-1 fluff), Yolo Bypass trapped **`98.8%` `THg`** while exporting **`3.28×` `MeHg` (`90.71%` locally methylated in-situ)**, 1986 Sandoz Rhine groyne storage cut arrival MAE **`8.0 -> 0.75 h` (`-90.6%`)**, 2010 Lower Columbia Willamette load cut fish liver RMSE **`46.47 -> 22.55 ng/g` (`-51.5%`)**, and Jan 2024 Lower Passaic scour routed `487.5 kg` via Kill Van Kull vs. `0.0 kg` via Arthur Kill (Upper Bay oysters `0.20 -> 3.71 µg/g`).
  - *All 4 Live Watersheds 14-Day Reality & Agency Parity Retained (`C118`):* NY Harbor Jan 2024 storm **`-74.1% / -68.1%` (`+3.3 / +7.4 cm` crests, `0.063 m` Keansburg)**, 14-d Battery **`0.093 m` centered (`-60.3%`)**, KVK/Newark ADCPs **`0.185 / 0.158 m/s`**, Newark `SF₆` `H³` **`11.87 d`**; Netherlands Storm Pia 2-h `Maeslantkering` sinking **`-2.9 cm` Rotterdam peak (`-95.2%`)** & `P1` 3-layer **`470.5 vs. 557.5 mg/L` 1D (`-25.4%` Oct drought)**; Columbia held-out Port Westward **`1,403.7 m³/s` (`r = 0.982`, `-92.2%` vs. `v1.4.0`)**, Dodson→Longview **`0.254 °C`**, 3-h 2D GPS drifters **`+72.1%`**; and SF Bay-Delta **`1,247.0 / 2,102.6 µS/cm`**, Threemile flow **`-67.8%`**, Sac `2019` Walnut Grove EC trough **`50.0 vs. 52.25 h` (`15.0 µS/cm`)**, Richmond tide **`0.0362 m` (`-37.7%` vs. 3D SFBOFS)**, and Feb AR mud **`15.49 NTU`**.

</details>

## Start here

Read these in order:

1. [What this version actually models](docs/current-model.md): current live defaults across all 9 watersheds, `environment.toml` World Contracts, `scorer_guard` zero-fallback scoring, 3-layer WASM shear dispersion & volume-weighted marker shapes, selectable/opt-in physics blocks, particle mathematics, interface limits, what the `v2.0.0`..`v1.3.0` bakeoffs showed, and what fourteen days does and does not mean. See the 2.1.0 update above the detailed 2.0.0 baseline.
2. [How it works](docs/how-it-works.md): the data-flow diagram above in words, then diagrams of one cycle, the validation and where it runs, each box naming its code.
3. [Architecture](ARCHITECTURE.md) explains the current components and interfaces. The [original specification](docs/specification.md) records the design decisions.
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
- Release notes: [1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.0.0), [1.1](docs/release-1.1.md) ([tag v1.1.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.1.0)), [1.2](docs/release-1.2.md) ([tag v1.2.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.2.0)), [1.3 — Initial 14-Day Bakeoff](docs/release-1.3.md) ([tag v1.3.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.3.0)), [1.4 — Kernel Repairs & Multi-Climate Bakeoff](docs/release-1.4.md) ([tag v1.4.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.4.0)), [1.5 — Wave-2 Physics, 34-Ch Columbia & 47-Ch Netherlands Overhaul](docs/release-1.5.md) ([tag v1.5.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.5.0)), [1.6 — Live Region #4 New York Harbor, 4-Region Completeness, Severe-Weather Suite & 14-Day Bakeoff](docs/release-1.6.md) ([tag v1.6.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.6.0)), [1.6.1 — Targeted Post-1.6.0 Verification Suite & Suisun Field Archive](docs/release-1.6.1.md) ([tag v1.6.1](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.6.1)), [1.7 — Independent Jan 2024 NY Storm, 2-h Maeslantkering Sinking, Monotone `P1` Wedge, Surveyed Dairy Creek, Delta Branch Storage Audit, Basemap Water-Lane Alignment & 14-Day Bakeoff](docs/release-1.7.md) ([tag v1.7.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.7.0)), [1.8 — 18-Case Bioaccumulation, Cohesive Sediment & Pollution-Transport Program, Cross-Year 1966 Missouri & 2009 `Dubai Star` Generalizations, `CohortBioaccumulator`, `21.2×` Implicit Diffusion & 14-Day Bakeoff](docs/release-1.8.md) ([tag v1.8.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.8.0)), [1.9 — 106-Experiment Elucidation Program, `environment.toml` World Contracts, 97-Junc / 79-Ch Dutch Lakes & Locks + Off-Fairway 2D Lake Particles, Live Regions #5 Puget Sound & #6 Venice Lagoon, Width-Centroid `P1_b(z)`, SMAP Soil-Deficit Forecasts & 6-Region 14-Day Bakeoff](docs/release-1.9.md) ([tag v1.9.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.9.0)), [1.9.1 — Zero-Fallback Signed Scorer Guard, All-Six-Regions Fresh 14-Day Real-Field Bakeoff, Observed Venice MOSE & Storm Pia Replays, Integrated Admiralty Sill Flux & Real SMAP/CNRFC/CDEC Mallard Field Audit](docs/release-1.9.1.md) ([tag v1.9.1](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.9.1)), [1.9.2 — 3-Layer Golden Gate Baroclinic Shear & `0.1 ppb` Concentration-Faded Plumes, Volume-Weighted Marker Shapes, Venice & Puget Sound Protomaps Basemaps, 100% Medial Water-Lane Alignment & South Bay Salt-Pond Accounting](docs/release-1.9.2.md) ([tag v1.9.2](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v1.9.2)), **[2.0.0 — 9 Live Watersheds (`Humboldt Bay`, `Mississippi-Atchafalaya`, `Bosporus`), Opt-In Deep-Slot & Harbour-Pocket Physics, Ontogenetic Diet & Growth Dilution, Asynchronous Surge Barriers & Classic Natural Streams](docs/release-2.0.0.md)** ([tag v2.0.0](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.0.0), [public release notes](https://tripofisch.com/sturgeon/release-notes/)), [2.1.0](docs/release-2.1.0.md), and [ongoing post-release notes](docs/release-next.md).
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
| `runner/schedule` | Cycle lock and timers for all [configured regions](docs/regions/README.md) | Shell and systemd |
| `runner/compute` | Controlled off-runner jobs, archive verification and resource limits | Python and shell |
| `runner/web` | The viewer's web server (Caddy) on the model runner, behind tripofisch.com/sturgeon/, with the owner's what-ifs at `/runner/`; `deploy_app.sh` puts a new viewer build live | Caddyfile, shell |
| `tools/` | Documentation generators, the seam check, a development server, and validation studies (`tools/validation`) | Python |
| `contract/` | The block contract's registry of quantities ([docs/contract.md](docs/contract.md)) | TOML |
| `references.toml` | Every source, once, in full; cited in the code by its key (`ref:<key>`) | TOML |
| `seams.toml` | What each module may depend on | TOML |

## Local quickstart

Use Linux for the full runner suite. Its publication and locking tests exercise POSIX facilities. CI uses Python 3.13 (the package requires 3.11+), stable Rust with `wasm-pack` and a current Node 22 release. Node 24 also supports the viewer tests. From the repository root run

```sh
python -m venv .venv && . .venv/bin/activate
python -m pip install -e './python[test]' ./crates/fdmr-py ruff
rustup target add wasm32-unknown-unknown
cd python && python -m pytest -q && cd ..
wasm-pack build crates/fdmr-wasm --target web --release --out-dir ../../ui/src/compute/pkg
(cd ui && npm ci && npm run check && npm test && npm run build)
```

The viewer reads a published cycle from `data/<region>/current` beside it. To serve a build with the model runner's published files (or a copy of them): `python tools/dev_server.py ui/dist --mount data=/srv/fdmr-data/publish`. Fetching live data and running the models (DSM2 among them) needs the model runner's set-up, in `runner/README.md`.

## Checks

The [CI workflow](.github/workflows/ci.yml) includes these checks. See the [documentation guide](docs/README.md) for generated files and the [viewer guide](ui/README.md) for browser checks.

```sh
# Module seams and documents
python -I tools/check_seams.py
python -I tools/docs_index.py --check
python -I tools/lab_notebook.py --check
node --test tools/notebook_assets/test_notebook.mjs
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
(cd ui && npm ci && npm run check && npm test && npm run build)
```

## Licence

- **The software**, everything here including the two patches to DWR's DSM2 (`runner/dsm2/gtm-sediment.patch`, `gtm-speed.patch`): the GNU General Public License, version 3 or (at your option) any later version, in `LICENSE`. DSM2 itself is GPL too and runs as a separate program (specification 9.4).
- **The written content** (the documents and the site's text): Creative Commons Attribution 4.0 (CC BY 4.0).
- **Data** keep their own terms, credited where they are used: `docs/references.md` lists every source and its licence. The published model output is made from those data, so it carries their terms; no licence of ours loosens them.
