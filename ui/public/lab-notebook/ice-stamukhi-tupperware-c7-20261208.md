# Floating-roof river ice stage jump on winter USGS gauges, Stamukhi under-ice lenses, and Tupperware oil vs PFAS fate (C7)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ice-stamukhi-tupperware-c7-20261208.html) · Rivers: connected storage and managed transfers · 2026-12-08 · completed

Tested 3-tweak floating-roof river ice hydraulics against 246 blind winter days at Red River USGS gauges (05054000 Fargo, 05082500 Grand Forks), alongside under-ice ocean freshwater pancake spreading (#274) and 175-day dual oil/PFAS winter spill fate (#275). Discovered a critical hydraulic-control constraint for #273: at low-head weir-impounded gauges (Fargo Midtown Dam, Grand Forks Riverside Dam), floating ice sinks into the weir pool and displaces water over the fixed crest (measured jump +0.006..+0.042 m), so local normal-depth +0.917*t_ice stage addition over-predicts by +0.73..+0.90 m â€” proving #273 must subtract ice draft inside SaintVenant A_eff(z) so weir backwater and friction reaches both respond physically. Under-ice wind shielding extended coastal freshwater lenses 40x, encapsulated oil delivered a 13.97 ug/L May pulse at 478 miles, and brine exclusion amplified winter PFAS by +25.4%.

## Question

Does local 3-tweak floating-roof normal-depth stage addition predict blind winter stage on Red River USGS gauges (#273), and how strongly do sea-ice wind lids (#274) and ice encapsulation vs. brine exclusion (#275) alter winter plumes and chemical spills?

## Method

Fetched daily/15-min USGS discharge (00060) and stage (00065) for Red River at Fargo (05054000) and Grand Forks (05082500) from Sep 2022 to Mar 2023, calibrating bed Manning n and zero-flow datum on Sep-Nov open water before blind Nov-Mar evaluation.

Simulated a 40-km cross-shore buoyant Arctic river plume (Q = 650 m3/s) across four sea-ice states (9 m/s winter wind open water, landfast ice lid, Stamukhi keel, and spring broken-floe keel-paddle mixing).

Ran a 175-day (Nov-May), 820-km (510-mile) simultaneous 1,000 kg crude-oil floater vs. 1,000 kg dissolved PFAS winter river spill.

## Measured

146 open-water training days and 246 blind winter ice days at USGS 05054000 and 05082500; plume <20 psu cross-shore extent; winter weathered oil loss, 478-mile May breakup oil concentration, and 137-mile drinking-water intake winter PFAS peak.

## Results

At Fargo and Grand Forks (both impounded behind urban low-head dams at 10.5 and 48.1 m3/s winter flow), measured winter stage rose only +0.006 m and +0.042 m; local normal-depth +0.917*t_ice over-predicted stage by +0.734 m and +0.901 m (RMSE 0.776 and 0.927 m).

A landfast sea-ice lid expanded the <20 psu buoyant freshwater pancake from 1.0 km (9 m/s winter wind) to 40.0 km (9.3-11.9 psu), while spring broken-floe keel-paddle turbulence mixed it back out to 1.0 km.

Under-ice oil encapsulation preserved 31.13% of crude oil mass over winter (vs 0.50% ice-blind), generating a 13.97 ug/L May breakup peak 478 miles downstream (0.0 ug/L ice-blind), while brine exclusion boosted winter dissolved PFAS peak by +25.43% (122.5 -> 153.7 ug/L).

## Physics

Crucial boundary-control distinction uncovered for #273 (weir-impounded pool vs friction-controlled reach); under-ice wind-lid freshwater lens protection (40x) and dual Tupperware-oil / brine-excluded-PFAS divergence supported.

## Prediction

Local normal-depth +0.917*t_ice regresses badly on weir-pooled Fargo/Grand Forks gauges (RMSE 0.78-0.93 m vs 0.04-0.05 m), preventing a major production bug by requiring SaintVenant A_eff(z) hydrostatic subtraction instead.

## Decision

Implement #273 strictly via submerged cross-section subtraction A_eff(z) = A(z) - B*min(0.917*t_ice, h) + wetted-roof perimeter inside full backwater SaintVenant (never as an additive normal-depth rating offset); retain #275 encapsulation/exclusion laws.

## Limitations

Tanana River at Nenana (15515500) lacked paired continuous winter discharge + stage in the queried window; friction-controlled non-impounded gravel reaches still need a paired winter backwater SaintVenant gauge check.

In Suite C7-B, the thin 0.36 m under-ice freshwater pancake stayed shallower than the 6.5 m Stamukhi keel sill formula, which mistakenly checked h_up - 0.85*keel_draft (bottom weir) instead of blocking surface lenses shallower than keel_draft (inverted surface dam).

## Reproduction

python3 tools/validation/ice_stamukhi_tupperware_c7_20261208/run_c7.py

## Record history

- 2026-12-08 · Pre-registered ice-stamukhi-tupperware-c7-20261208 prior to execution.
- 2026-12-08 · Completed Red River USGS winter stage check (identifying weir-pool vs normal-depth constraint for #273) and #274/#275 suites.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ice-stamukhi-tupperware-c7-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ice-stamukhi-tupperware-c7-20261208.json)
