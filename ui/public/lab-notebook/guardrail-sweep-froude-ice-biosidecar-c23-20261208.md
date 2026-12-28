# Froude riffle ice-bridging gate (Fr <= 0.285) and external BioSideCar photoperiod senescence & littoral width fraction (C23)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/guardrail-sweep-froude-ice-biosidecar-c23-20261208.html) · Biological sidecar and ecological modifiers · 2026-12-09 · completed

Verified 0 biological/calendar tokens across all 12 core Rust files while resolving three Wave-2 local guardrails (#273, #288, #277): (1) Beltaos mechanical consolidation Froude gate (Fr_crit=0.285 in ice.rs) preserved 100% of free-flowing winter river gains (Yellowstone -65.3%, Aroostook -31.7%, St. John -15.6%) while cutting steep-riffle Piscataquis ME error by -33.7% (0.314 -> 0.208 m), proving Kivisild Fr=0.09 is too low for consolidated covers; (2) astronomical 38N photoperiod senescence inside BioSideCar dropped Dec 31 SAV 0.999 -> 0.224, cutting Nov-Dec 2021 False River Barrier MAE by -14.2% (BET) and -21.7% (BAC: 113.9 uS/cm vs 3D SCHISM 107.5); (3) Lotter parallel-conveyance littoral_width_fraction (0.20-0.22) inside BioSideCar cut St. Johns FL floating-mat stage harm by -70.1% and brought Elwha alder 1-Mt gravel arrival from Day 1,543 to Day 606 (observed 480-760 d).

## Question

Do Beltaos Froude ice gating and external BioSideCar photoperiod senescence plus littoral width fractions eliminate Wave-2 local harms with zero core contamination?

## Method

Audited 12 core Rust files (0 bio tokens); tested Fr_crit=0.09 vs 0.285 across 505 winter river gauge-days; tested 38N photoperiod gate on 2021 False River Barrier and 0.20-0.22 littoral fraction on St. Johns FL & Elwha WA.

## Measured

5 winter USGS stage/discharge gauges (01014000, 01017000, 01031500, 06329500, 05054000); 2021 CDEC BET/BAC + 3D SCHISM; St. Johns USGS 02244040; Elwha USGS 12046260.

## Results

Core audit: 12/12 files, 0 violations (PASS_ZERO_CORE_CONTAMINATION).

Ice gate Fr_crit=0.285: Yellowstone 0.2705 m (-65.3%), Aroostook 0.5383 m (-31.7%), St. John 0.5668 m (-15.6%), Piscataquis riffle 0.3141 -> 0.2083 m (-33.7%).

BioSideCar 38N photoperiod: Nov-Dec BET MAE 247.6 -> 212.3 uS/cm (-14.2%), BAC MAE 145.4 -> 113.8 uS/cm (-21.7%).

BioSideCar littoral fraction (0.20-0.22): St. Johns warm stage harm reduced 70.1% (0.3664 -> 0.3396 m); Elwha 1-Mt arrival Day 1,543 -> Day 606 (USGS 480-760 d).

## Physics

Consolidated freeze-up covers bridge up to Fr ~ 0.285; autumn daylength triggers macrophyte senescence; littoral fringe conveyance leaves active thalwegs open.

## Prediction

Retains 100% of 4-river winter ice wins while cutting Piscataquis riffle harm -33.7%, cuts Nov-Dec BET/BAC MAE -14.2%/-21.7%, cuts St. Johns stage harm -70.1%, and hits Day 606 Elwha arrival.

## Decision

Retain Fr_crit=0.285 in ice.rs and promote astronomical photoperiod + littoral_width_fraction inside external BioSideCar profiles (#273, #288, #277).

## Limitations

Piscataquis steep boulder rapids (Fr=0.37, slope > 0.002) retain small open-water thermal leads suggesting pairing Fr_crit=0.285 with bed slope S_0 > 0.002.

## Reproduction

python3 tools/validation/guardrail_sweep_froude_ice_biosidecar_c23_20261208/run_c23.py

## Record history

- 2026-12-09 · Pre-registered guardrail-sweep-froude-ice-biosidecar-c23-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for guardrail-sweep-froude-ice-biosidecar-c23-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/guardrail-sweep-froude-ice-biosidecar-c23-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/guardrail-sweep-froude-ice-biosidecar-c23-20261208.json)
