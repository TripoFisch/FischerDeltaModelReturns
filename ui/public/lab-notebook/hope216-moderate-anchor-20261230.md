# Is the improvement a real channel response or a disconnected paint effect?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-anchor-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Treating a surveyed width as continuously visible water along the canal added false water at low stages.

## Question

Does a measured, perpetually wetted narrow-channel connection at positive flow improve the low-stage behaviour of the linked shoreline without damaging peaks?

## Method

Keep the earlier 39 views, with every test winter excluded from optical and field fitting. Compare the selected half-unit regularized contact mask, its simpler zero-penalty counterpart, earlier unaltered access, a mapped static mask and the 300 m switch. Test all variations on the existing shared shelf. Require agreement with the recorded 39-case comparison before testing new channel geometry.

Fit a monotone median trend in the measured width of the main positive single-flow section using other-year observations prior to 2020. At any positive measured image discharge, and only within the training range of narrow stages, mark mapped Tule Canal pixels within half the observed width as open water. Do not extend over mapped levees. Use distance to touched 10 m cells minus a half cell in the width decision. Extend water by contact only into cells otherwise classified as wet. Hold all earlier baseline predictions outside the mapped narrow band and shelf fixed.

Test the field-width condition and a one-cell line with no added width, and independently a polygon-limited extension at that width. Evaluate vertical shifts plus and minus 0.12 m applied to image level only and a one-cell uncertainty on either side of the channel. A separate case changes only contact eligibility without exposing the channel on the map. A permanent route must not be inferred at dry or unsupported levels.

## Measured

Require lower ordinary-flow disagreement than the nominal contact method on both optical labels, lower pooled and strictly no high-flow penalty across each location sensitivity. Compare neutral and regularized methods, report representativeness limits and preserve mass accounting by never altering flow or bed. Keep all later-season optical labels closed.

## Results

The earlier section-width curves covered 29 of 39 image dates. On ordinary dates the original contact rule missed 12,819 primary observations.

Showing a surveyed-width corridor missed 15,072, an unbuffered line 12,834, polygon-limited width 14,680 and hidden contact support 12,979 at nominal alignment.

The high-flow total increased from 6,780 to 6,797 with the width corridor. No alternative passed across stage and position sensitivities.

## Physics

A surveyed width at one visit includes discharge away from a line centre. The optical response can depend on banks and mixed pixels.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Do not force a permanently visible or permanently open path. Retain the narrower mapped source for comparison.

## Limitations

A measured width can include multiple partial paths. An all-touched map line can be wider than a mathematical centreline. This test asks whether contact information helps visible margins. It cannot authorize a hydraulic connection or an always-wet channel.

Forcing width along a whole mapped reach is a stress test, not a field survey of its alignment.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:40:37.791259+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-anchor-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-anchor-20261230.json)
