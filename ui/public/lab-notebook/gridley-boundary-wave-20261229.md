# Does a conservative flood wave handle the large release events differently?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-wave-20261229.html) · Gridley flow · 2026-12-29 · completed

The conservative wave preserved water but did not improve pulse timing reliably.

## Question

The first shift and packet controls were sensitive to a paired August 2024 release. Can a change in channel storage preserve volume across repeated gate movements?

## Method

Use the 104 historical measured area and discharge pairs at Gridley and the mapped 11.3356 km length. Route hourly releases as piecewise constant with an explicit finite-volume upwind balance using the measured power relation for area. Enforce nonnegative flow, a bounded Courant number and an independently checked mass residual. Use a 12-cell physical profile, repeat with half and twice the cell count, and vary area by 15%. Compare constant pulse preservation, step, impulse and repeated changes through a fixed quiet tail. Use upstream information through the preceding hour only and hold subsequent releases. Score the actual routed flow, changes restored to the observed Gridley level, and the local prior offset as distinct hypotheses. Compare all eligible starts and after excluding the largest 24-hour pulse group. Keep season and clock sensitivity. No boundary forcing from future input values.

## Measured

Exact water budget on the simulated channel is required, with any observation-based adjustment explicitly labeled outside that budget. Require three- and six-hour improvement in absolute and squared error for more than one independent release group. Keep adverse quiet results and unsupported starts.

## Results

On the original 12 winter triggers with complete upstream history the nominal wave mass residual stayed below 0.00001 m³. Positivity and Courant checks passed.

At lead three on the winter endpoint comparison the routed flow gave 19.74 m³/s against 18.96 for a simple translation. The higher-resolution and area variants were retained separately.

## Physics

Conservation constrains a physical simulation. It cannot establish whether an old section curve applies over all eleven kilometres.

## Prediction

The summer 2024 improvement weakened when the strongest operation was omitted. The winter comparison favors the simpler lag.

## Decision

Reject a general wave replacement. Preserve the method and physical tests for surveyed reaches.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-wave-20261229.json)
