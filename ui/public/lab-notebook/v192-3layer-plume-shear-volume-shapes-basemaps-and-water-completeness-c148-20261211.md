# Release v1.9.2 3-Layer Golden Gate Baroclinic Shear & 0.1 ppb Concentration-Faded Plumes, Volume-Quantized Marker Shapes, Venice & Puget Sound Protomaps Basemaps, 100% Medial Water-Lane Alignment & South Bay Salt-Pond Mass Ledger (C148)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/v192-3layer-plume-shear-volume-shapes-basemaps-and-water-completeness-c148-20261211.html) · Whole-system quality assessment · 2026-12-11 · completed

Promoted 3-layer browser WASM baroclinic shear dispersion (Surface / Mean / Bed views coupled via Fischer vertical turbulent eddy diffusivity eps_v = 0.067 H u* and sub-grid horizontal patch shear PATCH_SHEAR = 0.045 lifting coarsened SF Bay median diffusivity from 0.416 to 5.872 m2/s), concentration-faded plume translucency (0.05..0.88 alpha above a 0.1 ppb = 10^-4 mg/L visual detection floor, cutting neon-magenta overpaint by 81.9-82.9% while conserving 100% of mass to 0.0 kg residual), volume-quantized flow marker shapes (circle ~0.1M m3, triangle ~1M m3, square ~10M m3) with -68.0% Delta and -56.7% network 1D river de-crowding and a collapsible top-left Sturgeon logo header, full mapped-water blue pool rendering for Liberty Island + opt-in hollow-ring unmodelled-water diagnostics + South SF Bay 3-regime solar salt-pond accounting, extracted and verified Protomaps vector basemaps for Venice Lagoon (28.92 MB, >=7.32 km clearance, 543 shoreline features, 0 rectangular boxes) and Puget Sound (180.00 MB, >=8.80 km clearance, 2,403 shoreline features, 0 rectangular boxes), and achieved 100.00% (2,291 / 2,291) wet medial channel vertex containment across NY Harbor + 245 km braided Hudson (38 channels + 6 pools including Haverstraw Bay open-water sheet and Athens/Schodack island splits to Port of Albany & Troy), Venice Lagoon (24 channels), and Puget Sound (31 channels) in Campaign C148 (Entry #65; bringing the Official Lab Notebook to 65 studies across E1 + C1-C148 while preserving immutable tags v1.3.0..v1.9.1 untouched).

## Question

Why did Golden Gate dissolved dye releases form a trapped, uniform-magenta cloud on coarsened 2D meshes, why did NY Harbor, Venice Lagoon, and Puget Sound show overland chords or rectangular particle clouds, and how are active South SF Bay solar-evaporation salt-harvest ponds accounted hydraulically versus breached tidal restoration marshes?

## Method

Added Parcel.vertical_mix and MeshTracer::add_release_column in crates/fdmr-compute/src/mesh/mod.rs and crates/fdmr-wasm/src/lib.rs with Fischer vertical eddy exchange eps_v = 0.067 H u*, plus PATCH_SHEAR = 0.045 sub-grid horizontal patch diffusivity in python/fdmr_plugins/fvcom/mesh.py and ui/src/compute/worker.ts.

Implemented ParticleShape = 0|1|2 (circle/triangle/square by water-volume tier), MIN_VISIBLE_LOG_MGL = -4.0 (0.1 ppb trace floor), pollutantAlphaAt concentration-scaled translucency & radius, low-to-high painter ordering, collapsible top-left Sturgeon logo header, /^mesh-/-only relief dimming, and opt-in hollow-ring unmodelled-water diagnostics in ui/src/ui/{particleCanvas.ts,map.ts,App.svelte}.

Extracted venice-lagoon.pmtiles (28.92 MB) and puget-sound.pmtiles (180.00 MB) on ephemeral 32-vCPU RunPod cs0jwqusvi2e8x, built unioned z=12/14 Protomaps display_water.json files (543 & 2,403 shoreline features, 0 synthetic boxes), fixed _centered_display_line on borrowed sections, added NY Harbor's Haverstraw Bay sheet and Athens/Schodack upper-Hudson braids to Albany/Troy, routed all 93 channels to 100.00% wet containment, ran cargo test (300/300), wasm-pack, UI tests (15/15), svelte-check, vite build, pytest (70/70), and C148, and immediately terminated RunPod cs0jwqusvi2e8x ($0.00/hr).

## Measured

Published Nov 27-29, 2026 SFBOFS 1-layer .fdf and 2-layer Surface/Bed .views.fdf velocity archives and 8,170-node coarse Bay geometry; Protomaps z=0..15 MVT vector basemap tiles for NY Harbor, Venice Lagoon, and Puget Sound; NOAA CO-OPS 6-min water levels at Sandy Hook (8531680), Kings Point (8516945), withheld The Battery (8518750), Port Townsend (9444900), Friday Harbor (9449880), withheld Seattle (9447130), and withheld Tacoma (9446484); USGS 01358000 Hudson River at Green Island discharge; and South SF Bay seasonal salinity and solar-evaporation salt-harvest mass ledgers.

## Results

Golden Gate 3-Layer Shear & Plume Fade (C148A): Median Bay diffusivity increased 0.416 -> 5.872 m2/s alongside 0.3736 m/s RMS Golden Gate vertical shear; occupied wet nodes rose +33.7% (outside) and +37.3% (inside), 12-h flood gyration radius rose +66.6% (2.701 -> 4.500 km), oceanward mass share tripled (5.58% -> 16.73% and 4.88% -> 14.30%) with 0.0 kg mass residual, and neon overpaint dropped 81.87-82.89%.

Basemaps, 100% Medial Water Alignment & Salt Ponds (C148B-D): venice-lagoon.pmtiles and puget-sound.pmtiles passed >=5.0 km coverage checks (min clearance 7.32 km and 8.80 km) with 0 rectangular boxes; 2,291 / 2,291 (100.00%) published channel vertices across NY Harbor (38 ch), Venice (24 ch), and Puget Sound (31 ch) lie strictly inside mapped water; held-out Battery scored 10.60 cm (r = +0.9719) and Seattle/Tacoma 23.70/23.73 cm (r = +0.992); and Cargill Newark closed at 17.345M m3/yr one-way evaporated bay water and 516,710.1 t/yr harvested NaCl (0.0 m3 residual).

## Physics

Coarsening a 3D estuarine mesh by 6.6x (54,120 -> 8,170 SFBOFS nodes) removes sub-triangle horizontal shear while moving dissolved parcels on 1-layer depth-mean velocities erases baroclinic vertical shear dispersion (0.3736 m/s RMS surface-minus-bed shear at Golden Gate). Distributing dissolved column releases across Surface, Mean, and Bed views with vertical turbulent exchange r_z = 2 eps_v / H^2 (eps_v = 0.067 H u*) plus triangle-scale horizontal patch shear restores physical shear dispersion and oceanward exchange while conserving mass identically (0.0 kg residual). Separately, active solar salt harvesting (Cargill Newark) operates hydraulically as a one-way estuarine water and dissolved-salt sink (water leaves vertically to the atmosphere via solar evaporation, zero hydraulic return, precipitated NaCl harvested) rather than a two-way tidal marsh.

## Prediction

On 72-hour published Nov 27-29 SFBOFS Golden Gate replays (C148A), v1.9.2 increased occupied wet Bay/shelf nodes by +33.7% outside the Gate (1,062 -> 1,420) and +37.3% inside (991 -> 1,361), expanded 12-hour flood-release gyration radius by +66.6% (2.701 -> 4.500 km), tripled oceanward Golden Gate mass retention/export (5.58% -> 16.73% outside, 4.88% -> 14.30% inside) with 0.0 kg mass residual, and reduced visual neon overpaint by 81.87-82.89%. Across NY Harbor (38-ch braided Hudson + 529-pt Haverstraw Bay sheet, C148B), Venice Lagoon (C148C), and Puget Sound (C148C), 2,291 / 2,291 (100.00%) published channel vertices lie strictly inside Protomaps mapped water (0 dry channels, 0 rectangular boxes), with held-out NOAA tides scoring 10.60 cm (r = +0.9719) at The Battery, 23.70 cm (r = +0.9918) at Seattle, and 23.73 cm (r = +0.9922) at Tacoma. In C148D, Cargill Newark's 0.55 m3/s seasonal intake closed at 17.345M m3/yr evaporated water (0.0 m3 hydraulic return, 0.0 m3 residual) and 516,710.1 t/yr harvested NaCl vs 21.442B m3/yr two-way tidal exchange across 32 km2 breached SBSPRP marshes.

## Decision

Promote 3-layer WASM column shear dispersion, 0.1 ppb concentration-faded plume rendering, volume-quantized marker shapes, de-crowded 1D river densities, collapsible Sturgeon logo header, opt-in hollow-ring unmodelled-water diagnostics, Venice & Puget Protomaps basemaps, and 100% medial water-lane alignment into main as Release v1.9.2, deploy live across CT 705, CT 703, and tripofisch.com/sturgeon/, and verify 0 active FDMR RunPods ($0.00/hr).

## Limitations

Browser mesh transport remains a kinematic carrier driven by published SFBOFS/WCOFS Surface/Mean/Bed velocity views rather than an in-browser baroclinic momentum solver; Coxsackie NOAA 8518979 had n_pairs = 0 in the archived window and is honestly reported as null under scorer_guard; and server-dispatched high-resolution multi-week custom replays remain a future architectural option rather than part of v1.9.2.

## Reproduction

Check out git tag v1.9.2, run cargo test --workspace && pytest && (cd ui && node --experimental-strip-types --test src/ui/particleCanvas.test.ts src/ui/basemap.test.ts src/ui/displayWater.test.ts src/ui/framePainter.test.ts && npm run check && npm run build), and execute tools/validation/v192_ui_plume_shear_and_water_completeness_20261211/run_c148_v192_shear_plume_basemaps_and_6region_completeness.py on a RunPod worker, verifying sha256 = 5df280e2c58b3419683985d3b56a33f80531461f641e49565bb93a73a30c0a22.

## Record history

- 2026-12-11 · Promoted 3-layer WASM shear dispersion, 0.1 ppb concentration-faded plumes, volume-quantized marker shapes, collapsible Sturgeon header, Venice & Puget Protomaps basemaps, 100% medial water-lane alignment, and South Bay 3-regime salt-pond ledger for Release v1.9.2.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/v192-3layer-plume-shear-volume-shapes-basemaps-and-water-completeness-c148-20261211.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/v192-3layer-plume-shear-volume-shapes-basemaps-and-water-completeness-c148-20261211.json)
