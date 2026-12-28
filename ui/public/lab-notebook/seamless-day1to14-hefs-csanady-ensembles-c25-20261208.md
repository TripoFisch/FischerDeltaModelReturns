# Seamless Day 1-14 causal forecast pipeline with synoptic HEFS inflow ensembles and #267 Csanady residual spin-down (C25)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seamless-day1to14-hefs-csanady-ensembles-c25-20261208.html) · Data assimilation and ensemble forecasting · 2026-12-09 · completed

Combined causal synoptic Poisson-Gamma storm-train inflow ensembles (NWPS/HEFS-style Nash routing) with pre-issue #267 tidal-phase residual spin-down and 24-h Hann-IAU across 32 workers in 39.9 s (#214, #236, #267). On the Lower Columbia, C25 beat official NOAA Harmonic Predictions across ALL 4 stations at Day 1 (-41.9% to -64.8%), Day 7 (-1.4% to -22.8%), and Day 14 (-18.7% to -48.4%) while lifting Day-14 90% CI coverage from 0.00-0.15 (C19) to 0.83-0.99 (Astoria 0.861, Wauna 0.833, St. Helens 0.986). On SF Bay-Delta, C25 cut unassimilated 2L Day-1 RMSE by -53.6%/-59.8%, beat 14-d Jersey persistence CRPS by -16.8% (792 vs 952 uS/cm), and beat Day-14 persistence by +92.8% at Port Chicago.

## Question

Do synoptic storm-train inflow ensembles and causal #267 residual spin-down restore Day 7-14 Columbia 90% CI reliability and seamless 14-day skill?

## Method

Ran 6 rolling 14-day strictly causal Columbia ensembles across 4 NOAA gauges and 33 parallel 18-day SF Bay-Delta 2L trajectories.

## Measured

NOAA CO-OPS 9439040, 9439099, 9440422, 9439201 levels & harmonics + USGS 14246900; USGS 11455508 & 11337190 15-min EC.

## Results

Columbia vs NOAA Harmonics: Day-1 gains -64.8% (Longview), -48.5% (Astoria), -45.4% (St. Helens), -41.9% (Wauna); Day-14 gains -48.4% (St. Helens, cov90=0.986), -29.4% (Wauna, cov90=0.833), -26.7% (Longview), -18.7% (Astoria, cov90=0.861).

SF Bay-Delta: Day-1 RMSE -53.6% (Port Chicago) and -59.8% (Jersey) vs unassimilated 2L; Day-14 +92.8% (Port Chicago) and +38.0% (Jersey) vs persistence.

## Physics

Synoptic rainfall-runoff storm-train ensembles supply realistic Day 5-14 hydrograph spread while causal tidal-residual spin-down anchors Days 1-3.

## Prediction

Beats NOAA Harmonic Predictions across 4/4 Columbia gauges at Day 1, Day 7, and Day 14 with 0.83-0.99 Day-14 cov90 at 3/4 gauges.

## Decision

Promote NWPS/HEFS storm-train inflow ensembles + #267 free-run residual spin-down (#236, #267).

## Limitations

Measuring #267 pre-issue residual against an IAU-nudged trajectory under-corrects Day 1-3 free-run drift once nudging stops at t0; measure residual against the free-running pre-issue state.

## Reproduction

python3 tools/validation/seamless_day1to14_hefs_csanady_ensembles_c25_20261208/run_c25.py

## Record history

- 2026-12-09 · Pre-registered seamless-day1to14-hefs-csanady-ensembles-c25-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for seamless-day1to14-hefs-csanady-ensembles-c25-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seamless-day1to14-hefs-csanady-ensembles-c25-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seamless-day1to14-hefs-csanady-ensembles-c25-20261208.json)
