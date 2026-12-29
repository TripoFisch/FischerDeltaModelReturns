# Can late pulses be scored at each lead without excluding earlier verifications?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-endpoints-20261229.html) · Gridley flow · 2026-12-29 · completed

Including late eligible pulses made the summer wave look better, but one operation dominated.

## Question

A 24-hour support mask excluded the August 18, 2024 cycle from the packet and wave tests even though its first six hours are measured. How does retaining every supported lead change the result?

## Method

Preserve the original 24-hour common-history controls. Repeat the packet, lag and finite-volume comparisons with separate end-of-archive masks per lead. Every measured target carries its own time, upstream history and no look-ahead. Keep the 2023 lag choice fixed. Show unsupported short histories and the actual pulse groups represented. Repeat after excluding the strongest release group and repeat the paired held-hour tests. Use the same endpoint rule for winter.

## Measured

Prefer complete matched leads over blanket 24-hour support. Never treat an unmeasured end-of-archive target as observed. No new calibration or retrospective selection.

## Results

With 27 summer 2024 starts at lead three the held gauge gave 75.55 m³/s, translation 18.83 and the routed wave 16.00.

Removing the largest group left translation at 14.18 and the routed wave at 15.03. In winter after omission the corresponding errors were 16.30 and 21.60.

## Physics

A late release can be verifiable at three hours without a next-day value. History and target availability are different constraints.

## Prediction

The apparent wave gain depends on a single linked group. It did not transfer to winter.

## Decision

Keep lead-specific eligibility alongside original comparisons and reject a general wave upgrade.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-endpoints-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-endpoints-20261229.json)
