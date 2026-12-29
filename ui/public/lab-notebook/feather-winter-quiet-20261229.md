# Can brief changes in the outlet registers be distinguished from a moving wave?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-quiet-20261229.html) · Feather River seasonal transfer · 2026-12-29 · completed

Reducing the effect of small upstream changes helped some quiet intervals and lost genuine changes elsewhere.

## Question

Do quiet periods favor a no-change forecast and does this transfer to active periods without missing a real step?

## Method

Preserve the previous numerical disagreement change tests. Compare a registered change threshold, a 24-hour noise threshold using the median absolute deviation of historical source changes, and a dual-path detector preserving significant outlet changes when the total remains flat. Combine only with the zero-conflict candidate. Repeat in every winter, 2022 summer and the three known 2023, 2024 and 2026 summers without adjusting constants. Report earlier cutoffs and adverse change directions.

## Measured

Do not promote on the development samples. Retain a candidate for fresh tests only after flagging all losses. Preserve both original and broader support alongside each other.

## Results

The noise rule reduced summer 2022 RMSE from 1.527 to 1.505 m³/s and mean absolute error from 0.783 to 0.692. It missed three additional changes in summer 2023.

The threshold-only rule tied holding in winter 2023 but raised 2024 winter RMSE from 6.644 to 7.309. Keeping large changes from either outlet instead gave 6.973.

## Physics

Small changes can be genuine despite a steady total. Past variability is an imperfect measure of channel noise.

## Prediction

These post-comparison trials did not meet the false-change and error criteria across the seven periods.

## Decision

Do not suppress all small changes. Separate station disagreement from real distributed river response.

## Limitations

Use bounded public CDEC records on Jan 4 through day 63 after Jan 4 in each of 2022, 2023 and 2024. All dates precede the March clock change. Leave the first week for history. Also test the 63 days from May 12, 2022 separately because earlier summer GRL and THA training saw parts of that interval. The 2018–20 summers lack published TFB and TAB hourly records. Use fixed standard JSON observation time and both 1 and 2 hours withheld. Add a civil-time sensitivity in summer only. Data delivery times are unknown. Use neither 2025 nor externally reserved dates. No production changes.

These are reconstructed launches, with no claim that every gauge sample arrived by the stated cutoff. Weekly resampling cannot separate all storm and overlapping-lead dependence. No direct competitor product was included in this experiment.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the exact offline rerun. The 24 California archives, earlier Gridley inputs and protected plan hashes are listed in the receipts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-winter-quiet-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-winter-quiet-20261229.json)
