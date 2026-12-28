# Rolling 14-day strictly causal as-issued forecast contest combining Joint EnKF/Hann-IAU and 32-member ensembles (C19)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rolling-14day-forecast-contest-c19-20261208.html) · Data assimilation and ensemble forecasting · 2026-12-08 · completed

Executed a strictly causal 'as-issued' rolling 14-day forecast contest (zero post-t0 forcing leakage) combining C10's 24-h Joint EnKF + Hann-IAU warm-window assimilation with C11's 32-member coherent river/surge parallel ensemble (#214, #223, #236). On the Lower Columbia (6 rolling 14-day forecasts across 4 NOAA gauges), C19 cut Day-1 stage RMSE vs official NOAA Harmonic Predictions by 11.8%-53.3% across all 4 gauges (Longview 0.348 -> 0.163 m, Astoria 0.146 -> 0.077 m) and maintained -11.7% to -17.3% skill at Day 3. On SF Bay-Delta (33 compiled 2L+shoal 18-day trajectories in 70.4 s across 32 vCPUs), C19 beat both unassimilated 2L (-43.8%) and 24-h tidal persistence (-16.5%, CRPS 489.6 vs 952.0 uS/cm) over the full 14-day Jersey Point horizon (-76.5% at Day 14) and beat Port Chicago persistence by 93.7% at Day 14 (857.5 vs 13,587.5 uS/cm).

## Question

How much 1-to-14-day deterministic and probabilistic skill (RMSE, CRPS) does combining a 24-h Joint EnKF + Hann-IAU warm-start window with a 32-member coherent river/surge ensemble gain over NOAA harmonic predictions, unassimilated 2L physics, and 24-h tidal persistence under strict zero-future-leakage operational rules (#214, #223, #236)?

## Method

Enforced strict causal partitioning at t_0: harmonic astronomical tides (M2, S2, K1, O1) were fitted exclusively to pre-issue water levels, Joint EnKF + Hann-IAU assimilated only [t_0 - 24h, t_0], and Days 1-14 used damped AR(1) coastal surge + river recession trajectories across 32 ensemble members.

Evaluated 6 rolling 14-day forecasts across 4 Columbia NOAA stations (Nov 2024) and ran 33 parallel compiled 2L+shoal PortSplitMinmod workers (ProcessPoolExecutor max_workers=32) across the Nov 2024 SF Bay-Delta storm transition.

## Measured

NOAA CO-OPS hourly water levels & official harmonic tide predictions at Astoria (9439040), Wauna (9439099), Longview (9440422), and St. Helens (9439201) + USGS 14246900 discharge; USGS 15-min EC at Mallard (11455508) & Jersey Point (11337190).

## Results

Columbia Day 1 RMSE vs NOAA Harmonics: Longview 0.1628 vs 0.3483 m (-53.3%), Astoria 0.0771 vs 0.1457 m (-47.1%), Wauna 0.1156 vs 0.1772 m (-34.8%), St. Helens 0.1563 vs 0.1773 m (-11.8%).

SF Bay-Delta Jersey Point (14-d): ensemble-mean RMSE 795.13 uS/cm (CRPS 489.58 uS/cm) vs 1,415.04 uS/cm unassimilated 2L (-43.81%) and 951.95 uS/cm 24-h persistence (-16.47%); Day 14 RMSE 311.91 vs 1,324.29 uS/cm persistence (-76.45%).

Port Chicago/Mallard: Hann-IAU cut unassimilated 2L RMSE by 44.8% (Day 1) and 55.5% (Day 3) and beat Day-14 persistence by 93.7% (857.5 vs 13,587.5 uS/cm), while trailing local persistence on pre-storm Days 1-3 due to uncoupled standalone corridor geometry.

## Physics

24-h Hann-IAU + localized cross-covariance assimilation initializes non-tidal river/surge storage and unobserved shoal/bottom salt inventories smoothly, while coherent 32-member forcing captures Day 5-14 freshet regime shifts.

## Prediction

Beats NOAA Harmonic Predictions on 4/4 Columbia gauges at Day 1 (-11.8% to -53.3%) and Day 3 Longview/Astoria (-11.7% to -17.3%); beats both unassimilated 2L (-43.8%) and 24-h persistence (-16.5% RMSE, -48.6% CRPS) over all 14 days at Jersey Point.

## Decision

Promote 24-h Joint EnKF + Hann-IAU warm-window assimilation paired with 32-member coherent parallel ensembles (#214, #223, #236); include NWPS/HEFS forecast inflows to widen Day 7-14 Columbia spread and embed Carquinez inside 551-channel Coupled.

## Limitations

Pure recession river priors (without NOAA HEFS/NWM precipitation-driven hydrograph forecasts) under-dispersed Day-14 Columbia stage (90% CI coverage dropping at upriver Longview/St. Helens during new late-month rainstorms).

Standalone SF Bay-Suisun corridor needs full 551-channel layered.Coupled prism + #267 12-h gauge-residual spin-down for Day-1 Port Chicago parity.

## Reproduction

python3 tools/validation/rolling_14day_forecast_contest_c19_20261208/run_c19.py

## Record history

- 2026-12-08 · Pre-registered rolling-14day-forecast-contest-c19-20261208 prior to execution.
- 2026-12-08 · Completed strictly causal rolling 14-day Columbia and 32-worker parallel SF Bay-Delta forecast contests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rolling-14day-forecast-contest-c19-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rolling-14day-forecast-contest-c19-20261208.json)
