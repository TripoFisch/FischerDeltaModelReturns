# Can the model reduce storage error without sacrificing the exchanged volume or surface after rounding?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/storage-export-guard-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Building the area table at its final rounded elevations preserved substantially more of the recorded bed volume at four sites. Three other sites needed their original tables to avoid worse errors in tidal exchange.

## Question

Can a geometry-only table fitted to the actual input precision retain the best volume gains, including over small tidal stage changes?

## Method

Freeze the public survey set and current serialization. Treat the rounded levels as the real knots before fitting. Solve two alternatives with no survey names or forecast values. First minimize the maximum volume error at sampled bed and table levels with a surface constraint on both sides of every bed jump and a half-unit rounding margin in exported area. Second minimize the maximum of volume error and error of the local slope of the volume curve on uniform subintervals. Keep the volume objective and area constraints in both. No change in row count or end elevations. Test multiple distinct slopes using fixed vertical scales, not local tidal records.

Measure on the exact prior benchmark after exporting. Independently check volume extrema at bed grades, interpolation knots and crossings of the true and interpolated area within every open interval. Include shallows. Preserve raw and exported results, with a guard that the final serialized per-site maximum area, volume and typical swing errors must not increase even if the median improves. Include an explicit fallback to the original table at a site whenever a fixed method violates those guards. Compare universal and fallback outcomes separately.

If neither fixed proposal succeeds automatically, retain it for further scientific tests only. Demonstrate the amount and distribution of the fallback explicitly. Reject any hydraulic promotion until the installed source type, interface and coupling are validated in separate tests. No online optimization or operating input revisions.

## Measured

Table widths, actual precision, median site gains, maximum volume and area, exact extrema, shallow errors, exchanged volume and skipped cases.

## Results

At McCormack-Williamson the worst error fell from 20,183 to 1,035 m³. The same rule also passed at West of Snodgrass, Franks Tract and Little Franks Tract. At New Hope, Clifton Court and Mildred it worsened how much water a small change of level exchanged. The fallback retained their original tables.

Across the seven sites, including the three fallbacks, the median mean storage discrepancy fell from 0.1460% to 0.0271% of capacity. The largest absolute discrepancy across sites fell from 105,168 to 28,858 m³. The median exchange discrepancy fell from 0.1546% to 0.0996% of the full-area swing.

There was still a tradeoff. In the lowest tenth of each site's elevation range the median mean error rose from 435 to 557 m³. Explicitly limiting local slope error protected only two sites without fallback and raised that shallow median to 690 m³.

Each exported table was checked at every bed and table level and at interior crossings of the area curves, where the volume discrepancy can reach an extremum. Both sets of outputs matched on repeat. Neither method increased maximum area error after applying its fallback.

## Physics

Applying the rounding before fitting protects the actual file format. The area margin accounts for the final rounding of a reported acre value. Guarding the full interval does not independently protect shallow operating levels.

## Prediction

Only the already stored bed geometry was used. Neither time series nor weather predictions entered the fit. Any improvement in real forecasts still needs hydraulic and observational tests.

## Decision

Keep both as research tools. Test the volume-first candidate with the actual gate calculation, and retain the original geometry whenever a compression guard fails. No regional inputs were edited.

## Limitations

An explicitly guarded fallback is a compression method using known geometry. It does not validate rainfall, the tide phase or an unobserved flood, and cannot be presented as independent forecast skill.

## Reproduction

Include tools/validation/surveyed_storage_20261230 and tools/validation/storage_volume_bounds_20261230 on the project Python search path. Reproduce survey.json and minimax.json from those studies. Run python tools/validation/storage_export_guard_20261230/guard.py twice, comparing with guard.json.

For each method, exported describes the proposed rows before fallback. Guarded reports the retained table, and fallback names the failed comparisons.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · The two earlier controls reproduced before the paired trials. Retained the increase in shallow errors as a separate limitation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/storage-export-guard-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/storage-export-guard-20261230.json)
