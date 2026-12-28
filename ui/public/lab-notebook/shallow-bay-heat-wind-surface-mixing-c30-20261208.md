# Shallow-bay solar warming, air-water evaporative heat budget, and wind-driven surface mixing vs temperature gauges (C30)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shallow-bay-heat-wind-surface-mixing-c30-20261208.html) · Water temperature and surface mixing · 2026-12-09 · completed

Closed our water-temperature and surface-wind-mixing validation blind spot across SF Bay-Delta and the Lower Columbia (#205, #213, #297). Caught and fixed a 7.5x mmHg-vs-kPa vapor-pressure unit trap in bulk wind-evaporation, cutting Sep 2024 water-temp RMSE vs unheated advection by -34.2% at Benicia/Richmond (0.931 -> 0.613 C, diurnal range 0.590 vs 0.600 C obs vs 0.065 C unheated) and by -63.3% at Jersey Point (1.754 -> 0.644 C, windy RMSE 0.415 C, diurnal range 0.616 vs 0.582 C obs), while proving that Kraus-Turner u_*^3 wind stirring collapses afternoon thermal over-stratification and that intertidal flats must drain/expose at low tide (C38) rather than acting as 24/7 submerged solar collectors.

## Question

How much water-temperature accuracy (°C) and diurnal/windy-day skill do SI/kPa air-water heat flux, shallow-flat solar exchange, and wind surface mixing gain over unheated advection?

## Method

Compared unheated advection, channel-only SI/kPa 4-term heat budget, shallow-flat exchange without wind stirring, and full 2L + flats + Kraus-Turner u_*^3 wind mixing across Sep & Nov 2024 SF Bay and Sep 2024 Columbia.

## Measured

NOAA 9414750, 9414523, 9439040 water/air temp & wind; USGS 11455780, 11455508, 11337190, 11447650, 14246900 continuous water temperature (00010).

## Results

Sep 2024 SF Bay: Channel SI/kPa heat budget cut 3-station mean RMSE 1.139 -> 0.902 C (-20.8%), Benicia/Richmond 0.931 -> 0.613 C (-34.2%), Jersey Point 1.754 -> 0.644 C (-63.3% in full 2L wind-mixed arm).

Diurnal range restored from 0.043-0.091 C (unheated) to 0.564-0.616 C (observed 0.576-0.600 C).

Guardrail discovered: assuming 100% of shallow bay area stays 1.35 m wet 24/7 over-collects solar heat (+2.5..+3.0 C bias at Mallard), motivating C38's low-tide air-exposure state tracker.

## Physics

4-term SI/kPa air-water heat flux restores the missing ~0.60 C diurnal cycle while Kraus-Turner u_*^3 wind shear erases daytime thermal lenses on windy afternoons.

## Prediction

Cuts Sep 2024 temperature RMSE -34.2% (Benicia/Richmond 0.931 -> 0.613 C) and -63.3% (Jersey Point 1.754 -> 0.644 C); permanently-wet flat assumption over-warms mid-Suisun (+3.0 C) without low-tide exposure cutoff.

## Decision

Wire SI/kPa 4-term heat flux + Kraus-Turner wind mixing + C38 tidal-exposure cutoff into production regional temperature runs (#205, #213, #297).

## Limitations

Permanently-wet shallow-flat solar collector over-warms mid-estuary unless gated by intertidal wetting/drying submergence fraction (addressed in C38 / #296).

## Reproduction

python3 tools/validation/shallow_bay_heat_wind_surface_mixing_c30_20261208/run_c30.py

## Record history

- 2026-12-09 · Pre-registered shallow-bay-heat-wind-surface-mixing-c30-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for shallow-bay-heat-wind-surface-mixing-c30-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shallow-bay-heat-wind-surface-mixing-c30-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shallow-bay-heat-wind-surface-mixing-c30-20261208.json)
