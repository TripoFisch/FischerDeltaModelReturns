# Do dozens of ensemble members contain distinct release information?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-members-20261229.html) · Gridley flow · 2026-12-29 · completed

Several Gridley ensembles represented a single release trajectory despite many distinct inflow trajectories.

## Question

The issued mean and median gave nearly identical scores. Does a single repeated control flow make part of the uncertainty estimate misleading?

## Method

Count distinct complete finite hourly GRIC1 trajectories and values over the first day, week and fortnight, including any near-ties at original agency output precision. Compare the corresponding ORDC1 inflow ensemble from the same bulletin without assuming member identities agree. Report hours of zero spread, unique trajectories, extrema, last values different from the start and departures by the fixed release threshold. Repeat after the sealed winter collection.

## Measured

A member count alone cannot establish informative spread. Do not characterize a repeated or rounded value as an independent sample or claim an omitted scheduled operation is verified.

## Results

The summer 2026 July and August bulletins had 45 Gridley members and only one distinct fortnight trajectory in each. The corresponding inflow traces remained diverse.

All four winter ensembles had 45 members, with 35, 45, 45 and 36 distinct Gridley trajectories. That diversity still covered just two daily means in the central range.

## Physics

Reservoir operation can suppress the variety in upstream meteorological and runoff scenarios.

## Prediction

Counting forecast members alone overstates the diversity of outcomes at this station.

## Decision

Track distinct trajectories and raw spread separately. Require observed coverage before using a confidence band.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-members-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-members-20261229.json)
