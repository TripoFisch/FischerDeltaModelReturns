# Was the Gridley forecast filed under a different river group in 2023?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-group-20261229.html) · Gridley flow · 2026-12-29 · completed

The alternate bulletin group did not supply a missing 2023 Gridley series.

## Question

Can the missing 2023 QINE product be recovered without using a different station, time or quantity?

## Method

The 2023 FeatherYuba files had ORDC1 inflow and no GRIC1. The NOAA display also lists the Lower Sacramento bulletin group. Check the same four LowerSacramento deterministic issues and only search for GRIC1 QINE. Apply the same issue, availability, and timestamp guards as in the primary source audit. Preserve the original coverage failure even if this succeeds.

## Measured

Only the identical station, quantity, hourly clock and issued cycle qualify. Reject reservoir inflow and any nearby station as a substitute.

## Results

After the primary search failed we checked the same four deterministic cycles in LowerSacramento.

No usable GRIC1 QINE appeared. Inflow at the dam is a different variable from discharge at Gridley.

## Physics

Swapping upstream inflow for the downstream point would discard reservoir storage and regulation.

## Prediction

No independent score is possible for those four 2023 cycles.

## Decision

Retain missing scores and leave 2023 provider-based selection empty.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-group-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-group-20261229.json)
