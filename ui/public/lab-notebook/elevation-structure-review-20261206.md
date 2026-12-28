# Water levels, river structures and retained pollution: code audit and work program

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/elevation-structure-review-20261206.html) · Whole-system quality assessment · 2026-12-06 · completed

A completed capability audit organizes the next work into three focused issues. The proposed physics and cross-region acceptance cases have not yet been implemented or passed.

## Question

How can elevation, hydraulic structures and sinking pollutants become consistent checks and processes across rivers, Delta, Bay and coastal ocean?

## Method

Inspect the shared quantity contract, SWOT adapter, river fields, flood geometry, weir laws and transport phase/storage code at the recorded baseline.

Separate demonstrated capabilities from assumptions and missing processes; link the new work to existing pool-volume, operations, initialization and validation issues.

Define an ordered program with the same observation metadata, conservation ledgers and acceptance families across Sacramento, Rhine–Meuse and Columbia/Willamette, plus floodplain and coastal interfaces.

## Measured

Code capabilities and missing metadata/processes, not new physical observations or model skill.

Existing issue overlap, implementation seams and the evidence required to accept each proposed change.

## Results

The shared contract already contains level, bed level, energy head and flux quantities. Extend it rather than create a separate Bay elevation system.

SWOT ingestion includes width and water-surface elevation, but the published check is a median-width comparison. Pass-time level/slope checks need retained datum, uncertainty and quality metadata.

Weir discharge laws exist. They do not establish local turbulent mixing or pollutant trapping. Network pools can settle and bury sediment-bound material but currently have no pool scour process; the Bay/coast mesh has no sediment-bound bed compartment.

Issue #254 owns shared elevation and geometry checks; #256 owns independent acoustic-current evidence; #255 owns structure mixing, finite bed storage and flood resuspension. Existing #200 and #212 retain pool-volume and balanced-initialization ownership.

## Physics

The audit identifies real missing capabilities and defines their physical tests. It does not validate a new hydraulic or sediment law.

## Prediction

No predictive improvement is claimed. Physical consistency and same-support observational skill must be reported separately for future candidates.

## Decision

Start with passive, datum-aware observations and geometry checks. Then close storage and water budgets, test balanced initialization, and add structure/bed processes with independent deposition and re-release evidence. Acoustic intake can proceed in parallel. Keep failed coastal-current candidates out of production.

## Limitations

This is a completed code review and work plan, not a completed implementation or validation of the proposed processes.

A water-level gradient alone does not determine velocity without inertia, friction, geometry and boundary conditions. A conservative correction does not prove the original field's absolute water budget.

Dissolved dye, floating material, settling solids and dense liquids require distinct supported transport laws. Lower water-column concentration is not proof that stored pollution has disappeared.

The cross-region matrix lists required cases, not a claim that all observations have been acquired. Actual sites, events and numeric tolerances must be frozen before scoring.

## Reproduction

Read the linked implementation program, which provides source-file links, issue ownership and regression requirements for each capability.

Inspect the recorded baseline and compare later implementations against the stated gaps. Preserve observed and estimated quantities, old geometry, exclusions and failed cases.

## Record history

- 2026-12-06 · Completed source audit and consolidated the user discussion into issues #254–#256, linked existing work and an ordered implementation/test program. No runtime change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/elevation-structure-review-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/elevation-structure-review-20261206.json)
