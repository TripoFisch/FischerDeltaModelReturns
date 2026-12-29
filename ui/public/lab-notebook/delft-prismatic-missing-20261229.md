# Are apparent errors in the tide range a detection-depth error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-missing-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using a bed or surface detector does not reconcile both extrema.

## Question

If a measurement tracks bottom salt rather than the section mean the front location can change without a change in transport.

## Method

Check the original Delft detector language, run identical solutions with separate bed, surface and volume detectors at reported salinity. Quantify differences at 500 and 250 m and under vertical refinement. Compare any depth ambiguity against the published normalized errors. Do not choose the best detector after scoring.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

At 250 m with eight layers, maximum absolute errors in kilometres were 1.94 for bulk, 2.06 at the bed and 3.16 at the surface. The matching minimum errors were 3.60, 3.69 and 6.38.

The relative RMS maximum errors were 0.103, 0.103 and 0.164. Relative minimum errors were 0.475, 0.502 and 0.440. A small observed distance can reverse the ranking. The surface swing error was 5.49 km versus 2.77 for the bulk.

## Physics

The published detection limit does not uniquely identify sampling depth. Changing the detector moves the inferred toe without changing a single water parcel.

## Prediction

The vertical ambiguity is material but is not a physical solution for salt loss.

## Decision

Keep the reported threshold and section result, show both depth sensitivities.

## Limitations

Laboratory and idealized field reconstructions, not forecast leads. All reported reach distances use full-scale units. Initial screening includes results at the cycle limit and identifies the separate settled counts.

Kyoto reported approximate late half-lives of 460 and 350 tides. The six Delft salinity series and earlier steady box tests are known. Use these for mechanism development. Preserve field and Bay controls and separate the channel and exterior inventories.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-missing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-missing-20261229.json)
