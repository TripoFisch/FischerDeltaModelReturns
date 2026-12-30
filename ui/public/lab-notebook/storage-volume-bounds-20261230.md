# Can we hold the volume error down everywhere instead of improving the average only?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/storage-volume-bounds-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A table chosen to limit the worst volume discrepancy cut the median storage error by 88%, but rounding to the input format broke the area guard at six of seven sites.

## Question

Centering an elevation step reduced average error at every surveyed site but increased the worst storage error for two. Can a physically constrained table prevent those local losses?

## Method

Keep measured geometry, area endpoints, row counts, vertical coordinates and the 49-row input ceiling fixed. Fit table areas to the known volume integral only. No site names, observed water levels, forecast scores or guessed tide enter table construction. Test two portable alternatives. First restrict centered areas to a single interpolation with the current table optimized for the largest absolute storage error. Then solve for monotone knot areas minimizing the maximum such error subject to non-increasing worst surface error and preserved endpoints.

Construct both candidates from bed elevations and table levels alone. Evaluate on a separate uniform grid, discrete bed knots, just below jumps and four storage swings using the prior study. Include rounding to actual feet and acres, and test the original table on the identical grid. Compare raw and serialized diagnostics at each survey. Do not relax thresholds or refit against failures.

A pass needs lower median typical and maximum errors, no worse per-site maximum volume or surface errors, and no worse typical swing error. To consider deployment require realistic network sensitivity and portable numerical behavior separately. A counterexample disqualifies automatic replacement. Keep runtime dependencies unchanged.

## Measured

Surface, stored volume and exchanged water errors across seven geometries before and after serialization, upper bounds, failures and cross-site changes.

## Results

After conversion to feet and acres, typical volume error fell from 0.1460% of capacity to 0.0652% with a blend of the original and centered tables, and to 0.0177% with the constrained fit. The largest normalized storage discrepancy across surveys dropped from 1.599% to 0.407% and 0.251% respectively.

The constrained table cut McCormack-Williamson mean absolute error from 9,120 to 539 m³ and peak error from 20,182 to 1,032 m³. At Franks Tract the peak fell from 105,167 to 10,325 m³. These are geometric compression errors at the tested elevations.

The constrained fit respected the maximum area guard everywhere before export. After rounding, the largest area errors grew by 0.0067 to 0.0287 percentage points of full area at six sites. New Hope and Mildred also had worse typical storage swings. The simpler blend affected maximum area at three sites.

The median swing discrepancy nevertheless fell from 0.1546% to 0.1038% of full area times the level change. Both alternatives ran twice, producing identical results.

## Physics

At fixed elevation rows, changing the tabulated areas changes volumes by known linear weights. Limiting integrated error alone still permits local errors in the derivative, which is the surface area. Moving elevations during serialization can move the worst deviation next to a sharp bed step.

## Prediction

No time series or forecast observations were used. The same static survey geometry was assessed as in the earlier table trial.

## Decision

Reject both tables for automatic use. Test the actual rounded elevations and require storage exchanges and area to survive export before considering any hydraulic change.

## Limitations

All seven surveys have already been inspected. A storage compression result is a mathematical test, not an independent test of hydraulic truth or a live forecast.

## Reproduction

Include tools/validation/surveyed_storage_20261230 on PYTHONPATH. With SciPy and the project environment, run python tools/validation/storage_volume_bounds_20261230/minimax.py twice using a single thread. Compare with minimax.json. The fitted bound is at selected bed and table knots, not a continuous guarantee.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Stored the serialized failures even though the typical error fell on every trial survey. No operating table changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/storage-volume-bounds-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/storage-volume-bounds-20261230.json)
