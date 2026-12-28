# 32-member parallel 14-day coherent estuarine ensemble forecast and Days 1-14 variance budget (C11)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ensemble-budget-14day-c11-20261208.html) · Forecast verification · 2026-12-08 · completed

Executed a 32-member coherent 14-day (336-hour) 2-layer + shoal estuarine forecast ensemble in 11.66 s wall time across 32 vCPUs alongside 3 x 16-member factorial attribution ensembles (#236). Probabilistic 32-member CRPS improves over deterministic 2L MAE by 38.4%-41.7% across all stations and cuts drinking-water intake (>2.0 psu) Brier exceedance error by 51.4% (0.02381 -> 0.01156), while mapping the exact error-variance crossover from initial conditions (73.5% Day 1) to 1D-vs-2L physics (83.3% Day 3) to coherent river + coastal ocean forcing (84.2%-99.4% Days 5-7).

## Question

Can a 32-member coherent 14-day estuarine ensemble run in <15 s on 32 vCPUs, improve probabilistic intake salinity skill (CRPS, Brier), and identify where boundary forcing uncertainty overtakes initial conditions (#236)?

## Method

Fanned out 32 parallel 14-day (2,016 x 10-min step) 2-layer fdmr_py.Layered + 24 km2 shoal-capacitor runs across 32 vCPUs with temporally coherent Ornstein-Uhlenbeck AR(1) perturbations to initial intrusion length, river hydrograph multiplier (tau = 4.5 d) & storm peak timing (+/-10 h), coastal subtidal surge (tau = 2.8 d), and shelf salinity.

Ran three 16-member single-factor attribution ensembles (IC-only, River-only, Ocean-only) plus deterministic 2L and 1D baselines to partition forecast error variance across Lead Days 1, 2, 3, 5, 7, 10, and 14.

## Measured

32-vCPU parallel wall-clock runtime, empirical CRPS, deterministic 2L and 1D MAE, 90% prediction-interval coverage, 2.0 psu exceedance Brier score, and fractional variance shares at km 8, km 18, and km 26.

## Results

All 32 coherent 14-day 2-layer + shoal trajectories completed in 11.66 s wall time across 32 vCPUs.

14-day CRPS improved by 41.7% at km 8 (0.2048 vs 0.3514 psu det 2L; det 1D 2.1712 psu), 41.4% at km 18 (0.1265 vs 0.2158 psu), and 38.4% at km 26 (0.0587 vs 0.0953 psu), cutting km 26 >2.0 psu Brier error by 51.4% (0.01156 vs 0.02381).

At km 26, error variance shifted from 73.5% Initial Condition on Day 1 -> 83.3% 1D-vs-2L Physics on Day 3 -> 42.7% River Drift + 41.5% Ocean Surge (84.2% boundary forcing) on Day 7 (and 99.4% River Drift at km 18 on Day 7).

## Physics

Supported: temporally coherent AR(1) hydrological and coastal-surge perturbations reveal a sharp Day 3-5 horizon crossover from initial-state/baroclinic memory to upstream river and coastal surge forcing.

## Prediction

14-day CRPS reduced 38.4%-41.7% vs deterministic 2L MAE (and 2L deterministic beats 1D by 2.2x-6.2x), with 51.4% lower Brier score at the 2.0 psu intake threshold; post-flush fresh tail slightly under-dispersed (PI90 = 0.631).

## Decision

Promote parallel coherent multi-forcing (HEFS/NWM river + subtidal ocean surge + IC) ensemble wrapper with a 0.05 psu minimum observation-floor spread for 14-day operational outlooks (#236).

## Limitations

After the Day-6 freshet flushed km 26 near 0.15 psu background on Days 7-10, multiplicative salinity spread collapsed toward zero, reducing overall 14-day PI90 coverage at km 26 to 0.631 (1.000 on Days 1-5).

## Reproduction

python3 tools/validation/ensemble_budget_14day_c11_20261208/run_c11.py

## Record history

- 2026-12-08 · Pre-registered ensemble-budget-14day-c11-20261208 prior to execution.
- 2026-12-08 · Completed 32-member 14-day parallel benchmark and 51-run factorial attribution suite.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ensemble-budget-14day-c11-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ensemble-budget-14day-c11-20261208.json)
