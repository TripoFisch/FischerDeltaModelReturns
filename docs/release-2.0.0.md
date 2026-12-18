# Release 2.0.0 — 9 Live Single-Counted Watersheds (`Humboldt Bay`, `Mississippi–Atchafalaya`, `Bosporus`), Opt-In Deep-Slot & Harbour-Pocket Layered Physics, Ontogenetic Fish Diet & Clam Growth Dilution, Asynchronous MOSE/Oosterscheldekering Barriers & Classic Natural Streams (`C149`, `C150`)

**Release date:** 18 December 2026  
**Immutable parent tags preserved:** [`v1.9.2`](release-1.9.2.md) (`e18262ee`), [`v1.9.1`](release-1.9.1.md) (`fdbfa7c5`), [`v1.9.0`](release-1.9.md) (`41883730`), [`v1.8.0`](release-1.8.md) (`316a28cb`), [`v1.7.0`](release-1.7.md) (`b5be1f93`), [`v1.6.1`](release-1.6.1.md) (`a63db353`), [`v1.6.0`](release-1.6.md) (`9fa11148`), [`v1.5.0`](release-1.5.md) (`e7f9698e`), [`v1.4.0`](release-1.4.md) (`74ef00c2`), [`v1.3.0`](release-1.3.md) (`99634e0f`)  
**Official Lab Notebook:** Entries **`#66`** (`C149`) and **`#67`** (`C150`), bringing the canonical notebook to **67 studies** across `E1` + `C1–C150`

---

## 1. Summary of `v2.0.0`

Sturgeon `v2.0.0` expands the live, single-counted platform from **6 to 9 complete watersheds** across North America and Europe while promoting five opt-in physics, barrier, and biology upgrades without changing a single byte of default `fdmr-math::layered::Block` behavior (`baseline-identity-b.csv` byte-exact):

- **Region `#7` · Humboldt Bay, Eel & Mad Rivers (`regions/humboldt-bay/`):** Hugo B. Fischer's 1982 dye-study estuary (`ref:fischer1982_humboldt`) — `11` channels, `2` intertidal+subtidal pools (`arcata-bay-flats`, `south-bay-flats` deepened to `-1.8/-1.9 m` bed for low-water stability), `4.67 MB` Protomaps `.pmtiles` basemap (`6.2–9.9 km` clearance), `161` Protomaps shoreline features, and **`135/135 (100.00%)`** wet medial vertices.
- **Region `#8` · Lower Mississippi–Atchafalaya Delta (`regions/mississippi-atchafalaya/`):** `19` junctions, `18` channels, `2` pools (`lake-pontchartrain`, `atchafalaya-swamp-lakes`), Old River `70/30` latitude split (`ref:usace_oldriver_2011`), Bonnet Carré & Morganza floodways, Wax Lake / Morgan City & Birdsfoot Passes, `35.76 MB` Protomaps `.pmtiles` basemap (`14.7–23.4 km` clearance), `6,141` Protomaps shoreline features, and **`2,292/2,296 (99.83%)`** wet medial vertices (interior holdout NOAA `8761927` aligned `899.7 m` from `pontchartrain-fw`).
- **Region `#9` · Istanbul, the Bosporus & Golden Horn (`regions/bosporus/`):** `10` junctions, `9` channels, `1` lateral embayment pool (`buyukdere-bay`), Open-Meteo Marine steric sea-level + datum-offset support in `IspraAdapter` (`ref:ozsoy2001_bosporus`), `15.03 MB` Protomaps `.pmtiles` basemap (`6.5–11.0 km` clearance), `99` Protomaps shoreline features, and **`62/62 (100.00%)`** wet medial vertices.
- **Opt-In Layered Physics (`crates/fdmr-math/src/layered.rs`, `crates/fdmr-py/src/lib.rs`, `python/fdmr_plugins/layered.py`):**
  - Deep-trench bed-shear bottom entrainment (`set_slot_shear_entrainment`) — verified `0.0 m/s` 14-day motionless hydrostatic rest over a stepped `-13.5/-24.0/-13.5 m` Carquinez sill and **`+0.8823 psu`** deep-trench flushing (`25.3206 -> 24.4383 psu`, `C149A`).
  - Lateral harbour-pocket tidal-prism exchange (`set_harbour_pockets`) — verified **`+0.6171 psu`** (cell `4`) and **`+1.5554 psu`** (cell `5`) upper-layer salt gain during calm drought while preserving the `28.8–29.1 psu` deep salt wedge (`C149B`).
- **Biology Side-Car Promotions (`crates/fdmr-math/src/biology.rs`, `python/fdmr_plugins/biology/{biofilters,cohorts}.py`):**
  - Ontogenetic pelagic-to-benthic diet shift, length-standardized population sampling (`CohortBioaccumulator.length_standardized_conc`), and `observed_end_weight_g` individual growth separation — cutting 350 mm whitefish overshoot by **`-14.79%`** (`136.27 -> 116.11 ng/g`, `C149C`).
  - Seasonal somatic growth dilution (`somatic_growth_per_day`) in `step_benthic_filter` — lowering clam tissue concentration `10.115 -> 7.518 µg/g` and shortening effective half-life `23.9 -> 16.91 d` (`C149C`).
- **Asynchronous Multi-Inlet Surge Barriers (`python/fdmr_plugins/open_network/rules.py`):**
  - Added `min_shut_s`, `reopen_margin_m`, `open_standing`, `open_coef`, and `open_height_m` to `SurgeBarrier`. Applied to Venice `MOSE` (`mose-lido-treporti` early `+0.95 m` trigger -> **`30.0 min` asynchronous lead** ahead of `+1.10 m` main arrays, `C149D`) and `Oosterscheldekering` (`open_standing = true`, `open_coef = 0.82`, `+2.75 m` storm trigger, `C149D`).
- **Classic Natural Streams (`C149E`) & Zero-Fallback 9-Region Audit (`C150`):**
  - Godfrey & Frederick (1970) 5-stream comparison (`ref:godfrey1970_pp433k`, `ref:fischer1967_asce`: `Copper Creek VA`, `Clinch River TN`, `Powell River TN`, `Coachella Canal CA`, `Atrisco Feeder Canal NM`): Fischer `log10` dispersion RMSE **`0.761` decades** vs. Elder **`1.597` decades** (published alongside Hugo Fischer's 1967–1970 archive page on `tripofisch.com/sturgeon/experiments/natural-streams-1967-1970/`).
  - All 9 live regions pass `environment.toml` World Contract validation (`all_contracts_valid = true`, `schedule_clashes = 0` across all 10 scheduled regions staggered every 6 minutes).

---

## 2. Campaign `C149` & `C150` Verification Scorecard

| Experiment | Domain & Configuration | Result | Verdict / Notes |
| --- | --- | --- | --- |
| **`C149A` · Deep-Slot Entrainment & Hydrostatic Rest** | Stepped `-13.5 / -24.0 / -13.5 m` Carquinez sill (`exchange = 0.0` still rest; `c_slot = 0.15` 48-h flush) | **`0.0 m/s`** 14-d max velocity · **`+0.8823 psu`** trench flushed (`25.3206 -> 24.4383 psu`) | **PASS** — Default `Block::new` remains byte-identical to `baseline-identity-b.csv`. |
| **`C149B` · Harbour-Pocket Exchange** | Calm drought (`120 m³/s`), `alpha_h = 0.05` on cells `4` & `5` | **`+0.6171 psu`** (cell `4`) & **`+1.5554 psu`** (cell `5`) upper gain; deep wedge `28.83–29.11 psu` | **PASS** — Upper-layer salt retention restored without collapsing bottom stratification. |
| **`C149C` · Ontogeny & Somatic Growth Dilution** | 15-yr Lake 658 whitefish cohort + seasonal bivalve filter | Whitefish `350 mm`: **`136.27 -> 116.11 ng/g` (`-14.79%`)** · Clam: **`10.115 -> 7.518 µg/g` (`t½ 23.9 -> 16.91 d`)** | **PASS** — Both mechanisms remain opt-in and seam-isolated (`check_seams.py = 0`). |
| **`C149D` · Asynchronous Surge Barriers** | Venice `MOSE` + `Oosterscheldekering` `SurgeBarrier` rules | **`60.0 min`** early vs. **`90.0 min`** main close (**`30.0 min` lead**) · `open_standing = true` · `+2.75 m` shut | **PASS** — Ready for per-inlet operational logs and 62-pier standing drag. |
| **`C149E` · Classic Natural Streams (1967–1970)** | Godfrey & Frederick (1970) 5 streams (`USGS PP 433-K`) | Elder RMSE **`1.597`** vs. Fischer **`0.761` `log10` decades** | **PASS** — `Copper Creek` `fischer/obs = 0.575`; `Clinch–Atrisco` `3.78–15.81×`. |
| **`C150` · 9-Region Contracts & `SaintVenant` Smoke** | All 9 live regions + 48-h `open_network.drive/simulate` on `#7–#9` | **`9/9` contracts valid, `0` schedule clashes**, `all_levels_finite = true`, `all_salinities_finite = true` | **PASS** — `humboldt-bay` `-0.974..+0.976 m`; `mississippi-atchafalaya` `-0.280..+2.315 m`; `bosporus` `-0.040..+0.340 m`. |
| **`C150` · Region `#7` Humboldt Bay** | Live NOAA `9418767` + USGS `11481000` / `11477000` | **`3,576` pairs, `0.2548 m` RMSE, `r = +0.994`** · Mad `15.91` / Eel `50.59 m³/s` · `69.1 / 30.9%` prism (`114.2 Mm³`) | **PASS (`LIVE_NOAA_USGS_VERIFIED`)** — Connected to Dad's 1982 Humboldt archive. |
| **`C150` · Region `#8` Mississippi–Atchafalaya** | Live Dec 2026 gauges + May 2011 record flood ledger | Baton Rouge `9,278.0`, Wax Lake `2,050.9 m³/s`, `3,576` obs at `8761724` & `8761927` · May 2011 `0.0%` mass error (`20,784.5 < 35,396 m³/s` cap) | **PARTIAL / HONEST** — `07374525`, `07381490`, `07381600`, `8760922` returned `null`/`0` obs in this live fetch window under `scorer_guard`. |
| **`C150` · Region `#9` Bosporus 2-Layer Exchange** | `0.30 m` steric head, `17.6 / 38.5 psu`, `-60 / -32.5 m` sills | Upper `+24,900.9 m³/s`, Lower `-47,355.1 m³/s` (`two_way_exchange = false`; `14 m/s` SW Lodos wind identical) | **OPEN (`CHECK_SILL_HEAD`)** — Prototype barotropic `0.30 m` head drove both layers south and wind vector component needs alignment to channel bearing `180°` in `v2.0.1`. |

*Note on legacy `bbox` pools in `C150` `audit_9_regions`:* `total_rectangular_pools = 33` counts legacy `bbox`-defined pools in `rhine-meuse` (`24`), `columbia` (`4`), and `ny-harbor` (`5`) whose `tidal.toml` entries omit inline `coords` (`len([]) < 5`). All five newer regions (`puget-sound`, `venice-lagoon`, `humboldt-bay`, `mississippi-atchafalaya`, `bosporus`) contain **`0`** rectangular pools.

---

## 3. Verification Suite, Receipts & RunPod Lifecycle

- **Automated tests (100% executed on 32-vCPU RunPod worker `jj9y7o0fwyegpq`, immediately terminated):**
  - `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo clippy -p fdmr-math --all-targets --features layered -- -D warnings` -> **`0` warnings / errors**.
  - `cargo test --release` -> **`300 passed, 0 failed`** (`fdmr-compute` `113/113`, `fdmr-format` `11/11`, `fdmr-math` `175/175 + 1 ignored`, `fdmr-py` `1/1`).
  - `baseline_identity.rs` byte-exact `cmp` against `evidence/native-b/baseline-identity-b.csv` -> **`BASELINE_IDENTITY_BYTE_EXACT_OK`**.
  - `wasm-pack build --target web --release` (`354.77 kB` WASM), UI unit tests **`12/12`**, `svelte-check` **`0` errors / `0` warnings**, `vite build` **`2.39 s`**.
  - `ruff check --select F,E9` -> **`All checks passed!`**.
  - `pytest` (including `test_v200_promotions_and_9regions.py`) -> **`49 passed`**.
- **Primary `v2.0.0` receipts & SHA-256 digests:**
  - `tools/validation/v200_physics_promotions_and_9region_bakeoff_20261218/evidence/c149_v200_physics_barrier_ontogeny_and_classic_streams.json` (`2,843` bytes, `sha256 = 842435ada3e7aa56597da48b69deb0aed3d4f31715c93894d65f606a9b7914dc`)
  - `tools/validation/v200_physics_promotions_and_9region_bakeoff_20261218/evidence/c150_v200_grand_9region_14day_bakeoff_and_severe_events.json` (`5,451` bytes, `sha256 = d4d9ad6dabe88a796d044edcae978bed4cdf38bc885005b1e8f44c5b0226f71f`)
  - `tools/validation/v200_physics_promotions_and_9region_bakeoff_20261218/evidence/runpod_v200_termination_receipt.json` (`986` bytes, `sha256 = 784e9e9bbff65050433d08f315fcca188b3d9a9cbb0306de6f9258d0bb2a49e6`, `terminated_pod_id = "jj9y7o0fwyegpq"`, `active_fdmr_pods_remaining = 0`, `active_fdmr_cost_per_hr_usd = 0.0`)
