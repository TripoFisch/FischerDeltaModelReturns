# Can a measured local salt slope improve the layer calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-response-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A shorter pressure length reduced layer error relative to spreading the same measured contrast across 30 km.

## Question

Does a shorter, axis-aware lower-sensor contrast improve on the same contrast spread over 30 km and on bed friction alone?

## Method

Reuse the earlier layer-motion-head momentum solver without calibration or changes to pressure, mixing or drag. Condition on the sampled two-layer mean. Use adjacent pairs CM24–CM31 and CM31–TOL with one result per endpoint. Compare projected lower, unprojected lower, two-sensor average where available, same lower difference over 30 km and zero pressure. Use the same available forcing rows within each comparison.

Compare first and second halves separately. Keep incomplete records but label coverage below 80% in either fortnight. Report half-shear RMS error and mean inland half-shear near slack. Earlier Martinez–Mallard published values supply context only where paired input rows differ.

## Measured

Look for a lower second-fortnight RMS error than both controls across every well-supported site pair. A mean improvement alone cannot justify promotion.

## Results

Five endpoint comparisons passed the paired coverage check. Across their second halves, mean RMS error was 5.541 cm/s with friction, 5.466 with the same contrast over 30 km, 5.267 with a projected local gradient and 5.242 with an unprojected local gradient.

Each local axis projection beat both controls. The two-sensor average gave 5.308 cm/s. These five comparisons count CM31 twice in August 2022 using the two distinct neighboring reaches.

CM24 in January 2022 had 7.58 cm/s mean inland departure at depth near slack. The projected calculation supplied only 0.67 cm/s.

## Physics

Length changes the pressure scale. The local forcing leaves most of the observed departure at slack unresolved.

## Prediction

The first control uses a local difference divided by 30 km. A comparison to the actual regional conductance follows separately.

## Decision

Carry both local orientations into the paired regional check. Retain the present solver.

## Limitations

The observed section proxy drives all solutions. These calculations cannot establish independent forecast gains or competition with another model.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry both local orientations into the paired regional check. Retain the present solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-response-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-response-20261229.json)
