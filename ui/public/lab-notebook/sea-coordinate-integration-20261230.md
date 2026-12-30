# Can an incomplete offshore grid recover without changing the forecast clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sea-coordinate-integration-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A complete list of hourly values can still lack the grid needed to place them. The runner now checks the required axes and retries only the affected product.

## Question

Can the coordinate checks established in the isolated hourly product trial be used safely with the combined runner?

## Method

Pin the current control and the coordinate trial patch, preserve the previous evidence, then test fresh and already stored synthetic datasets for each missing coordinate. Compare with the earlier missing-variable and retention checks. Include valid depth-free level fields and invalid shifted grids.

Adopt only if the 68 synthetic cases and the existing sea and Copernicus reader checks pass. Rerun the package suite, keep the original study reproducible and reject any change that could shift a forecast clock or substitute data.

## Measured

Isolated versus integrated pass counts, targeted recovery, preserved publication, file and clock guards.

## Results

The isolated comparison recovered 4 of 30 missing-axis cases before the change and 30 of 30 after it. Its 38 other checks passed in both arms. The accepted publication and the oldest contributing clock survived all targeted recovery cases.

The installed source matched the tested candidate exactly. All 70 integrated tests passed, including the 68 study checks and two additional geographic tests. All 11 cycle tests also passed. A two-dimensional level product still works without depth and a shifted coordinate array still fails.

The previous runner is preserved with the retry retention record. No provider request, operational cache change or hindcast substitution was needed.

## Physics

A horizontal position and time are required to place the field on its grid. A three-dimensional field also needs depth. Presence alone cannot establish physical validity.

## Prediction

This is a recovery test with fabricated data. It gives no forecast skill estimate.

## Decision

Keep the coordinate checks at intake and at the read of an existing file. Retain the rejection of shifted coordinates. Treat a missing three-dimensional axis as an incomplete response and preserve any earlier accepted publication.

## Limitations

The package test cannot establish live service availability or accuracy of the values in a complete file.

## Reproduction

From the project root with python and python/tests on PYTHONPATH run python -m pytest -p no:cacheprovider -q tools/validation/heat216_coordinates_20261230/checks.py python/tests/test_sea*.py python/tests/test_cycle.py. The accompanying frozen replay instructions cover the paired trial.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Applied the pinned change and reproduced recovery with the installed hourly reader. Kept the older study source intact.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sea-coordinate-integration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sea-coordinate-integration-20261230.json)
