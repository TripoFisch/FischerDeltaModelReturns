# Do station forecasts reproduce from just the sealed earlier inputs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-replication-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Two offline reruns reproduced all 92 river output files and all 12 Dutch flume output files exactly.

## Question

A result that depends on a scratch array from a later experiment is not a reliable handoff.

## Method

Stage fresh copies of the study programs, read-only archived public-discharge receipts and historical water inputs. Recreate the partial tide, nonlinear flow, phase, dropout, seven-site transfer and short-turn challenges without an internet connection. Compare every regenerated receipt and full table with the originals by SHA-256. Repeat the original Delft arm and selected mixing checks in isolated libraries. Report scope and failures.

## Measured

No substitution of new observations. Require identical receipts and score tables for each repeated step. Separate built binary variation and harmless platform metadata from numerical discrepancies. Check checksums before archive cleanup. No automatic promotion.

## Results

In a fresh flow directory we regenerated the earlier station estimates, tide calculations, forecast receipts, seven additional gauges, missing-data checks and short reversal tests. All 92 SHA-256 pairs agreed, including the full event and error tables.

We compiled separate flume kernels in another directory, repeated both main grids and the smaller time and space steps on the designated cases, and reran the surface and mixing alternatives. All 12 output pairs agreed, including the grid sensitivity and endpoint results.

The two sets of matching files are checks on repeatability. They share the original observations and simulated water. They add no independent gauge dates, laboratories or observations.

## Physics

The repeat confirmed the same trade between the advance and retreat of salt in the flume. The archived flow estimates remain separate from hydraulic transport.

## Prediction

All reported flow tables in this rerun were reproduced on the original dates. The replay supplies no new evidence of performance when issued in real time.

## Decision

Preserve the results and the replay recipe. Retain the operating model. Carry the Grant Line direction errors, Port Chicago salt errors and both flume endpoints forward as tests.

## Limitations

The clean directories contained research sources, inputs and specified earlier controls. The study reused the existing runtime, archived states, historical observations and earlier reference files. The replay does not rebuild all raw observations or all upstream hydraulic calculations from scratch.

Reproducibility check on shared historical archives. Does not establish independent forecast skill. Raw downloads, geometry and hydraulic state are separate research inputs.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-replication-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-replication-20261229.json)
