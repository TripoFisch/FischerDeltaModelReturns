# Can readers identify a delayed offshore forecast and the source of Delta water quality?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-provenance-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The map showed the regional update even when offshore currents came from an older issue. The new warning uses the linked offshore clock. Delta labels now distinguish Sturgeon estimates from other data sources.

## Question

Does the published index preserve enough information to distinguish an older sea update from the main forecast, and does the map describe the solver that actually supplied each quantity?

## Method

Trace the issue status and time through the region index and viewer. Exercise an older offshore component, a missing component, a different issue, an unparseable clock, a clean issue and a legacy index. Display only controlled text with validated public timestamps.

Trace Delta temperature, sediment and X2 across both solver selections before editing the explanations. Verify the built interface and its contract in a browser. Preserve numeric output.

## Measured

Correct source and time, absence of raw problem messages, compatibility with older data, tests and production build.

## Results

The issue writer reports stale linked reaches and keeps their own timestamps. The previous map never consulted this status. In the delayed fixture the header showed 29 December at 22:00 UTC while the regional issue was 30 December at 11:00 UTC.

Six Chromium cases covered a delayed sea, absent sea, invalid time, an unrelated problem, a healthy issue and an older index. The collapsed header kept its warning indicator. The test diagnostic never appeared in the page.

The public Bay map selects Sturgeon. Its quality field metadata distinguishes surface heat exchange and fine sediment from the comparison run. The salt front uses the selected channel conductance. We corrected the explanations without modifying fields.

All 83 viewer tests passed. Svelte diagnostics were clean, the viewer built and the contract check found no issues across 41 blocks and 165 ports.

## Physics

The forecast timestamp describes which flow field the map uses. It is independent of the regional refresh time.

## Prediction

These tests check the data source and what the viewer reports. No improvement in forecast error is claimed.

## Decision

Keep the warning and the revised Delta explanations. Check the complete maps at deployment.

## Limitations

Browser cases use local synthetic indexes and deliberately stop before geometry loads. They cannot verify upstream recovery or full live map playback.

## Reproduction

From ui, run the test, check and build scripts. From the repository root run python -I tools/check_contract.py --check and python tools/validation/forecast_provenance_20261230/header.py with Playwright and Chromium.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Checked the published clocks and field provenance. Replayed the six browser cases after moving the messages to the shared text catalogue and closing the intercepted requests explicitly.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-provenance-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-provenance-20261230.json)
