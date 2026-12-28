# Offshore multi-depth ADCP subsurface profiles, IOOS HF-Radar outer-shelf blend, and #196 backward source tracing (C31)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/offshore-subsurface-shelf-and-backwardsource-c31-20261208.html) · Coastal plumes and bar waves · 2026-12-09 · completed

Validated offshore/throat subsurface depth layers (-2.5 m, -14 m, -26 m NOAA PORTS SFB1201 + live NDBC 46026/46029 Ekman thermocline layers), blended outer-shelf (>8 km) California Current drift against live IOOS 2-km HF-Radar (#237), and tested #196 backward adjoint spill/larval source attribution across 12,000 trajectories. Nailed -26 m deep landward baroclinic drift (+0.107 vs +0.110 m/s obs vs -0.025 m/s in 2D) and slashed outer-bight (10-22 km) HF-Radar error by -75.75% (0.2058 -> 0.0499 m/s), while uncovering Golden Gate's local -2.5 m velocity dip and 12-h M2 tidal-folding ambiguity in single-snapshot backtraces (41.7% -> examined in C35/C36).

## Question

How accurately do 3D subsurface profiles, outer-shelf current blending, and single-snapshot backward adjoint tracing perform off Golden Gate?

## Method

Fetched NOAA PORTS SFB1201 bins 18/10/3 and live NDBC 46026/46029 meteorology; evaluated inner/outer ring IOOS HF-Radar blend and 12,000 backward 3D trajectories.

## Measured

NOAA PORTS SFB1201 multi-bin ADCP (-2.5, -14, -26 m), live NDBC 46026 & 46029 buoys, IOOS ucsdHfrW2_2km 2-km HF-Radar (n=63).

## Results

Outer-shelf current blend (>8 km): two-ring IOOS HF-Radar RMSE fell -75.75% (0.2058 -> 0.0499 m/s; outer bight 0.156 -> 0.378 vs 0.446 m/s obs).

Deep -26 m ADCP bin 3 residual: +0.1074 m/s modeled vs +0.1100 m/s measured (2D: -0.0250 m/s, wrong direction).

Caught local -2.5 m Fort Point headland slowdown (0.921 vs 0.947 m/s at -14 m) and single-snapshot M2 tidal folding (41.7% Top-1 accuracy).

## Physics

Deep baroclinic inflow (+0.11 m/s at 26 m) and outer-shelf subtidal California Current (>8 km) govern subsurface return and far-field plume drift.

## Prediction

Cuts outer-bight IOOS HF-Radar RMSE -75.75% (0.206 -> 0.050 m/s) and matches 26-m bottom residual within 3 mm/s; single-snapshot 12-h backtrace hits 41.7%.

## Decision

Promote outer-shelf subtidal radar/WCOFS current blend (>8 km) and multi-depth baroclinic return (#237, #261); use multi-time window receipts for #196 backtracing.

## Limitations

Single-centroid 12-h backward tracing suffers M2 tidal-reversal path folding across closely spaced mouth sources; requires continuous beach-arrival window observations.

## Reproduction

python3 tools/validation/offshore_subsurface_shelf_and_backwardsource_c31_20261208/run_c31.py

## Record history

- 2026-12-09 · Pre-registered offshore-subsurface-shelf-and-backwardsource-c31-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for offshore-subsurface-shelf-and-backwardsource-c31-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/offshore-subsurface-shelf-and-backwardsource-c31-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/offshore-subsurface-shelf-and-backwardsource-c31-20261208.json)
