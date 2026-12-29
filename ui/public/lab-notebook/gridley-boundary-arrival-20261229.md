# Is part of the release change already visible at the downstream gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-arrival-20261229.html) · Gridley flow · 2026-12-29 · completed

Removing the part of the pulse already visible at Gridley helped slightly in winter.

## Question

The strongest 2023 release cut reached a value already observed at Gridley. Can a wave-front calculation avoid sending the same decrement through twice?

## Method

Keep future readings inaccessible. Estimate the pre-wave contribution of the reach using the median GRL minus three-hour-delayed THA over 24 hours ending four hours before the latest known release, or zero without sufficient history. Compare a fixed three-hour translation, the remaining flow difference in the direction of the known wave capped at its measured magnitude, and an update centered on the previous station offset. Test all starts and pulse-only operation. Preserve level and volume error separately. Treat downstream discrepancies as imperfect evidence, not as proof of a faulty meter.

## Measured

Require better three- and six-hour pulse and quiet errors against holding and translation, with fewer misses and spurious changes, robust to dropping the largest paired event. Keep all summer data as development and require the sealed independent winter challenge.

## Results

On 14 winter pulse starts third-hour error fell from 17.73 m³/s for translation to 17.21 for the remaining change and 16.61 for the prior-offset estimate.

In summer 2024 both alternatives lost to translation, 15.65 and 14.69 against 14.18. Neither beat holding steady in summer 2023.

## Physics

An observed local departure may indicate earlier arrival, but it can also reflect independent inflow or observation error.

## Prediction

The apparent winter gain did not repeat on the other periods.

## Decision

Reject an automatic arrival correction. Preserve its test for independently recorded events.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-arrival-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-arrival-20261229.json)
