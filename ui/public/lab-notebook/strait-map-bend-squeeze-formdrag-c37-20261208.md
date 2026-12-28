# Tidally symmetric map-derived azimuth-bend and Borda-Carnot squeeze form drag in layered.rs on Bosporus and Carquinez (C37)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-map-bend-squeeze-formdrag-c37-20261208.html) · Salt wedge and vertical structure · 2026-12-09 · completed

Compiled tidally symmetric map-derived face-heading bend drag and Borda-Carnot constriction/expansion form drag (0 tuned constants, #293) into layered.rs and tested zero-retune across Istanbul's Bosporus and SF Golden Gate-to-Carquinez-to-551-Delta. On Bosporus, map curvature (Kandilli 78-deg & Yenikoy 82-deg hairpins + Rumeli squeeze) nailed both layers simultaneously: upper southward flow dropped 44000.6 -> 19578.9 m3/s (Jarosz 2011 obs 16,000-21,500 m3/s), lower Mediterranean undercurrent rose 5900.6 -> 11277.0 m3/s (obs 8,000-12,000 m3/s), and South Sill interface rose to -16.54 m (obs -18..-12 m). On reversing SF tides, enforcing u <-> -u symmetry eliminated asymmetric flood/ebb tidal-diode pumping (cutting 3-station RMSE from 14,459.6 asymmetric to 8500.44 uS/cm, with blind Jersey Point at 4334.48 uS/cm), while showing coarse 6.8-km-to-0.92-km single-face bay jumps should use off-channel mudflat storage (C29) rather than channel expansion loss.

## Question

Does tidally symmetric map-derived bend & Borda-Carnot squeeze form drag (0 tuned constants) nail Bosporus two-layer exchange while avoiding reversing-tide diode pumping?

## Method

Compiled tidally symmetric Borda-Carnot area-jump + two-sided face.azimuth bend loss into crates/fdmr-math/src/layered.rs (100% default baseline_identity verified) and tested Bosporus & SF Golden Gate-to-Delta.

## Measured

Jarosz et al. (2011) / Gregg & Ozsoy (2002) Bosporus ADCP moorings; blind Nov 2024 USGS 11455780 (Benicia), 11455508 (Port Chicago), 11337190 (Jersey Point) EC.

## Results

Bosporus (0 tuned constants): upper southward flow 44000.6 -> 19578.9 m3/s (obs 16,000-21,500); lower northward flow 5900.6 -> 11277.0 m3/s (obs 8,000-12,000); South Sill interface -16.54 m.

Tidal-diode discovery & fix: asymmetric expansion/contraction pumped reversing SF tides to 14,459.6 uS/cm RMSE; symmetrizing u <-> -u cut RMSE to 8500.44 uS/cm (Jersey Point 4334.48 uS/cm).

Coarse 6,800-m San Pablo to 920-m Carquinez 1D width jump damped barotropic flushing relative to C28 (5598.18 uS/cm), showing wide bays belong in C29 off-channel storage.

## Physics

Symmetric headland bend separation (sin^2(d_theta/2)) and constriction/expansion loss dissipate velocity head identically on flood and ebb.

## Prediction

Hits Bosporus upper (19578.9 m3/s) and lower (11277.0 m3/s) ADCP ranges simultaneously; eliminates reversing-tide diode rectification (Jersey Point RMSE 4334.48 uS/cm).

## Decision

Retain tidally symmetric set_geometry_form_drag in crates/fdmr-math/src/layered.rs (#293) and apply area-jump loss only across carved channel throats rather than lumped wide-bay junctions.

## Limitations

Applying Borda-Carnot area-jump loss across coarse lumped bay-to-strait cells damps tidal flushing U_t; apply area-jump loss only on carved channel throats while routing wide bays via off-channel storage (#293, #295).

## Reproduction

python3 tools/validation/strait_map_bend_squeeze_formdrag_c37_20261208/run_c37.py

## Record history

- 2026-12-09 · Pre-registered strait-map-bend-squeeze-formdrag-c37-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for strait-map-bend-squeeze-formdrag-c37-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-map-bend-squeeze-formdrag-c37-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-map-bend-squeeze-formdrag-c37-20261208.json)
