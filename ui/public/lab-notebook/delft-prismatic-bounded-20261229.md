# How much of the short salt reach in the field transfer is a slow spin-up?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-bounded-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Waiting longer recovered part of the short salt reach in field transfers.

## Question

The first 160-tide test ended short of the observations almost everywhere. Repeatedly forcing a very low discharge may take months to flush a long estuary.

## Method

Repeat the original field set with no changes to geometry, forcing, stratification or detection, extending to 640 tides for a development sensitivity. Keep the original 160-tide criterion as the primary observation. Check maximum time and inventory drift against the tidal amplitude. Compare RMS, average and equal-estuary absolute error over explicitly matched support at both resolutions. Keep all guard failures in the table.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case. Preserve all original counts, step failures, grounded assumptions and missing observation types. Use separate result tables for settled and provisional cases.

## Results

At 250 m, 23 usable settings across ten estuaries gave 24.64 km mean absolute error at the initial limit and 21.65 km at the longer limit. RMS fell from 33.83 to 28.12 km. Equal-estuary error fell from 25.07 to 22.00 km.

Fourteen met the initial stopping criterion and nineteen met it with up to 640 cycles. At 500 m the corresponding overall errors were 21.82 and 18.81 km. Under-penetration remained.

## Physics

A slow estuary can spend hundreds of cycles filling. Additional integration cannot repair a structurally wrong salt flux.

## Prediction

A finite spin-up matters but does not explain most of the discrepancy.

## Decision

Keep both stopping times and report unstable cases.

## Limitations

Laboratory and idealized field reconstructions, not forecast leads. All reported reach distances use full-scale units. Initial screening includes results at the cycle limit and identifies the separate settled counts.

Development sensitivity. Earlier field data are known. All width and storage coefficients are scenarios, not calibrated measurements. No inference about actual marsh geometry, Bay accuracy or operational forecasting from a better tank result.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-bounded-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-bounded-20261229.json)
