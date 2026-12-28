# Shock-free 24-hour joint EnKF/Hann-IAU warm-window state assimilation vs t=0 snapshot nudging (C10)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shockfree-assimilation-c10-20261208.html) · Coupling and restart · 2026-12-08 · completed

Evaluated four forecast initialization methods on a 2-layer Stratified + 2-Shoal-Capacitor estuary (fdmr_py.Layered PortSplitMinmod) observing only 3 noisy surface sensors over [-24 h, 0 h] before a strictly conservative 7-day free forecast. Joint 24-h EnKF + Hann-IAU (updating unobserved bottom salt-wedge layers and off-channel shoal inventories via 16-member localized cross-covariances) beats naive t=0 snapshot nudging by 32%-34% on Day 1 all-state RMSE, 52% on Day 1 surface RMSE, 72%-79% on unobserved shoal RMSE, and 24%-54% on Day 3 RMSE across both drought intrusion and storm freshet transitions.

## Question

Does 24-hour warm-window joint EnKF + Hann-IAU state assimilation prevent post-t=0 shoal-rebound drift and improve Days 1-7 salinity forecasts compared to naive t=0 channel snapshot overwriting (#214, #223)?

## Method

Constructed a 32-km 2-layer fdmr_py.Layered (PortSplitMinmod) estuary coupled to two off-channel shoal capacitors (28 km2 and 16 km2), starting prior forecasts from a +38% river-inflow-biased background while observing only 3 noisy surface sensors (km 6, 15, 24; sigma = 0.25 psu) hourly over [-24 h, 0 h].

Compared (1) unassimilated background, (2) naive t=0 surface snapshot overwrite, (3) 24-h Hann-IAU surface-only nudging, and (4) 24-h joint EnKF + Hann-IAU using 16-member Gaspari-Gaussian localized (L=11 km) cross-covariances across drought and storm-flush 7-day free forecasts.

## Measured

Analysis RMSE at t=0 across unobserved bottom wedge and shoal inventories, post-t=0 2-hour shock tendency, 7-day free-forecast shoal salt conservation error, and Lead Day 1, Day 3, and Day 7 RMSE.

## Results

In drought intrusion, Joint 24-h EnKF + Hann-IAU cut Day 1 all-state RMSE to 0.7476 psu (vs 1.1349 t=0 snapshot, 1.3128 surface-only IAU, 1.8979 free), cut Day 1 shoal RMSE by 79.4% (0.3322 vs 1.6099 psu), and cut Day 3 RMSE by 53.5% (0.2820 vs 0.6062 psu).

In storm freshet transition, Joint EnKF + Hann-IAU cut post-t=0 shock from 17.31 to 10.07 psu/h, cut Day 1 surface RMSE by 52.0% (0.3993 vs 0.8313 psu), and won Day 1 (0.6859 psu) and Day 3 (0.1301 psu), with 3.2e-16 free-forecast mass error.

## Physics

Supported: updating surface channels alone leaves large off-channel shoals (1.4-1.6 psu error) and deep wedges out of equilibrium, bleeding salt error back into main channels over Forecast Days 1-3.

## Prediction

Cuts Day 1 surface RMSE by 52%, Day 1 shoal RMSE by 72%-79%, and Day 3 all-state RMSE by 24%-54% vs t=0 snapshot across drought and storm regimes (minor Day-7 post-flush residual 0.165 vs 0.090 psu free background disclosed).

## Decision

Promote 24-h warm-window joint EnKF + Hann-IAU state assimilation across channel layers and off-channel pools/shoals (#214, #223).

## Limitations

Synthetic twin truth used the same 2-layer + 2-shoal structural equations; after the Day-2.5 storm completely flushed estuary salt by Day 7, warm-window +8% inflow bias left 0.165 psu vs 0.090 psu unassimilated fresh background at Day 7.

## Reproduction

python3 tools/validation/shockfree_assimilation_c10_20261208/run_c10.py

## Record history

- 2026-12-08 · Pre-registered shockfree-assimilation-c10-20261208 prior to execution.
- 2026-12-08 · Completed drought and storm-flush 4-arm 7-day forecast assimilation contest.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shockfree-assimilation-c10-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shockfree-assimilation-c10-20261208.json)
