# Can the offshore forecast recover after one velocity component is missing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sea-component-retry-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The runner rejected the missing northward component but counted the file as complete. The repair keeps the last good forecast and lets the next scheduled attempt request the affected input.

## Question

A file can contain every expected hour and still omit northward currents. Does recognizing the failed input at the wet mesh let the next scheduled cycle recover without replacing the last good forecast early?

## Method

Use the 2.1.5 sea runner and the repository synthetic Copernicus toolbox. Reproduce a clock-complete gap across 24 extension hours. Hold a previously published forecast fixed and offer the missing field again on the following cycle. Never read or change a real forecast cache.

Compare the original timestamp check with excluding only the source files responsible for missing wet-node fields. Test currents, salinity, temperature, sea level and multiple independent gaps. Test old files, a missing surface at one wet point, valid land and dry lower cells, repeated failure, elapsed request budgets and normal renewal.

Retain only if the bad cycle leaves the last publication and issue time untouched, healthy input kinds remain reusable, all newly published values are supported, replacement does not shorten the horizon, and a complete retry uses the oldest participating forecast input clock. No zero fill or fabricated clock. No change to scientifically valid columns.

## Measured

Count subset requests, rejected files, stored timestamps, served times and failures against the original runner. Require all existing synthetic sea and refresh tests to pass.

## Results

The eight recovery tests all failed against the original 2.1.5 sea module. On the candidate all eight passed, alongside 71 other sea and coastal tests.

After three blocked attempts and an expired fetch budget, one healthy currents request restored all 49 hours on the generated mesh. The issue stayed at hour 9, the oldest contributing forecast input, even though the successful retry occurred at hour 14.

The first extension fixture removed northward velocity from both the original span and the extension. The runner correctly requested both spans. We retained that case, corrected the expected request extent and added the intended extension-only case. Both passed.

## Physics

Missing northward velocity cannot be inferred from eastward velocity. Only a nonfinite field at a supported wet node triggers this retry. Depth averaging and dry bottom levels are unchanged.

## Prediction

This checks forecast delivery. No current forecast was compared with the ocean.

## Decision

Retain the input retry in the local candidate. Recheck provider availability after deployment. This change cannot repair a provider outage.

## Limitations

The original incident motivated the test. This controlled replay uses generated fields and a fixed clock. It cannot establish provider availability, ocean accuracy or real-time forecast skill. No protected data or future measurements are used.

## Reproduction

From a checkout containing the 2.1.5 commit, run python tools/validation/sea_component_retry_20261230/control.py with the local Python package available. Expect eight failures on the old runner.

Run python -m pytest -q python/tests/test_sea*.py python/tests/test_coast*.py on the new source. The receipt records the inputs and original fixture hash.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Seven original checks exposed the clock-only cache gap. Six passed with the new logic. The remaining test corrupted both files while expecting a single-file recovery. Split those cases, preserving the earlier two-file challenge.
- 2026-12-30 · Compared the expanded eight cases with the untouched 2.1.5 runner. All 79 candidate tests passed. Retained the repair locally.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sea-component-retry-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sea-component-retry-20261230.json)
