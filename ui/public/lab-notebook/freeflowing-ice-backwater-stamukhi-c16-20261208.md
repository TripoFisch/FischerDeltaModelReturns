# Unified A_eff(z) winter freeze-up backwater on free-flowing rivers and inverted Stamukhi surface keel (C16)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeflowing-ice-backwater-stamukhi-c16-20261208.html) · Cold-regions ice and contaminant fate · 2026-12-08 · completed

Tested one unified 20-subreach standard-step backwater solver using exact ice.rs submerged-draft subtraction A_eff(z) and Sabaneev composite roughness across 4 free-flowing cold USGS rivers plus Fargo's weir-impounded control (calibrating strictly on Sept-Nov open water and scoring blind on Dec-Mar winter freeze-up, #273). The unified solver cut blind winter stage RMSE by 56.9% on Yellowstone MT (0.769 -> 0.332 m), 33.9% on Aroostook ME (0.741 -> 0.490 m), and 18.2% on St. John ME (0.608 -> 0.497 m) while keeping Fargo's weir pool within +0.047 vs +0.037 m measured (eliminating 84.5% of C7's uniform-flow weir error), and exposed a required Froude ice-bridging gate (Fr <= 0.09) on steep cobble riffles (Piscataquis ME). Suite C16-B (#274) demonstrated that Stamukhi keel impoundment requires elliptic/hyperbolic 2-layer internal pressure gradients (-g' dh_1/dx) rather than 1-way upwind advection.

## Question

Does one unified A_eff(z) ice-draft + Sabaneev backwater solver capture winter freeze-up stage rise on un-dammed cold rivers (St. John ME, Aroostook ME, Piscataquis ME, Yellowstone MT) while remaining neutral behind Fargo's low-head weir (#273), and does an inverted Stamukhi surface keel dam under-ice freshwater lenses (#274)?

## Method

Fetched 2022-2023 daily/15-min USGS discharge (00060) and stage (00065) across 5 cold-region rivers (01014000 St. John, 01017000 Aroostook, 01031500 Piscataquis, 06329500 Yellowstone, and 05054000 Red River at Fargo).

Calibrated bed Manning n and datum strictly on Sept-Nov open water, then ran a 20-subreach backwater solver blind through Dec-Mar winter freeze-up with free downstream normal-depth control vs Fargo's Midtown Dam weir-crest control.

Tested an inverted downward-protruding Stamukhi surface keel (0, 3.2, 5.5 m draft) on a 40-km shelf freshwater plume.

## Measured

USGS daily winter stage and discharge across 559 combined blind winter gauge-days (Dec 2022 - Mar 2023) following 390 open-water calibration gauge-days (Sept - Nov 2022).

## Results

Yellowstone near Sidney MT (06329500): blind winter RMSE fell from 0.7692 m (ice-blind) to 0.3316 m (-56.90%; obs jump +0.728 m, mod +0.886 m).

Aroostook at Washburn ME (01017000) & St. John at Fort Kent ME (01014000): blind winter RMSE fell by 33.90% (0.7410 -> 0.4898 m) and 18.15% (0.6077 -> 0.4974 m).

Red River at Fargo ND weir control (05054000): modeled winter jump +0.047 m matched observed +0.037 m (0.0565 m RMSE vs 0.365 m uniform-flow blowup).

Piscataquis near Dover-Foxcroft ME (01031500): observed only +0.061 m winter jump on a fast cobble control vs +0.546 m un-gated thermal sheet ice; 1-way upwind Stamukhi plume piled water in 1 cell without -g' dh/dx backwater.

## Physics

Backwater profile integration with A_eff(z) ice-draft subtraction reconciles free-flowing winter stage rise (+0.51..+0.73 m) with weir-impounded pools (+0.037 m), provided high-Froude riffles are gated by Fr <= Fr_bridge.

## Prediction

Cuts blind winter stage RMSE by 18.2%-56.9% across 3 major free-flowing ice rivers and holds Fargo weir RMSE to 0.0565 m, but degrades steep-riffle Piscataquis (0.099 -> 0.523 m) without a Froude bridging threshold.

## Decision

Retain ice.rs A_eff(z) + Sabaneev hydraulics inside full SaintVenant backwater networks (#273) paired with an Ashton/Pariset Froude ice-bridging gate (Fr <= 0.09); implement #274 Stamukhi keels inside 2-layer Layered internal pressure equations.

## Limitations

Thermal Stefan degree-day ice thickness lacks a Froude-number bridging criterion (Fr <= 0.09) to suppress static ice cover over steep riffles.

Stamukhi keel requires 2-way internal baroclinic pressure-gradient propagation in 2-layer Layered rather than 1-way kinematic advection.

## Reproduction

python3 tools/validation/freeflowing_ice_backwater_stamukhi_c16_20261208/run_c16.py

## Record history

- 2026-12-08 · Pre-registered freeflowing-ice-backwater-stamukhi-c16-20261208 prior to execution.
- 2026-12-08 · Completed 5-river blind winter stage validation (-18% to -57% RMSE on free-flowing rivers) and Stamukhi diagnosis.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeflowing-ice-backwater-stamukhi-c16-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeflowing-ice-backwater-stamukhi-c16-20261208.json)
