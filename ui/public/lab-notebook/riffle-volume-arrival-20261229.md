# Does the older inflow temperature belong in the launch state?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-volume-arrival-20261229.html) · Travel-time hypothesis at Robinson Riffle · 2026-12-29 · completed

Accounting for the incoming water improved first-day predictions in four autumns.

## Question

Can the already measured water behind a lagged gauge improve its future daily temperature?

## Method

Keep the earlier three-day bounded intake calendar. Compare future source means at the lagged departures with the lagged source mean responsible for the previous measured day. Use previously measured values before the issue and the repeated latest source cycle about each forecast mean thereafter. Use the earlier attenuation and air response unchanged. Delays longer than 72 hours or incomplete source support fall back to the original calculation.

## Measured

Require lower root mean square error over all leads and day 14 than both the matched instantaneous forecast and last daily mean in 2024 and 2026 with issued air. Also require no deterioration above 0.05°C in 2021–23, at least 80% physical support, no added six-hour false calls or misses against both baselines, and no added 0.05°C error in the disjoint, unflagged and embargo tests. A plausible lag must also improve the first 24 hours. All results are exploratory and cannot change live behavior.

## Results

Across 2021, 2022, 2023, 2024 and 2026 the first-day errors changed from 0.297, 0.382, 0.830, 0.523 and 0.632°C to 0.318, 0.283, 0.683, 0.364 and 0.615°C.

In 2024 delaying the measured change alone gave 0.897°C over all leads and 0.819°C at day 14 versus 0.928 and 0.833°C. In 2026 it gave 1.196 and 1.461°C versus 1.207 and 1.464°C.

## Physics

The launch reading may represent older water. Delaying a future objective as well can duplicate an operating lead.

## Prediction

The measured-only alternative helped in both later trials, but the primary full delay missed the 2026 day-14 requirement.

## Decision

Preserve the measured-only change for a fresh comparison.

## Limitations

A 2024 early-summer timing diagnostic gave an eleven-hour lead from hatchery to riffle. Use only that estimate and the median positive initial flow for those 39 starts to specify effective volume. Freeze before evaluating the new projection. Use the same public and previously studied instruments and dates, five autumn periods, no new requests or 2025 observations. The earlier 2021–22 periods lack issued weather inputs in this archive. The diagnostic does not establish real geometry or a travel time.

The effective volume comes from a timing association. Surveyed depth is unknown. Some temperatures were previously studied. Air forcing differs between the earlier and later archives.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original study archives, weather and water data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-volume-arrival-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-volume-arrival-20261229.json)
