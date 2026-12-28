# Rotterdam Nieuwe Waterweg 3-layer PortSplitMinmod and Botlek/Waalhaven harbour lock-exchange side-pockets (C2)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rotterdam-saltwedge-harbours-c2-20261208.html) · Salt wedge and vertical structure · 2026-12-08 · completed

Executed an 8-arm multi-depth chloride validation across the coupled Rotterdam Nieuwe Waterweg / Nieuwe Maas / Lek network (#179, #153), calibrating strictly on 2022-10-01 and scoring blind on held-out 2026-09-05 (684 m3/s drought) and 2026-11-13 (787 m3/s windy autumn). 3-layer PortSplitMinmod coupled to Botlek (4.1 km2) and Waalhaven (6.6 km2) baroclinic harbour lock-exchange side-pockets (c_lock = 0.14) won both blind windows over 1D and 2L/3L baselines, cutting 2026-09-05 all-5-station median RMSE by 22.2% vs 1D (1,550 vs 1,991 mg/L; -55.6% vs legacy 2L 3,489.5 mg/L), cutting windy RMSE by 29.9% (Sep) and 20.1% (Nov), and matching Kinderdijk drinking-water intake median Cl- within 4-17 mg/L (157 vs 161 mg/L; 159 vs 142 mg/L vs 1D's 288-299 mg/L).

## Question

Does upgrading Rotterdam's Nieuwe Waterweg / Nieuwe Maas block from 2-layer donor-cell to 3-layer PortSplitMinmod with baroclinic tidal lock-exchange harbour side-pockets (Botlek 4.1 km2, Waalhaven 6.6 km2) reverse the legacy 2L under-intrusion failure and beat the 1D constant-dispersion network on blind drought and storm windows (#179)?

## Method

Patched two upstream harness regressions in a research copy of tools/validation/salt_wedge/experiment.py (list-valued #195 inflows in site lookup; keyword arguments for open_network.Driven after #178 dispersion_factor).

Calibrated 2L and 3L Layered parameters (n = 0.032, interfacial = 2e-4, entrainment = 1e-4, exchange = 3e-5, dispersion = 35 m2/s) and harbour lock-exchange coefficient (c_lock = 0.14 for Botlek 4.1 km2 at km 18.5 and Waalhaven 6.6 km2 at km 25.5) exclusively on 2022-10-01.

Evaluated all 8 ablation arms blind on held-out 2026-09-05 (21 days, 684 m3/s) and 2026-11-13 (21 days, 787 m3/s) against RWS 10-minute multi-depth chloride sensors at Hoek van Holland, Maassluis, Lekhaven (-2.5/-7.0 m), Spijkenisse, Brienenoord (-2.5/-6.5 m), Kinderdijk (-5.0 m), and Krimpen aan de Lek.

## Measured

Rijkswaterstaat (RWS) 10-minute multi-depth chloride time series across 3 x 21-day windows (2022-10-01 train; 2026-09-05 and 2026-11-13 blind held-out), scored on all/windy/calm RMSE, Willmott index, stratification RMSE, and intake medians.

## Results

Blind 2026-09-05 drought: 3L PortSplitMinmod + harbours achieved 1,550.0 mg/L all-5-site median RMSE (-22.2% vs 1D 1,991.0; -55.6% vs legacy 2L 3,489.5; -17.1% vs 3L no-harbours 1,870.0), 1,711.0 mg/L windy RMSE (-29.9% vs 1D 2,440.0), Willmott 0.703 (vs 0.561 1D), and Kinderdijk -5m median 157 mg/L vs 161 mg/L measured (1D: 288 mg/L).

Blind 2026-11-13 autumn: 3L PortSplitMinmod + harbours achieved 1,408.0 mg/L block median RMSE (-6.4% vs 1D 1,505.0; -22.0% vs 3L no-harbours 1,805.0), 1,675.0 mg/L windy RMSE (-20.1% vs 1D 2,096.0), Willmott 0.821 (vs 0.769 1D), Brienenoord -2.5m median 262 vs 253 mg/L obs (1D: 595), and Kinderdijk -5m median 159 vs 142 mg/L obs (1D: 299).

Adding Botlek + Waalhaven harbour side-pockets cut stratification RMSE by 37.3% (Sep: 2,407 -> 1,509 mg/L) and 31.0% (Nov: 2,114 -> 1,458 mg/L) relative to 3L PortSplitMinmod without harbours while doubling Lekhaven -7m median Cl- (909 -> 2,087 mg/L in Nov).

## Physics

3-layer pycnocline resolution plus Botlek/Waalhaven flood-fill/ebb-drain baroclinic lock-exchange pumps deep brackish salt past Lekhaven (-7 m: 2,087-2,366 mg/L vs 108-112 mg/L legacy 2L) without over-salting Kinderdijk.

## Prediction

Wins both held-out windows: 2026-09-05 all-5 RMSE 1,550.0 vs 1,991.0 mg/L (1D) and Willmott 0.703 vs 0.561; 2026-11-13 block RMSE 1,408.0 vs 1,505.0 mg/L (1D), windy RMSE 1,675 vs 2,096 mg/L, Willmott 0.821 vs 0.769.

## Decision

Promote 3-layer PortSplitMinmod + Botlek/Waalhaven baroclinic harbour side-pockets and the two experiment.py harness bugfixes (#179); add Ri_g-damped vertical background exchange in follow-up to preserve instantaneous top-bottom sensor delta.

## Limitations

Constant vertical background exchange (3e-5) plus instability_exchange (1e-3) still collapses median vertical top-to-bottom difference at Lekhaven/Spijkenisse (median_model_strat = 0 mg/L), motivating Ri_g-damped background exchange.

Trial manning = 0.026 dried upstream channel 2 during a 2022-10-01 North Sea storm set-down; Rotterdam requires n >= 0.030.

## Reproduction

python3 tools/validation/rotterdam_saltwedge_harbours_c2_20261208/run_c2.py

## Record history

- 2026-12-08 · Pre-registered rotterdam-saltwedge-harbours-c2-20261208 prior to completion.
- 2026-12-08 · Completed 8-arm Rotterdam multi-depth blind validation; 3L PortSplitMinmod + Botlek/Waalhaven harbours won both held-out windows.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rotterdam-saltwedge-harbours-c2-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rotterdam-saltwedge-harbours-c2-20261208.json)
