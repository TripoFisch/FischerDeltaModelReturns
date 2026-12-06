# Midpoint time accuracy on the same manufactured equations

The frozen accuracy target passes. All 22 adaptive experiments have maximum
common-time weighted state error below 2.5%; the worst is **1.60466%** against
the exact semidiscrete solution. This is a fixed-coefficient manufactured
result. Spatial dispersion, native Layered Gate and regional forecasts are
unchanged. Read [RESULTS.md](RESULTS.md) for costs, all controls and limitations.

Thirty original Stage1 IDs map by exact full-input identity to 21 graph
experiments. The normalized oscillator is separate. Three methods give 66
ordinary runs, plus one intentional two-trial refusal. All ordinary runs
complete, and the refusal commits nothing. The frozen rules and source were
not changed after outcomes.

## Reproduce from public downloads

Download every linked file with its relative path from `manifest.json`.
Save browser-served Python text downloads under their original `.py` names.
The gzip fragments wrap consecutive pieces of one archive; the script handles
decompression and joining. No full Stage1 archive is duplicated here.

```
python tools/validation/gate_midpoint_accuracy/reproduce.py --output NEW_DIRECTORY
python -m unittest discover -s tools/validation/gate_midpoint_accuracy -p "test*.py" -v
```

NumPy and SciPy are required. The first command verifies every byte, restores
all raw results and signed errors, reruns the frozen independent scorer, checks
the requested Stage1 comparison and compares every signed error array. It uses
one numerical thread, needs no network/native binding, and writes only to a
new directory. Allow roughly a minute including archive extraction; actual
timing depends on disk and CPU.

The first Windows reproduction stopped on a null-mode error ratio: underlying
errors differed by only about 3e-17, but dividing two values near 3e-12 changed
the ratio by 1.16e-5. Both were below the frozen 1e-10 refinement floor. The
packaging comparator now records these below-floor ratios separately while
still comparing the errors, floor membership, decisions and all other values.
The original measured reports, frozen scorer and scientific tolerances are
unchanged; the failed helper and first reproduced report are retained.

`source-a.tar.gz` is the exact executed producer/reference/scorer snapshot.
`frozen_midpoint.py` is byte-identical to the prior stage's operator. Eight
pre-execution analytic/refusal/tamper tests and three later public-integrity tests pass. The input mapping includes
geometry, initial arrays, explicit forcing parameters and every original
output timestamp. Every original ID remains represented.

## Evidence boundaries

Full fields are retained at every original output timestamp. Compact records
retain every trial, including rejects, accepted-step local summaries and all
cumulative face/source/work ledgers. These permit exact-input replay and an
independent original-interval audit; they do not constitute independent full
field observations at every fine substep. Local residual extrema are labeled
as producer summaries.

All raw and signed-error numerical arrays total 844.88 MB uncompressed, below
the declared 2 GB bound. One lossless archive provides them through public
fragments below 8 MB. Exact compact Stage1 state arrays support the separately
labeled post-run comparison; original full-witness and array hashes remain
visible. Prior independent review bytes are retained as prior-stage evidence.

The three numerical batches ran sequentially in the research slice, within
the single aggregate 2 CPU / 6 GiB / 0 swap reservation and 1800-second batch
limits. All numerical work completed before 10:21 UTC, ahead of the declared
11:00 cutoff. No timeout or unexecuted case occurred. The expected cap refusal
and all ordinary rejected trials remain in the public record.

## Integration scope

This is a standalone accuracy-control experiment. Accepting two actual half
steps preserves the same fixed energy metric and books only accepted water
and work. A successful local estimator in this finite cohort is not a general
global error theorem. Nonlinear geometry, wet/dry limiting, stratification,
native coupling and observed skill still require separate work. No native
solver/default or tracer change is proposed by this package.
