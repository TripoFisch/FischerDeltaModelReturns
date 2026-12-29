# Which pulse launches can Gridley actually verify?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-trigger-support-20261229.html) · Gridley flow · 2026-12-29 · completed

Only part of the upstream trigger record has a simultaneous usable Gridley history.

## Question

Two 2026 Thermalito changes crossed the threshold while both Gridley discharge and stage were missing. What remains observable?

## Method

Count all hourly release triggers before any downstream or 12-hour history filter. Show lost present and future measurements separately at each lead, keep a direct three-hour translation where its own history is available, and repeat with two- to four-hour inputs. Preserve next-hour launch and measurement cutoff. Report the number of release runs, adjacent pairs, withheld targets and supported matches. Repeat the primary and selected dispersion comparison after leaving each linked event out. Group related changes within 24 hours to avoid double-counting a scheduled down-and-up cycle.

## Measured

Do not compare unmatched forecasts. Show the August 2024 down-and-up cycle separately and never claim skill without repeated independent changes.

## Results

There were 33 summer 2023, 27 summer 2024, two summer 2026 and 18 winter triggers. Both summer 2026 triggers lacked a starting GRL reading.

The 18 winter hours form 12 runs and eight groups linked within 24 hours. Fourteen met the original packet test and twelve had the longer wave history.

## Physics

Consecutive release changes can reflect the same operation. They are not independent repetitions.

## Prediction

Counts vary with available measurements and required lag history. Unsupported launches are not zero errors.

## Decision

Keep each support count and test dependence on individual release groups.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-trigger-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-trigger-support-20261229.json)
