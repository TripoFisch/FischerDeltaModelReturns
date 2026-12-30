# Does a missing network interval move water between pools?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-gap-routing-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A missing file allowed a 60 m³ pool to export tracer for a minute without supporting observations. Pool routing now stops using those transfers exactly when the records stop.

## Question

Can a gap between published days produce a false withdrawal or route a tracer to another pool in either time direction?

## Method

Create a synthetic network with a gap between records, compare with a continuous join, then check whether the same manufactured tracers survive the unsupported interval. Include a partial overlap and reverse flow.

## Measured

Report retained mass, exported or returned parcels, pool availability, source invariants and focused regression checks.

## Results

Through one unsupported minute the earlier engine retained only 1,488 of 4,096 equal parcels, both forward and in reverse. With a missing link it also retained only 1,488. The corrected controls kept all 4,096 in each case.

At a continuous join both versions retained 36.33% of the pulse, close to the 36.79% expected for complete mixing at 1 m³/s. In a move overlapping the gap, the result now matched the 40 supported seconds alone at 51.83%.

The wider controls checked reverse overlaps, exact limits, independent channel motion, a separate measured withdrawal and unmodified step lengths at continuous joins. All 18 combined routing and display tests passed.

## Physics

The amount of water in a pool and the discharge leaving it govern the residence time of a mixed tracer. A stored row either side of a gap does not determine those transfers during the missing interval.

## Prediction

Controlled software checks only. No environmental forecast, competitor or live application was scored.

## Decision

Keep the network support checks and split moves at real gap boundaries in local source. Preserve the mixed-pool residence law on continuous records. The shared browser engine requires rebuilding before use.

## Limitations

Omitting unsupported exchanges retains the passive tracer in this example. The actual missing discharges are unknown. A held discharge explicitly present in a published file is still a record.

This change covers the network clocks for pool transfers. It leaves legacy interpolation in independent channels and other reaches unchanged. No river gauge, operational forecast or live browser was assessed.

## Reproduction

See tools/validation/delta_gap_checks_20261230/README.md for the offline commands and the earlier revision. Run the focused suite with a single test thread and compare its output using verify.py.

## Record history

- 2026-12-30 · Registered after identifying a potential gap in source review and before running any reproduction.
- 2026-12-30 · The first broad debug run reached the time budget in a river test. All 142 compute library tests passed in release mode, including the final 18 focused checks. Strict Clippy passed. Retain locally only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-gap-routing-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-gap-routing-20261230.json)
