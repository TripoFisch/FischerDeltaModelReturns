# Columbia Bar shoaling, 1D wave-action current coupling, and v3 dipole plume return (C3)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/columbia-barwaves-plume-c3-20261208.html) · Bay and coastal interfaces · 2026-12-08 · completed

Tested offshore-to-bar wave transformation between NDBC 46029 (140 m) and NDBC 46243 Clatsop Spit (21 m) over 1,418 hourly pairs (Nov-Dec 2026) coupled to Sturgeon Columbia 1D Saint-Venant currents, alongside a 16-regime v3 dipole mouth plume return sweep. Linear dispersion shoaling + depth-limited breaking (gamma_b = 0.55) cuts blind held-out Hs RMSE by 25.8% (0.5370 -> 0.3982 m), whereas adding collinear 1D cross-section-averaged Q/A wave-action current steepening improves peak-flood de-steepening (0.3760 -> 0.3729 m) but slightly harms peak-ebb RMSE at 21 m (0.4239 -> 0.4266 m) without directional wave-jet projection and surface-jet concentration.

## Question

Does coupling Sturgeon's live 1D Columbia mouth Saint-Venant velocity into 1D wave-action conservation improve nearshore bar wave height predictions at NDBC 46243 (Clatsop Spit, 21 m) beyond depth shoaling and breaking (#263), and how strongly does the sub-millisecond v3 self-propelling mouth dipole alter next-flood plume return across Columbia discharge and shelf-current regimes (#256, #261)?

## Method

Fetched 30 days of live hourly NDBC spectra/standard meteorological records (2026-11-08T20:00Z to 2026-12-08T20:00Z, 1,418 matched pairs) from offshore buoy 46029 (140 m depth) and bar-approach buoy 46243 / CDIP 162 Clatsop Spit (21 m depth), and drove Sturgeon's live Columbia + Willamette Saint-Venant network (manning = 0.024 from C1-D) over the matching window.

Split the 1,418 paired hours chronologically 50/50 into calibration Cohort A (709 pairs) and blind held-out Cohort B (709 pairs), comparing four arms: (1) raw offshore 46029 Hs, (2) linear dispersion shoaling + depth-limited breaking (gamma_b = 0.55, zero current), (3) zero-fit collinear 1D wave-action conservation E/(sigma) with alpha_jet = 1.0 * U_mouth, and (4) Cohort-A calibrated alpha_jet = 0.4.

Swept 16 Columbia mouth plume regimes (Q_river in 2,500..12,000 m3/s x alongshore V_shelf in -0.45..+0.45 m/s) comparing next-flood estuarine return fraction under a 1D reversing pipe against the analytical v3 Wells-van Heijst self-propelling dipole.

## Measured

Blind Cohort B Hs RMSE, MAE, mean bias, and Willmott d across all 709 hours and stratified by Sturgeon tidal phase (peak ebb top 30%, slack middle 40%, peak flood bottom 30%), plus empirical observed Hs(46243)/Hs(46029) phase ratios.

Wall-clock runtime and next-flood return fraction across all 16 river-discharge x shelf-crossflow regimes for Suite C3-B.

## Results

Observed Hs(46243)/Hs(46029) confirms a real empirical tidal modulation (0.8969 on peak ebb vs. 0.8749 at slack and 0.8799 on peak flood). 1D shoaling + depth breaking (gamma_b = 0.55) cuts blind Cohort B Hs RMSE by 25.8% vs. raw offshore 46029 (0.5370 -> 0.3982 m, MAE 0.4474 -> 0.3188 m, bias +0.3925 -> +0.0701 m, Willmott 0.9564 -> 0.9714).

Adding collinear 1D cross-section-averaged Saint-Venant velocity improves blind peak-flood Hs RMSE (0.3760 -> 0.3729 m, bias +0.0730 -> -0.0081 m), but slightly degrades blind peak-ebb RMSE (0.4239 -> 0.4266 m calibrated, 0.4471 m zero-fit) and overall Cohort B RMSE (0.3982 -> 0.3991 m).

Across 16 Columbia river x shelf-current regimes evaluated in 0.2 ms total, the v3 self-propelling dipole + crossflow reduces next-flood freshwater return from 72.9%-93.7% (naive 1D reversal) to 35.4%-59.5%, with +/-2.8 to +/-9.4 deg coastal deflection.

## Physics

Shoaling + depth breaking verified (-25.8% blind RMSE); 1D Q/A collinear wave-action shows limits at 21 m off-axis buoy without directional cos(theta) projection and 2-layer surface-jet velocity; v3 dipole physically separates return (35-59% vs 73-94%).

## Prediction

Blind 709-hour Cohort B Hs RMSE cut from 0.5370 m (raw 46029) to 0.3982 m (shoaling+breaking, Willmott 0.9714); collinear 1D Q/A wave-action scores 0.3991 m overall (better on flood 0.3729 m, worse on ebb 0.4266 m).

## Decision

Promote 1D dispersion shoaling + depth-limited breaking (gamma_b = 0.55) for #263 offshore-to-bar wave transformation; hold back collinear 1D Q/A current steepening until directional wave-current projection cos(theta_w - theta_j) and jetty-crest surface-jet velocity scaling are included.

## Limitations

Buoy 46243 sits in 21 m water off Clatsop Spit south/seaward of the main 12-15 m North/South Jetty bar sill, while 1D Saint-Venant Q/A velocity (-0.365 to +0.554 m/s) averages across the entire mouth cross-section rather than resolving the 1.5-2.5 m/s surface ebb jet core.

Collinear 1D wave-action omits directional wave-current projection cos(theta_wave - theta_jet), refraction around Clatsop Spit, and steepness-induced whitecapping dissipation under 3.2-3.5 m winter swells.

Suite C3-B plume return fractions are diagnostic kinematic streamfunction integrations pending 20,000-parcel depth-sheared validation in C9.

## Reproduction

python3 tools/validation/columbia_barwaves_plume/run_c3.py

## Record history

- 2026-12-08 · Pre-registered Campaign C3 before inspecting Cohort B held-out Clatsop Spit wave metrics.
- 2026-12-08 · Completed 1,418-pair NDBC 46029->46243 evaluation and 16-regime v3 dipole sweep; recorded shoaling gain and 1D collinear wave-action limits.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/columbia-barwaves-plume-c3-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/columbia-barwaves-plume-c3-20261208.json)
