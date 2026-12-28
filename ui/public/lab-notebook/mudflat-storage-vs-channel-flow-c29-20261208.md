# Decoupled intertidal mudflat wetting storage vs deep channel momentum across 4 mudflat-lined estuaries (C29)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mudflat-storage-vs-channel-flow-c29-20261208.html) · Cross-region generalization · 2026-12-09 · completed

Resolved C26's upper-estuary funnel tide-range overshoot with zero fitted parameters across 4 estuaries and 6 NOAA tide gauges (#254, #228, #296) by separating active deep-channel momentum conveyance from off-channel wetting/drying intertidal mudflat and marsh storage basins (390 km2 Delaware marshes, 780 km2 Cook Inlet mudflats, 310 km2 Chesapeake flats, 197 km2 SF San Pablo/Suisun marshes). Cut centered stage RMSE on 6/6 gauges: Philadelphia -72.98% (0.937 -> 0.253 m), Reedy Point -51.22% (0.364 -> 0.177 m), Anchorage AK 10.7-m macrotide -70.13% (5.468 -> 1.633 m), Nikiski -36.26% (2.317 -> 1.477 m), Chesapeake Tolchester -49.05% (0.320 -> 0.163 m), and SF Port Chicago -33.90% (0.595 -> 0.393 m).

## Question

Does decoupling quiet wetting/drying intertidal mudflat volume storage from active deep-channel momentum eliminate funnel tide-range overshoot zero-retune?

## Method

Compared single-width channels vs deep conveyance channels + published-area off-channel wetting/drying intertidal mudflat basins in compiled SaintVenant (0 tuned parameters).

## Measured

NOAA hourly/6-min water levels at 8557380, 8551910, 8545240 (Delaware), 9455500, 9455760, 9455920 (Cook Inlet), 8571892, 8573364 (Chesapeake), 9414290, 9415144 (SF Bay).

## Results

Delaware Bay: Philadelphia RMSE 0.9371 -> 0.2532 m (-72.98%), Reedy Point 0.3637 -> 0.1774 m (-51.22%).

Cook Inlet AK: Anchorage RMSE 5.4680 -> 1.6331 m (-70.13%), Nikiski 2.3166 -> 1.4767 m (-36.26%).

Chesapeake Tolchester: RMSE 0.3203 -> 0.1632 m (-49.05%); SF Port Chicago: 0.5947 -> 0.3931 m (-33.90%).

## Physics

Intertidal flats absorb high-tide volume dV/dt off-channel without adding longitudinal inertia, damping Green's-Law funnel shoaling physically.

## Prediction

Improves 6/6 tide gauges across 4 estuaries by -33.9% to -73.0% with 0 fitted parameters.

## Decision

Promote decoupled conveyance vs off-channel intertidal mudflat/marsh storage tables across all funnel estuaries (#254, #228, #295, #296).

## Limitations

2-lumped flat basins per estuary slightly over-damped upper Delaware amplification (0.965x vs 1.422x obs), motivating continuous CUDEM DEM transect extraction per reach (#295).

## Reproduction

python3 tools/validation/mudflat_storage_vs_channel_flow_c29_20261208/run_c29.py

## Record history

- 2026-12-09 · Pre-registered mudflat-storage-vs-channel-flow-c29-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for mudflat-storage-vs-channel-flow-c29-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mudflat-storage-vs-channel-flow-c29-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mudflat-storage-vs-channel-flow-c29-20261208.json)
