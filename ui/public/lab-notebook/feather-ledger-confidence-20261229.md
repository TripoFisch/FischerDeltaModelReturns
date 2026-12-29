# How much evidence is there for earlier arrival improvements?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-confidence-20261229.html) · Feather release accounting · 2026-12-29 · completed

The direction of the short-lead gain survived removing individual weeks, but the 2026 effect was smaller than the resampling uncertainty.

## Question

Do weaker and stronger release-response methods really differ across independent intervals?

## Method

Use complete weekly launch blocks on the original 1–6 and 12-hour rolling forecasts. Compare the three-hour control, six-hour fallback, all new low-flow delay alternatives and their exact matched paired losses. Use 2,000 paired week-block bootstrap draws and all leave-one-week-out deletions. Repeat for daily 14-day estimates using disjoint two-week launch blocks and report small block counts. These are dependence sensitivities, not p-values.

## Measured

Keep descriptive sensitivity ranges distinct from measurement accuracy and independent validation. Do not promote a result driven by one week or relying on a small number of blocks.

## Results

Across ten full weeks per year, the 95% paired resampling ranges for the change in RMSE were −1.535 to −0.252, −0.152 to −0.002 and −0.045 to +0.001 m³/s. Each compares the spread low-flow arrival with the previous three-hour forecast.

After each single-week deletion the ranges stayed below zero. The longer-horizon checks have only four complete two-week launch blocks in each year.

## Physics

Blocks reflect sampling variability and shared storms. They do not measure instrument accuracy or remove common source errors.

## Prediction

The 2023 gain is larger and more stable than those of 2024 and 2026. The 14-day evidence does not support a blanket improvement.

## Decision

Require independent replication of the exact fixed rule before any adoption.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-confidence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-confidence-20261229.json)
