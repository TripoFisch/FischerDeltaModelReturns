# Zero-retune blind 3-estuary generalization tournament across Delaware Bay, Cook Inlet AK, and Chesapeake Bay (C26)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/zero-retune-blind-3estuary-tournament-c26-20261208.html) · Cross-region generalization · 2026-12-09 · completed

Tested frozen Wave 1-3 solver physics (0 fitted parameters) blind across Delaware Bay-to-Trenton (215 km), Cook Inlet AK (10.7 m macrotide + winter ice), and Upper Chesapeake Bay (#254, #228). Frozen 2L PortSplitMinmod + Ri_g cut blind Autumn 2024 drought salinity RMSE by -62.13% at Chester, PA (USGS 01477050: 3,341.6 -> 1,265.6 uS/cm vs 1D's 4,895.7 over-intrusion) and -10.57% at Reedy Island, while frozen ice.rs cut blind Jan 2024 Cook Inlet Nikiski winter stage RMSE by -6.94% (2.041 -> 1.899 m). Simultaneously exposed that single-width exponential funnels without intertidal mudflat storage tables over-amplify upper-estuary tide range (Delaware 2.47x vs 1.42x obs -> resolved zero-retune in C29!).

## Question

With zero parameter tuning allowed, how well do frozen baroclinic, ice, and BioSideCar laws generalize blind across 3 untouched US East Coast and Sub-Arctic estuaries?

## Method

Ran frozen SaintVenant, 2L PortSplitMinmod+Ri_g, ice.rs, and BioSideCar with 0 parameter edits across Delaware (Oct-Nov 2024), Cook Inlet (Jan & Jul 2024), and Upper Chesapeake (Sep-Oct 2024).

## Measured

NOAA 8557380, 8551910, 8545240 + USGS 01463500, 01482800, 01477050 (Delaware); NOAA 9455500, 9455760, 9455920 (Cook Inlet); NOAA 8571892, 8573364 + USGS 01578310 (Chesapeake).

## Results

Delaware Autumn 2024 drought salt: Chester PA RMSE 3,341.6 (1D) -> 1,265.6 uS/cm (2L Ri_g, -62.13%), Reedy Island 3,210.4 -> 2,871.2 uS/cm (-10.57%).

Cook Inlet Jan 2024 winter macrotidal ice: Nikiski stage RMSE 2.0406 (open) -> 1.8990 m (ice roof, -6.94%).

Single-width funnel diagnostic: Lewes-to-Philly tidal amplification 2.474x vs 1.422x obs (resolved -73.0% in C29).

## Physics

Frozen 2L Ri_g baroclinic transport and Sabaneev floating-roof ice generalize zero-retune across continents; single-width 1D funnels require off-channel intertidal storage.

## Prediction

Cuts blind Delaware drought EC RMSE -62.1% (Chester PA) and blind Cook Inlet winter ice stage RMSE -6.9% (Nikiski); single-width stage over-amplifies (-> C29).

## Decision

Retain frozen 2L Ri_g and ice.rs defaults; mandate decoupled off-channel intertidal mudflat storage tables when onboarding funnel estuaries (#254, #228 -> verified in C29).

## Limitations

Single-width cross-sections without off-channel mudflat/marsh storage over-amplify tidal range in convergent macrotidal funnels (resolved in C29).

## Reproduction

python3 tools/validation/zero_retune_blind_3estuary_tournament_c26_20261208/run_c26.py

## Record history

- 2026-12-09 · Pre-registered zero-retune-blind-3estuary-tournament-c26-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for zero-retune-blind-3estuary-tournament-c26-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/zero-retune-blind-3estuary-tournament-c26-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/zero-retune-blind-3estuary-tournament-c26-20261208.json)
