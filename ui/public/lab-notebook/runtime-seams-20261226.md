# Can the installed solver load every module?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/runtime-seams-20261226.html) · Whole-system quality assessment · 2026-12-26 · completed

The original package omitted 11 biology and ROMS modules. Seven groups of circular Python imports were separated. The final scan found no cycles in 216 Python modules or 55 runtime TypeScript and Svelte files.

## Question

Does testing from the source tree conceal missing wheel contents or circular imports?

## Method

Inspect the wheel separately and scan imports, including function-local imports, across the runtime. Review 351bd629 and afc0af14.

## Measured

See the measured quantities, checks and units in the result and attached evidence.

## Results

The original package omitted 11 biology and ROMS modules. Seven groups of circular Python imports were separated. The final scan found no cycles in 216 Python modules or 55 runtime TypeScript and Svelte files.

## Physics

This check isolates the stated mechanism or implementation. Other processes are held outside its scope.

## Prediction

No independent forecast skill is inferred.

## Decision

Keep nested package discovery, import checks and release wheel verification.

## Limitations

A static dependency scan does not test the numerical solution.

## Reproduction

Use the linked report and checks for the specified revision. The retained source is an audit trail. Exact input files and the original browser session may be unavailable.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/runtime-seams-20261226.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/runtime-seams-20261226.json)
