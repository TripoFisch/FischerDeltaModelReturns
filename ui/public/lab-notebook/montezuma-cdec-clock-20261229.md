# Do the source records explain the summer shift at Collinsville?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-cdec-clock-20261229.html) · Suisun Marsh · 2026-12-29 · completed

All 63,222 paired readings had matching values. The CSV labels were one hour ahead of JSON in summer. The stored conductivity clock was correct.

## Question

Is the one-hour jump shared by conductivity and flow, and do the current station times match the frozen records used for scoring?

## Method

Check CDEC CSV, the model’s JSON format and the earlier archived conductivity on shared clocks. Compare a separate program at Collinsville and verify NOAA time conversion directly.

## Measured

Require common timestamp support and a margin in exact value matches. Report clock and phase separately for discharge, stage and conductivity.

## Results

All 32 warm-clock comparisons needed a 60-minute offset from JSON to CSV. The 16 November comparisons needed none. Observed stage, discharge and conductivity all followed this pattern. At Port Chicago every local NOAA check reproduced the same 11 GMT observations.

Across 16 supported comparisons 21,005 of 21,005 archived conductivity values matched JSON at zero offset. The November 19 Roaring River window had only 318 common samples and National Steel had none. Collinsville’s two programs had tidal conductivity phases within 14 minutes where supported.

Both Sturgeon ingestion paths already use JSON and a fixed UTC−8 interpretation. The new research gauge comparison used CSV. It needs a correction for the four summer starts. Do not alter the separate DWR gate-log clock based on this study.

## Physics

The one-hour discrepancy comes from source formatting. A timing adjustment to simulated currents or salt would misrepresent the mechanism.

## Prediction

This verifies label identity and support. The subsequent station comparison measures the effect of correcting the CSV clock.

## Decision

Keep the existing JSON adapter, model history and conductivity archive unchanged. Preserve the initial CSV results alongside a new comparison on verified UTC instants.

## Limitations

A station record can carry incorrect timestamps through every format. Different solutions to data transport are station-specific. No regional clock change is allowed here.

## Reproduction

The clock guide links the input readers and the exact source matching procedure. Use both private archives read-only. See the evidence for public query URLs and raw response checksums.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked the two CDEC formats, the two historical observation archives and independent NOAA reference. Registered the station comparison again on verified timestamps.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-cdec-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-cdec-clock-20261229.json)
