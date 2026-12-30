# Which hour do the hydraulic outputs represent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/native-element-time-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

An older stand-alone flood test labelled the second hour as the first. The active network and transport code handle the initial state separately. The new replay uses the corrected timestamps.

## Question

A small replay showed two element rows for two output hours, while an earlier flood study skipped one. Is this a local historical error or a current forecast problem?

## Method

Inventory calls to saint_venant_run in first-party source at the baseline revision. Inspect which returned streams each caller consumes and whether time zero is included for that stream. Audit historical tools separately. Do not change old results or rerun legacy radar validation.

Run a small, deterministic controlled input through the callable native APIs with at least two different output spacings and a fractional final interval. Check against individually stepped water stored and net flow. Compare contrary one-step alignments without calibrating. Test excitation, flat forcing and a second physical block. Separate stream types and do not assert that one convention applies to all.

If a public operational caller uses affected output, add a minimal tested correction only after proving the clock and preserving linked evidence. Otherwise retain current model and record historical warnings and a regression test for the time contract.

## Measured

Count of return rows, elapsed time, differences in water budget and storage for each alignment, callers affected, uncertainty for legacy summaries.

## Results

On a 29-step run sampled every third step, levels, end flows and elements returned nine rows. Channel points returned ten, including the initial state. Hourly sampling of five-minute steps returned two complete hours and three point rows. An incomplete final interval adds no row.

Eight controls matched the individually stepped elements exactly. Skipping the first hourly record on the changing McCormack-Williamson test compared storage 391,019 m³ apart. On the 15-minute test the largest such difference was 368,261 m³. Constant forcing and the unresponsive New Hope block could not distinguish the alternatives. These are synthetic differences, not estimates of observed flood error.

At the registered revision the direct callers outside tests and archived snapshots were the tidal network wrapper and the historical flooded_ground/check.py helper. The latter reads e[1:] even though there is no initial element row. Its daily and peak times require reanalysis, independent of the earlier radar issue. The current wrapper returns the complete element sequence.

The operated Delta pathway records each element after the step. Transport requires exactly one element row per step and one extra initial point row. Four new independent pool tests and the existing native, transport, shadow and flooded-ground suites passed, 43 tests in all. The small flood blocks have no channels, so their point and end-flow checks concern counts only. The existing rectangular-channel test checks those values.

## Physics

Both native APIs return the same storage. A comparison error arose when assigning times to that storage in one historical analysis.

## Prediction

No evidence of the one-hour shift was found on the inspected active path. Correcting an analysis clock does not change forecast skill.

## Decision

Retain the solver. Protect output spacing and timestamps with an analytic regression test. Use the corrected measured-stage study for new checks. Preserve old historical files and exclude their hourly comparisons.

## Limitations

A timestamp error cannot explain all map discrepancies. These tests cannot validate the stage or flux in the real world.

## Reproduction

Run python tools/validation/native_element_time_20261230/clock_test.py against the native extension and compare with clock.json. Run pytest on python/tests/test_native_output_clock.py and test_saint_venant_binding.py, test_shadow.py, test_shadow_transport.py, test_transport_flooded.py and test_flooded_ground.py in the same directory.

At the registered commit inspect crates/fdmr-py/src/lib.rs (output loop), python/fdmr_plugins/tidal_network/__init__.py (simulate), dsm2/operate.py and transport/state.py in that package, and the enumerate call in tools/validation/flooded_ground/check.py. The native loop emits an initial record only for points.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated both native block checks offline. Cross-checked the operational reader and preserved the previous evidence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/native-element-time-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/native-element-time-20261230.json)
