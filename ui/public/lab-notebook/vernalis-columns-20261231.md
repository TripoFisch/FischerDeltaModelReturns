# Do the two Vernalis guidance columns represent the same flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/vernalis-columns-20261231.html) · Forecast scoring · 2026-12-31 · completed

Both Vernalis agency columns agreed in all 51 archived files. A direct comparison became possible. The two-arm route had a smaller first-day squared error but lost all 17 completed agency windows.

## Question

Do the duplicate agency station labels hide identical numbers or conflicting guidance?

## Method

Before reading either column we required identical values, timestamps, labels, units and missingness. We checked the original manifest, archive digests, issue tags and file times. All 26 releases feeding the transfer study had to pass. Three synthetic tests rejected partial support, differences, missing labels and an incorrect time grid.

We compared previously frozen trajectories against the common whole-hour readings after actual publication. We scored elapsed first days separately from complete available guidance windows, requiring at least three quarters of native times. No observation or guidance was interpolated for this direct comparison. The transfer study used upstream agency forecasts and never used the competing outlet forecast.

## Measured

Duplicate column counts and disagreements, full-hour common sample counts, and root mean square, mean absolute and signed flow errors in m³/s.

## Results

All 51 files contained two VNSC1 QINE columns. They were numerically identical on all 6,171 past and 12,048 future rows. The 26 files used by the transfer shared 6,150 forecast rows. None had a missing or conflicting value.

On 562 first-day matches at 545 distinct times, the longer tributary path gave a root mean squared error of 1.226 m³/s against CNRFC at 1.329. Its mean absolute error was worse, 0.823 against 0.714, and it won only 9 of 25 starts. Holding scored 0.995. The sparse version scored 0.946 with a mean absolute error of 0.584, but it also won only 9 starts against CNRFC.

Over 17 completed guidance spans of 222 to 226 planned whole hours, CNRFC scored 3.213 and holding scored 2.860. The two-arm route scored 8.489 and the sparse version 8.481. Both lost every complete launch. The 3,563 comparisons shared 573 distinct targets.

## Physics

The whole-hour comparison does not include the unusual 15:45 Vernalis reading. It isolates a substantial longer-duration supply error that remains even when the influential quarter-hour target is outside the native clock.

## Prediction

The earlier quarter-hour scores remain intact. Direct CNRFC results at this station belong to the separate research replay and do not describe a published Sturgeon forecast. The comparator was used only within its actual available duration.

## Decision

Accept the matched historical comparison for these validated files. Retain the no-promotion decision for the model. Require archive-level equality on future duplicates and test the long-run supply imbalance.

## Limitations

Releases share observations and dates. The incoming CNRFC forecasts also drive the research model. This comparison demonstrates only the specific recovered outputs, with no unambiguous December public forecast at this station.

## Reproduction

Use the Vernalis transfer imports plus this directory. Run test_columns.py. Run duplicate_columns.py with the archive root, vernalis_transfer_20261231/receipt.json and a fresh output folder. Run head_to_head.py with the private trajectory folder, archive root, private observation database and that same output folder.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Accept the matched historical comparison for these validated files. Retain the no-promotion decision for the model. Require archive-level equality on future duplicates and test the long-run supply imbalance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/vernalis-columns-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/vernalis-columns-20261231.json)
