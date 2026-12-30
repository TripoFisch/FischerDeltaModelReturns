# Can the inferred flood threshold explain earlier gauge heights?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-waterline-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The split rating correctly identified wide sections in earlier winters, but extrapolating the flood relationship to low water missed stage badly.

## Question

When the parallel rating is frozen, do its inferred water levels and overflow predictions transfer to the 1998, 2006 and 2011 visit archive?

## Method

Fit parallel laws on all seven split observations in 2015–2023 and evaluate at the ten earlier channel flows. Test crossed metadata, calibration uncertainty and alternatives on the same high-flow support.

## Measured

Compare level, stage sign, overflow onset and discharge reconstruction against a single fitted rating and simple linear relation. Report extrapolation and grade exclusions.

## Results

Across the older ten sections, the parallel open-channel relation missed level by 2.07 m versus 0.86 m for a single Manning rating. Both parallel approaches classified all ten width regimes correctly.

Above 300 m³/s the parallel law gave 0.449 m stage error compared with 0.466 m for one Manning law. Only one of all ten flows was inside the modern flood fit range.

Interpreting earlier stage as input gave 488 m³/s mean discharge error for the parallel open model. Shifting level by minus or plus 10 cm changed that to 560 and 423 m³/s.

## Physics

A high-stage relation cannot be extended through the low channel without a separate control.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Withhold the unmodified curve. Test joining a low-flow stage law continuously at the inferred opening.

## Limitations

Local gauge datums are unverified. The older observations informed geometry studies and cannot establish independent forecast skill. No measured branch split exists for them.

## Reproduction

Follow README.md in tools/validation/delta_flood_onset_20261230. Fetch the channel and visit records, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all nine result files.

## Record history

- 2026-12-30 · Registered after seeing an encouraging held-year overflow result. The older gauge values were already used in separate geometry work, but have never scored these split ratings.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 91 ambiguity, 650 geometry and 70 split checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-waterline-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-waterline-20261230.json)
