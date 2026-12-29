# What did NOAA actually issue for Gridley?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-sources-20261229.html) · Gridley flow · 2026-12-29 · completed

Gridley forecasts exist at the later dates, with genuine gaps in the earlier record.

## Question

Which archived Feather and Yuba River forecasts supplied Gridley discharge and reservoir inflow before the intended launch?

## Method

Read only NOAA FeatherYuba dated CSV and hourly ensemble archives for the fixed cycles. Preserve URL, issue, modification evidence, hash, target times, station and variable labels. Check provider units, member counts, gaps, forecast horizon and publication before the launch. Compare the deterministic product, ensemble mean and median on genuinely supported targets. Record any unavailable or incompatible provider explicitly. Bound downloads to selected ZIP files totaling at most 80 MB and a separate small set of CDEC station queries. Fixed cycles begin at 12 UTC the day before the 08 UTC launch. Analyze May 26, June 9, July 1 and August 3 in 2023 for development, then the same dates in 2024 and 2026. Add February 1, February 15, March 1 and March 15 of 2026 after locking, provided the archives are supported and outside any protected date. Preserve unsupported starts. For the initial six hours also retain event-triggered starts when the previously defined pulse threshold is crossed using only earlier measurements. Use all raw eligible hours, including unfavorable ones.

## Measured

No replacement cycles, uncontrolled time shifts, imputation of verification readings or unreported short horizons. Exclude products without adequate time evidence from fair paired comparisons.

## Results

None of the four summer 2023 FeatherYuba cycles contained a GRIC1 forecast. The 2024 and 2026 ensembles covered all twelve later starts.

Two summer 2026 deterministic archives missed the launch cutoff. Eligible deterministic traces stop at hour 220 after launch. The ensemble continues to hour 336.

## Physics

GRIC1 measures downstream flow. ORDC1 is a reservoir inflow and cannot replace it.

## Prediction

Only the eligible Gridley hours can support a comparison.

## Decision

Keep exact dated support, separated by product.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-sources-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-sources-20261229.json)
