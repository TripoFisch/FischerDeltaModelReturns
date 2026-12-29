# Can the provider preserve short-term accuracy while later flow moves toward recent release?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-transition-20261229.html) · Gridley flow · 2026-12-29 · completed

Moving toward the latest release while retaining forecast changes failed the winter transfer.

## Question

The 2023-selected release-only alternative lost badly during the first day of retrospective summers but was competitive later. Can that weakness be addressed without throwing away actual issued changes?

## Method

Preserve the full provider plus production correction for the first day. Over the next two days linearly transition toward the latest THA release as a candidate for managed baseflow. Alternate one- and six-day ramps. Compare transitions to raw release, the release plus the agency's net changes, and a process-based branch that retains a change only when the six-hour median crosses the original threshold. Include a second branch retaining all forecast changes when launch-time release and prior Gridley disagree by over 20%. Never extend beyond issue support or relabel a later-input blend as operational agency skill. Repeat with nominal-cutoff anchors. All summer outcomes are development.

## Measured

Require reductions of both absolute and squared error across the full horizon with no damage to day one or false and missed event counts, and no lost issue above 5%. Only the two-day ramp with release plus forecast change is primary. Require a sealed winter transfer and retain all failures.

## Results

Keeping the normal first day and then changing the base over two days reduced development error from 24.78 to 24.13 and from 50.75 to 43.31 m³/s.

In winter the fixed version rose from 80.71 to 82.54. An alternative moving only toward latest release over six days gave 58.34. That was not the primary choice.

## Physics

A scheduled hydrograph can capture first-day activity but contain the wrong changes later. A shifted base cannot fix that error.

## Prediction

The apparent summer improvement was unstable across individual dates and later issue cutoffs.

## Decision

Reject the registered change-preserving transition. Reserve any simpler alternative for a new independent panel.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-transition-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-transition-20261229.json)
