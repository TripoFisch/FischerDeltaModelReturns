# Could a future reading change a forecast already made?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-clock-check-20261229.html) · Gridley flow · 2026-12-29 · completed

Later observations did not change the cropped historical inputs.

## Question

Are time guards applied before estimating the starting water state?

## Method

For every source, keep raw measurements only when both time stamps precede the launch cutoff by one hour or more. Preserve nominal-hour and later launch views. Pass only the cropped arrays to prediction functions. Verify that changing all future readings fails to change historical inputs. Repeat the later application with 2-hour omission and civil-clock parsing. Preserve issue labels and forbid future GRL, THA, FSB, ORO or provider updates.

## Measured

The input arrays must end at or before the declared cutoff. No future observation may enter any estimate, including data quality flags used to reject predictors. Treat absent archival evidence of availability as a limitation.

## Results

The reconstruction requires both recorded times before a strict cutoff. We retained separate application, earlier nominal and extra-hour exclusions.

Changing future observations in the cutoff checks preserved historical values. Winter used all four originally selected launches after the development lock.

## Physics

An archive can still incorporate a later revision. Neither timestamp is a guaranteed public arrival log.

## Prediction

This check prevents direct use of subsequent measurements through this input window. It does not certify live availability.

## Decision

Keep the cutoff tests and preserve original source timestamps.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-clock-check-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-clock-check-20261229.json)
