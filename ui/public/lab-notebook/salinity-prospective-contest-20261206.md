# Freezing a new salinity contest and testing strong baselines

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-prospective-contest-20261206.html) · Delta salinity · 2026-12-06 · running

Three research forecasts were frozen before their 03 UTC origin; verification is pending. An August conditional check improves initialization but loses to simple controls on daily means and in the interior, with western and daily harms retained.

## Question

Do fixed free, once-initialized and native-boundary branches beat persistence, prior 24-hour repeat and prior 25-hour mean on identical support, without post-origin input leakage?

## Method

Freeze new 03 UTC research predictions from a read-only captured operational forcing closure, preserving actual completion and source availability.

Keep the existing activated ledger cohort and the August known-forcing comparison separate.

Use fixed QA, 30-minute latency, one-hour persistence age, raw-time six-hour boundary carry and unchanged station operators/localization. Preserve original and supplemental native baseline versions separately.

## Measured

All branch predictions, raw inputs, actual capture/activation times, baseline eligibility and common-mask hashes.

Daily/quarter-hour errors, western/interior/lead panels and every station/day harm; unelapsed observations remain missing.

## Results

Prospective free/once/native predictions frozen 2026-12-06 02:54:53 UTC before 03 UTC; 1,268 quarter-hour targets through Dec 19 08 UTC, 13 days 5 hours. No verified targets yet.

Supplemental primary baselines captured 2026-12-06 02:58:48 UTC before origin preserve 9,845 future predictor pairs across all 8 held sites; original store baselines remain separate.

August daily MAE (µS/cm): free 407.384, once initialized 383.050, native boundary 399.361; persistence 268.716, prior 24-hour repeat 375.687, prior 25-hour mean 380.774.

Once harms 17/112 station-days and Port Chicago; native harms 67/112. Interior once 224.977 quarter-hour MAE versus 25 h mean 68.043.

Independent audit: 36,918 checks, plus peer raw-history and template reproduction. Twelve current focused cases pass: eight scientific contract tests and four CLI receipt-protection cases. The existing activated cohort supports only three EMM elapsed common pairs.

## Physics

Identical own hydraulics and preserved pre-origin boundary/state controls; EC-volume residuals under 7.1e-10. These are numerical checks, not independently measured salt-budget closure.

## Prediction

New prospective outcomes are pending. The August conditional gain against the free solver is insufficient against simple baselines; a prior exposed storm regression remains unresolved.

## Decision

Freeze and verify prospectively; no physical candidate or localization promotion. Keep all harms and the unavailable 19-hour tail visible.

## Limitations

The August window cannot be guaranteed untouched because earlier rolling assimilation may have exposed it. Historical forcing is known and observations revised.

Prospective native boundary changes the forecast time pattern as well as cadence; it is not a pure cadence attribution.

Only five given stations pass prospective initialization coverage. Baseline versions have different available supports and must be named explicitly.

No new independent storm outcome, no 14-day observation record and no final 19 hours of hydraulic support exist.

Large HDF5/DSS input closures remain on the owned compute host; public artifacts provide hashes and complete score reproduction.

## Reproduction

Immutable code/input declarations and all failed/superseded receipts are retained; no claimed tested source_commit points to a pre-implementation baseline.

Run the provided independent audit and versioned future verifier; numerical jobs use one thread under fdmr-research-hour.slice with zero swap.

The audit CLI is read-only by default. Use --check in CI; --receipt may create a new receipt but refuses to overwrite an existing one. The canonical compute receipt and executed audit source remain frozen.

The audit reads each required compressed array once; its independent scalar arithmetic is unchanged. A full local CLI run took 0.449 seconds including startup/imports and reproduced all 36,918 checks without changing frozen artifacts. The earlier 194.497-second CI timing used different hardware/runtime, so no isolated speedup ratio is claimed.

## Record history

- 2026-12-06 · Protocol and future origins frozen before target outcomes. Retrospective write-up of the separate August comparison; preserves metadata-only CSE correction, failed s3, superseded s4 and peer-repaired s5. Supplemental baseline capture remained preorigin.
- 2026-12-06 · Restored the canonical compute audit receipt after a local recheck changed only its source path. Scientific artifact hashes remain unchanged. Added a read-only CLI default and receipt-protection regressions; cleaned public prose spacing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-prospective-contest-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-prospective-contest-20261206.json)
