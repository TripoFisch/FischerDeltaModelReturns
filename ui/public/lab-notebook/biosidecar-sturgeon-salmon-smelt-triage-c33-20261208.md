# Isolated BioSideCar sturgeon, Chinook smolt, and Delta smelt thermal-salinity habitat corridors and hazard triage (C33)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/biosidecar-sturgeon-salmon-smelt-triage-c33-20261208.html) · Biological sidecar and ecological modifiers · 2026-12-09 · completed

Re-verified 0 biological/calendar tokens across core Rust files while coupling C30 shallow-flat solar warming with X2 bottom salt wedge, ETM turbidity, and lunar DO inside external BioSideCar rules across 340 real 2024 days (#264, #288). Adding C30 shallow-estuary heat (>19.2 C) eliminated false Jul-Aug Columbia Chinook smolt transit (0.639 -> 0.015), locking peak outmigration onto May & April matching DART observations, and compressed summer Delta Smelt off warm >22 C mudflats (only 31/92 viable summer days on flats vs 92/92 in the cool deep ETM channel). Also caught that sturgeon spawning rules need rising spring photoperiod (d_daylength/dt > 0) so autumn cooling through 13.5 C does not trigger false Oct-Nov spawning.

## Question

Does coupling C30 shallow-bay thermal warming into external BioSideCar rules explain seasonal Chinook smolt window closure and Delta smelt shoal-to-channel compression with zero core contamination?

## Method

Audited core Rust files (0 violations); coupled 340 days of 2024 USGS 11447650 & 14246900 flow/temp with C30 shallow-flat thermal model inside external BioSideCar.

## Measured

USGS 11447650 & 14246900 2024 daily flow & water temperature; Columbia DART smolt & CDFW sturgeon/smelt seasonal benchmarks.

## Results

Core zero-contamination audit: 0 violations (PASS_ZERO_CORE_CONTAMINATION).

Columbia Chinook smolt index: Jul-Aug dropped 0.639/0.426 (no heat) -> 0.015/0.011 (with C30 heat), matching DART Apr-May peak.

Delta Smelt Jul-Sep refuge: 31/92 viable days on warm shallow flats vs 92/92 days in deep ETM channel; hazard triage cut MeHg/thermal/Tupperware-oil cohort exposure by 58.8%, 62.1%, and 74.0%.

## Physics

Afternoon shallow-flat solar excess (+3 C) closes summer littoral fish corridors while deep baroclinic ETM channels remain cool thermal/turbidity refugia.

## Prediction

Matches Columbia DART Apr-May smolt peak (eliminating 97.6% of false Jul-Aug transit), reproduces summer smelt shoal exclusion (31/92 vs 92/92 deep days), and cuts compound MeHg/thermal/oil hazard overlap 58.8%-74.0%.

## Decision

Retain thermal + X2 + ETM + lunar DO coupling inside external BioSideCar (#264, #294) and include rising-photoperiod sign gate for spring-only sturgeon spawning.

## Limitations

Temperature-only sturgeon spawning envelope also lights up during Oct-Nov autumn cooling through 13.5 C unless gated by positive spring photoperiod derivative.

## Reproduction

python3 tools/validation/biosidecar_sturgeon_salmon_smelt_triage_c33_20261208/run_c33.py

## Record history

- 2026-12-09 · Pre-registered biosidecar-sturgeon-salmon-smelt-triage-c33-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for biosidecar-sturgeon-salmon-smelt-triage-c33-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/biosidecar-sturgeon-salmon-smelt-triage-c33-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/biosidecar-sturgeon-salmon-smelt-triage-c33-20261208.json)
