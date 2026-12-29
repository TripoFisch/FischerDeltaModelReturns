# How wide must forecast bands be in a new season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-interval-20261229.html) · River thermal pulses · 2026-12-29 · completed

The nominal 80% day 14 uncertainty bands missed one half or more of the new temperature means and most oxygen means.

## Question

Do the signed errors measured in summer describe the uncertainty for a different water regime?

## Method

Construct daily central 80% empirical intervals by lead using the earlier 2024 starts only. Keep day 14 distinct. Score the fixed estimates at every later period by coverage, width and an interval penalty. Keep overlapping days and nonoverlapping starts separate.

## Measured

Require narrower intervals with maintained coverage and smaller interval score than persistence on adequate samples. Empty or narrow evidence cannot establish calibration.

## Results

The 14 early 2024 launches gave day 14 widths of 2.035°C and 0.242 mg/L. On the two new periods these covered 48% and 50% for temperature, 34% and 22% for oxygen.

The day 14 interval penalty for temperature was 7.343 versus 8.136 holding in late 2024, then 9.733 versus 7.782 in late 2026. Only five independent forecasts were available in each late period.

## Physics

Changing seasonal conditions can move the mean outside a short calibration record.

## Prediction

The small empirical bands undercovered both measured quantities and did not keep a lower interval penalty.

## Decision

Reject these intervals for public use and retain the calibration check.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-interval-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-interval-20261229.json)
