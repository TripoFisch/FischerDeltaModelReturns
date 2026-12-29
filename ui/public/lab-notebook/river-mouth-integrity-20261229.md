# Do the original clock and prediction hashes survive a clean evidence replay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-integrity-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

All 67 evidence checks reproduced after isolating temporary outputs and restoring the earlier control files.

## Question

A comparison of the published notebook trees found that two different scripts used the same oscillator filename and intermediate warm-start diagnostic tables replaced earlier control tables. Isolating source and input paths should leave all forecast numbers unchanged.

## Method

Restore the periodic-face script and the seven pre-existing control tables from the earlier 00549266 evidence. Give the point readout a separate filename and redirect intermediate warmup diagnostics to disposable output. Recompute the 54 main forecast receipts across all six dates, verify the separate September start again, and recheck the published phase margins and original controls by byte hash. Report failures instead of accepting any changed results.

## Measured

Require matching outputs for the original numerical reference, the legacy control tables and recalculated trial results. A filename or temporary path is not a model setting. No promotion.

## Results

Two independent experiments had shared a script name. The periodic-face implementation now retains oscillator.py and the later point estimate uses point_oscillation.py. Seven archived control tables were restored from revision 00549266 and compared with the earlier evidence.

The six-date rerun reproduced 54 forecast receipts. Four readout summary and pair tables, the independent September calculation, the original source and all seven control tables also matched byte for byte.

Warmup diagnostics now use private temporary locations. No forecast coefficients, observed inputs or scores changed.

## Physics

This test checks data identity and reproducibility. It says nothing about the independent accuracy of either adjustment.

## Prediction

The integrity repair did not change the result.

## Decision

Retain the separated source names and temporary output handling. Preserve the earlier checksums as the replay oracle.

## Limitations

The earlier source and control tables are part of this comparison. Independent verification against stations still requires the correctly dated data snapshots.

Reproducibility test across existing Bay replay inputs only. Internal paths and caches stay private.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-integrity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-integrity-20261229.json)
