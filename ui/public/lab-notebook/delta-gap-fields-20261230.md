# Should loading an earlier day hide today's water quality?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-gap-fields-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

An older file without sediment or temperature hid available readings. The network now checks the day being shown and requires actual time support.

## Question

Can a day without a layer hide supported channel or pool values on a later day while both files are held?

## Method

Use synthetic temperature, sediment and pool records with explicit missing values and exact timestamps. Keep channel fallback only when the quality layer is absent and compare supported time interpolation.

## Measured

Report particle-derived fields, group support, missing-value behavior, channel and pool checks and regression counts.

## Results

With both days held, channel sediment and pool temperature were missing until eviction of the older file. In the corrected snapshots the exact channel value was 16, the interpolated value was 18 and the interpolated pool temperature was 10. Eviction did not change the common values.

The first change passed the original tests but the extended cases exposed a false value of 15 between quality files holding 5 and 25 at nonadjacent times. The final display returned missing at both 1,350 and 2,250 seconds and 25 at the next recorded time.

Eight of the ten combined initial cases failed before the corrections. All ten passed on the first candidate. One of 18 extended cases then failed. All 18 passed after adding the coverage guard, including an explicit missing reading that could otherwise have been replaced by a hydraulic field.

## Physics

A valid water-quality reading belongs to one location and time. Cache history cannot change that reading. A gap does not provide evidence for a gradual change.

## Prediction

Controlled software checks only. No environmental forecast, competitor or live application was scored.

## Decision

Keep the day-specific selection and coverage checks in local network display source. Preserve precedence for a quality field with an explicitly missing reading.

## Limitations

The tests use synthetic field values with controlled missingness. They establish behavior of the network particle snapshot, not how often the production files have these issues.

The generic historical reader, mesh display and field-driven reaction rates were outside this comparison. No forecast skill change or deployed browser result is inferred.

## Reproduction

See tools/validation/delta_gap_checks_20261230/README.md for the offline commands and the earlier revision. Run the focused suite with a single test thread and compare its output using verify.py.

## Record history

- 2026-12-30 · Registered from read-only source review before testing the changing daily field sets.
- 2026-12-30 · The first broad debug run reached the time budget in a river test. All 142 compute library tests passed in release mode, including the final 18 focused checks. Strict Clippy passed. Retain locally only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-gap-fields-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-gap-fields-20261230.json)
