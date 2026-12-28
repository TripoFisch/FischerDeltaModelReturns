# Compiled Rust 250-m spatial-grid shoreline_esi.json 3D plume kernel, IOOS HF-Radar validation, and Rust LTS v2 speedup (C24)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rust-spatial-esi-hfradar-ltsv2-c24-20261208.html) · Coastal plumes and bar waves · 2026-12-09 · completed

Compiled a 250-m 2D uniform spatial-grid shoreline_esi.json segment index into Rust (2,053 segments, 60.24M parcel-steps), slashing C20 runtime from 1,335.04 s (Python) to 5.3935 s (247.5x wall-clock speedup, 11.17M parcel-steps/s) while resolving 4-tier ESI habitat beaching (#261, #256). Connected to live IOOS West Coast 2-km HF-Radar (ucsdHfrW2_2km, n=63, unblocking #237), matching inner-bight (1.5-8.5 km) speeds within 3.5 cm/s (0.581 vs 0.546 m/s) while exposing outer-shelf (>10 km) California Current dominance (0.182 vs 0.446 m/s -> solved in C31). Compiled Rust Berger-Colella LTS v2 achieved 3.40x (M=4) and 5.89x (M=8) true Rust-over-Rust wall speedup at 3.6e-16 water mass drift (#179, #201).

## Question

How much speedup do compiled Rust 250-m spatial-grid shoreline_esi.json indexing and compiled Rust LTS v2 deliver, and how does the 3D Gate plume compare to live IOOS HF-Radar?

## Method

Compiled advect_3d_plume_spatial_esi (250-m hash over 2,053 CDFW shoreline_esi.json segments) and lts_v2_rust_benchmark (504 cells, M=4,8,16) in wheel_p3; queried live ucsdHfrW2_2km ERDDAP.

## Measured

CDFW/NOAA shoreline_esi.json (2,053 segments), live UCSD/IOOS ucsdHfrW2_2km 2-km HF-Radar vectors (n=63), NOAA 9414290 tide, NDBC 46026 wind.

## Results

Rust 250-m spatial-grid ESI kernel: 5.3935 s vs 1,335.04 s Python (247.5x speedup, 11.17M parcel-steps/s); 58.03% demersal coastal delivery (3,253 ESI 3-4, 82 ESI 5-7, 22 ESI 1-2) vs 0.0% in 2D.

Live IOOS ucsdHfrW2_2km HF-Radar: inner bight 0.581 vs 0.546 m/s (+6.4%); outer bight 0.182 vs 0.446 m/s identified subtidal California Current background (>10 km).

Compiled Rust Berger-Colella LTS v2: 3.40x speedup at M=4 (5.5e-16 water drift) and 5.89x at M=8 (3.6e-16 water drift, 1.5e-15 salt drift); explicit coarse CFL blowup at M=16.

## Physics

250-m uniform spatial hashing turns O(N_seg) shoreline collision into O(1) cell lookup; Berger-Colella flux registers conserve mass to machine precision at 5.89x Rust speedup.

## Prediction

Delivers 247.5x real parcel speedup (11.17M steps/s), 5.89x Rust LTS v2 speedup (3.6e-16 drift), and +6.4% inner-bight HF-Radar speed agreement.

## Decision

Promote compiled 250-m spatial-grid shoreline_esi.json kernel, live IOOS ucsdHfrW2_2km radar feed (#237), and M<=8 Rust Berger-Colella LTS v2.

## Limitations

Tidal-only dipole decays beyond 10 km offshore without shelf current blend (resolved in C31); explicit LTS v2 coarse step must satisfy M <= 8 (coarse CFL <= 0.45).

## Reproduction

python3 tools/validation/rust_spatial_esi_hfradar_ltsv2_c24_20261208/run_c24.py

## Record history

- 2026-12-09 · Pre-registered rust-spatial-esi-hfradar-ltsv2-c24-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for rust-spatial-esi-hfradar-ltsv2-c24-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rust-spatial-esi-hfradar-ltsv2-c24-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rust-spatial-esi-hfradar-ltsv2-c24-20261208.json)
