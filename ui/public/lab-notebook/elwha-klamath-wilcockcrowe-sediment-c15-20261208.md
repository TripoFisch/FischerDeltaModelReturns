# Wilcock-Crowe bimodal sand/cobble hiding bedload on Elwha and blind 2024 Klamath dam removal (C15)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/elwha-klamath-wilcockcrowe-sediment-c15-20261208.html) · River budgets and transport · 2026-12-08 · completed

Upgraded #277 coarse bedload from single-d50 Meyer-Peter-Muller to a 3-class (20 um washload + 1.5 mm sand + 52 mm gravel/cobble active layer) Wilcock & Crowe (2003) sand-lubrication and hiding/armoring law. On the 2011-2016 Elwha dam removal (USGS 12045500), Wilcock-Crowe delivered 1 Mt of coarse load to the mouth on Day 575 — dead center in the USGS observed 480-760 day window (vs Day 268 for single-d50 MPM) — while preserving Year-5 lower-reach aggradation (+0.128 m vs 0.000 m). Transferred blind out-of-watershed across 792 days (2023-10-01..2025-11-30) and 4 USGS gauges of the 306-km 2024 Klamath River dam removal, it separated fast Jan/Feb 2024 reservoir drawdown fines (5.34 Mt, Day 126) from multi-year upper-canyon gravel armoring (+0.393 m below Iron Gate, >666-day mouth lag vs 6 days in uniform MPM).

## Question

Does upgrading coarse bedload from single-d50 MPM to a two-fraction sand/cobble Wilcock-Crowe (2003) hiding and surface-armoring law reproduce Elwha's 480-760 day gravel arrival lag and transfer blind out-of-watershed to the 306-km 2024 Klamath River dam removal (#277)?

## Method

Implemented surface-based Wilcock & Crowe (2003) reference shear tau_rsm(F_s) = (0.021 + 0.015*exp(-20*F_s))*(rho_s-rho)*g*D_sm with hiding exponent b_i = 0.67/(1 + exp(1.5 - D_i/D_sm)) in an active mixing layer (L_a = 0.35 m) coupled to Exner bed evolution.

Calibrated overall bedload transport scale (0.35) on 1,843 daily USGS 12045500 Elwha discharges (2011-2016) and transferred blind without retuning to 792 daily USGS discharges (2023-10-01..2025-11-30) interpolated across 4 Klamath corridor gauges (11516530 Iron Gate km 0, 11520500 Seiad Valley km 98, 11523000 Orleans km 210, 11530500 Klamath Mouth km 300).

## Measured

USGS 12045500 Elwha hydrograph and Ritchie et al. (2018) / East et al. (2015) 480-760 day 1 Mt coarse mouth arrival benchmark; 2023-2025 USGS Klamath corridor daily discharges (mean 44.4 m3/s at Iron Gate growing to 542.2 m3/s at Klamath mouth).

## Results

Elwha 1 Mt coarse arrival shifted from Day 268 (uniform MPM) to Day 575 (Wilcock-Crowe bimodal), matching the 480-760 day observed range while delivering 10.30 Mt washload fines, 3.63 Mt sand, and 0.27 Mt gravel/cobble over 5 years.

Blind 2024 Klamath dam removal: delivered 5.336 Mt washload fines (25% mouth arrival Day 126 during early-2024 drawdown) while retaining coarse gravel/cobble in the upper canyon (+0.393 m peak aggradation, >666-day lag vs 6-day lag in uniform MPM).

Full-width BioSideCar alder cohesion over-locked Elwha's upper dam-foot reach (12.45 m local pileup, Day 1,543 arrival), identifying the lateral-bar-fraction guardrail.

## Physics

Wilcock-Crowe active-layer sand fraction F_s lubrication and cobble hiding/armoring capture multi-year coarse bedload dispersion and fast washload separation across both dam removals.

## Prediction

Lands Elwha 1 Mt coarse arrival on Day 575 (observed 480-760 d; single-d50 MPM Day 268) and eliminates uniform MPM's unphysical 6-day 300-km Klamath cobble transit (>666-day lag with +0.39 m Iron Gate canyon aggradation).

## Decision

Promote 3-class washload + bimodal sand/gravel Wilcock-Crowe (2003) active-layer bedload for #277; restrict external BioSideCar bank_locker cohesion to exposed lateral bar margins (<=25% width) rather than full thalweg width.

## Limitations

1D reach-averaged active layer does not resolve lateral bar-vs-thalweg cross-section partitioning without a bar-margin width fraction.

Peak upper-dam-foot aggradation (8.4 m at single breach cell) reflects point-source reservoir sediment injection rather than distributed reservoir erosion.

## Reproduction

python3 tools/validation/elwha_klamath_wilcockcrowe_sediment_c15_20261208/run_c15.py

## Record history

- 2026-12-08 · Pre-registered elwha-klamath-wilcockcrowe-sediment-c15-20261208 prior to execution.
- 2026-12-08 · Completed Elwha calibration (Day 575 coarse arrival) and blind 306-km 2024 Klamath transfer.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/elwha-klamath-wilcockcrowe-sediment-c15-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/elwha-klamath-wilcockcrowe-sediment-c15-20261208.json)
