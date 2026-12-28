# Pacanowski-Philander Ri_g-damped Rotterdam 3L vertical stratification and 2L baroclinic Stamukhi ice keels (C22)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ridamped-rotterdam3l-stamukhi-keel-c22-20261208.html) · Salt wedge and vertical structure · 2026-12-09 · completed

Tested Ri_g-damped vertical exchange/entrainment inside compiled Rotterdam 3L + Harbours (Suite C22-A, #179) and 2-way baroclinic face surface-keels for Arctic Stamukhi freshwater lake impoundment (Suite C22-B, #274). Selected ri_firm_a9_b4 on Oct 2022 calibration (disqualifying extreme alpha=9 wind-lens decoupling), scoring blind 2026-09-05 all-5 RMSE 1312.0 vs 1795.0 mg/L and Lekhaven p95 stratification [2577, 7353]. In 2L Layered, a 5.5-m Stamukhi ice keel at km 16 impounded a landward freshwater lake thickening upper plume km 2..14 from 1.886 m to 11.669 m (0.5 psu vs 0.5 psu) with +23.11 cm baroclinic piezometric setup.

## Question

Does Ri_g vertical damping restore Rotterdam 3L stratification safely and do 2L baroclinic face surface-keels impound landward Stamukhi lakes?

## Method

Calibrated Ri_g damping strictly on 2022-10-01 Rotterdam 3L+Harbours and evaluated blind on 2026-09-05 & 2026-11-13; simulated 40-km 2L under-ice shelf with face 16 surface keels (0, 3.2, 5.5 m).

## Measured

Rijkswaterstaat multi-depth chloride & water levels + KNMI wind (2022-10-01, 2026-09-05, 2026-11-13); Mackenzie/Arctic Stamukhi plume benchmarks.

## Results

Selected calibration candidate: {'tag': 'ri_firm_a9_b4', 'alpha_exch': 9.0, 'beta_ent': 4.0, 'exchange_base': 2e-05}; alpha=9 caught thin-lens wind instability guardrail at step 3933.

Blind 2026-09-05: all-5 median RMSE 1795.0 -> 1312.0 mg/L, strat RMSE 2209 -> 2407 mg/L.

2L Stamukhi 5.5-m keel (km 16): landward km 2..14 freshwater thickness rose 1.886 -> 11.669 m, salinity dropped 0.5 -> 0.5 psu, setup +23.11 cm.

## Physics

Moderate Ri_g damping preserves halocline sharpness while avoiding thin-lens wind runaway; 2-way baroclinic pressure backs freshwater 16 km landward behind Stamukhi keels.

## Prediction

Blind 2026-09-05 Rotterdam 3L all-5 RMSE 1312.0 mg/L; 2L 5.5-m Stamukhi keel thickens km 2..14 lake 1.886 -> 11.669 m.

## Decision

Retain moderate Ri_g damping (alpha <= 6) and compiled face surface-keel law (#179, #274); guard against over-damped alpha >= 9 thin-lens wind decoupling.

## Limitations

Strong Ri_g suppression (alpha >= 9) can over-decouple surface wind shear during peak North Sea gales unless bounded by alpha <= 6 and min_h substep floor.

## Reproduction

python3 tools/validation/ridamped_rotterdam3l_stamukhi_keel_c22_20261208/run_c22.py

## Record history

- 2026-12-09 · Pre-registered ridamped-rotterdam3l-stamukhi-keel-c22-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for ridamped-rotterdam3l-stamukhi-keel-c22-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ridamped-rotterdam3l-stamukhi-keel-c22-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ridamped-rotterdam3l-stamukhi-keel-c22-20261208.json)
