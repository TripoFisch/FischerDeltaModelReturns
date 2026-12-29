# Do the native arrival routines end exactly at the requested time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-cutoff-20261229.html) · Caltech flume dispersion · 2026-12-29 · completed

Both native arrival helpers could count an event after an off-step end time.

## Question

Do both ordinary and bank-storage arrival estimates accidentally count an event that occurs just after the window closes?

## Method

A synthetic check of one routine found late times. Repeat it across both native routines, seeds, release offsets and windows, including boundary equality. Compare a minimal opt-in patch on copies of the original Rust modules, leaving code and production untouched. Check existing module tests, trace known callers and distinguish mechanism from observed production impact.

## Measured

Require zero after-window accepted events, exact preservation of every in-window value at identical seed, equality allowed, and no failures in existing module tests. Make no claim about live use from an isolated synthetic case.

## Results

Across 262,144 synthetic events, 2,531 ordinary and 2,559 bank-storage results were late. The opt-in patch kept all 135,212 accepted in-window times bit-for-bit and returned the unobserved marker for every late event.

All 31 isolated Rust tests passed, including exact boundary equality. Neither standard flume calculation lost an event. The additional bank-storage trial had one post-window event, which we excluded.

## Physics

The time check occurred before taking the last integration step. Interpolated crossings could end just beyond the limit.

## Prediction

These stress-test counts do not indicate frequency in operation. The helpers serve research replays and differ from the engine's step function.

## Decision

Retain the tested optional patch for review. No production module was changed.

## Limitations

Measured laboratory findings from H. B. Fischer's 1966 Caltech thesis, DOI 10.7907/8D5C-BV11. A physical scale experiment can test mechanisms under its own conditions. It cannot validate a field forecast on its own. Compare coefficients, finite-duration spreading, measured tracer support and numerical behavior separately. No copyrighted pages or images in the notebook. No operational change.

The published results were visible before selection. Some mean velocities come from tracer motion. Experiments from different publications that used the same river observations count once.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_flume.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fischer-lab-cutoff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fischer-lab-cutoff-20261229.json)
