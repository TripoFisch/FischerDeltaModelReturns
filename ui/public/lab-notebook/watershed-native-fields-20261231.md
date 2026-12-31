# Can every reach use the same Sturgeon field interface without changing the water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-native-fields-20261231.html) · Coupling and restart · 2026-12-31 · completed

A common Sturgeon interface preserved every recorded value and missing sample across the 19 reaches. An isolated change affected only the two chosen Bay nodes. Both versions opened in the browser.

## Question

Can one interface retain the issued forecasts and isolate a different calculation to selected wet cells?

## Method

Frozen control is the published 20261231T0115Z San Francisco Bay–Delta cycle, including the reference and Sturgeon versions. The source baseline is 5cd053e6479aef86836969e7e7980d6aa7c16502. No new observations, calibration, replays of weather or held-out evaluation are used.

Index every reach and native time support. Preserve field order, units, layers, geometry and masks. Read the prescribed carrier through the cell interface and compare the emitted identity files byte for byte. Keep physical connectivity, field provenance, hydraulic coupling and display masks distinct.

Exercise an explicitly selected local calculation on a small wet subset. Require every other value, dry and missing mask, cell identity and prescribed field to remain unchanged. Test bad geometry, invalid edits and missing coverage. Any misaligned field, silent extrapolation or off-subset change blocks adoption.

## Measured

Verified a SHA-256 digest for every field file and ancillary file. Compared decoded dimensions, timestamps, column names, units, values and missing masks with the independent Rust reader. Removed only the added native_fields key when comparing index documents. Checked the 18 connections and individual supports, including the shared Bay and ocean edges.

Exchanged two recorded bed salinities in a private copy of one Sturgeon forecast frame at 01:00 UTC on 31 December 2026. Required the entire file to match the corresponding two-code permutation. Rechecked the source after the edit.

Loaded both versions in private Chromium using the shipped web worker and WebAssembly. Requested a second frame one hour after the first. The browser used local files with no live site requests.

## Results

Both versions retained all 19 reaches and 18 connections. The two Delta grids contained 551 and 553 channel elements. The Bay and ocean meshes shared 66 geometrically coincident edges. We found no differences in the 1,104 reference files or 1,076 Sturgeon files under the identity rule. The 69 ancillary files also matched.

The decoder reproduced all 165,537,052 reference sample slots, including 3,997,968 missing values, and 327,194,012 Sturgeon slots, including 65,177,712 missing values. The Sturgeon run has different storage support. Missing slot totals across the two grids do not measure forecast skill.

Only zero-based slots 3700 and 4084 in layer 2 of the Sturgeon Bay salinity field changed in the exchange test. The control, reference version and remaining samples were preserved. Every site, time and layer kept its original missing mask.

Chromium loaded the main river, 14 additional river reaches, two networks and two meshes in both versions and advanced the simulation one hour. All 25 Python checks passed across the adapter and two existing field reader test files.

## Physics

The tested control carries the original field through each time step. The Delta uses its own grid in each model. The lower Bay and coast still rely on NOAA fields and extensions. An unchanged output checks the plumbing only.

## Prediction

This test holds the water fields fixed, so it cannot show a gain in forecast accuracy.

## Decision

Retain the prescribed field interface for packaging and further experiments. Require separate hydraulic and observation tests before promoting a new physical calculation in any cell. This test ran only in private staging.

## Limitations

The existing geometry is the source for cell identifiers. The interface cannot recover finer NOAA cells or survey datums absent from the original package. The canals in this issue carry the reference model's export flows. Parcel connections do not by themselves prove coupled water and salt balances.

The Bay wind data cover 382 hourly samples and stop at 21:00 UTC on 1 January. The flow field continues beyond that point. The interface reports an absent wind sample when asked for the next hour. No observations were invented to extend the record.

The two-node exchange tests code isolation only. It makes no claim about conservation of mass or salt, which require control volumes and a physical flux law. Experimental overlays preserve original ancillary diagnostics and must stay out of public forecasts and scores.

Only one archived issue was examined. The browser test exercised its compute worker and both field versions. It did not assess map styling, shoreline fit, or the accuracy of forecasts at gauges.

## Reproduction

Use the original unmodified 20261231T0115Z cycle and 5cd053e6479aef86836969e7e7980d6aa7c16502 viewer build. Complete reproduction requires those archived inputs. Synthetic tests can be run without them.

With the project Python packages installed, run python tools/validation/watershed_native_fields_20261231/audit.py SOURCE NEW_RECEIPT on a copy of the archive. The generated receipt must match the linked one. Run browser.py SOURCE VIEWER_ZIP --chromium CHROMIUM with Playwright installed.

Browser worker SHA-256 was 9107e73e230969df478d94003e849291c994868216e7d1a60eac0df41e57f802. WebAssembly SHA-256 was f87757a9f410a68615491f97f7638bc6ecee4b2aceae1deb37cbb7b5d6fb3421.

## Record history

- 2026-12-31 · Registered the prescribed-field identity and mixed-cell isolation checks before inspecting the archived cycle.
- 2026-12-31 · Finished the frozen issue comparison, targeted exchange, synthetic regression tests and private browser checks. Accepted the carrier interface only. Retained the original physical calculation.
- 2026-12-31 · Verified the optional --native-fields publication path on both versions of issue 20261231T0115Z. All 2,180 field files remained physically identical, and every existing index property was preserved. Thirty-nine native and publication tests passed, including refusal of an unidentified field before activation. This confirms an unchanged forecast can be carried through the new cells. It does not establish a gain in accuracy.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-native-fields-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-native-fields-20261231.json)
