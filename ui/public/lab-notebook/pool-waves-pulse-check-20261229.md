# How large is the oxygen gain away from missing observations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-pulse-check-20261229.html) · River thermal pulses · 2026-12-29 · completed

Week-block comparisons and separate launches support the late oxygen effect at the original time. The effect is weaker at another time.

## Question

Are the late season short-range gains robust to direction, clock, instrument uncertainty and overlapping launch histories?

## Method

Compare the frozen oxygen rule against all controls at each lead, across whole paired blocks, half-day and nonoverlapping starts and week-block resamples. Preserve the raw unpaired oxygen targets and oxygen-only histories as separate sensitivities. Test uniform offsets and drift between consecutive upstream days. No reselection for this check.

## Measured

On the unchanged launches compare with the held value, prior daily mean and daily repetition. For a short-lead result require lower RMSE and MAE over hours 1–6 and 7–12 at the downstream site than all three controls, with one-hour and clock safeguards on each available date group. For an operational recommendation also require lower daily and day 14 error, complete support and no extra missed or false exposure alerts. Keep both fresh periods outside selection. No comparator model without an issue-matched record.

## Results

On five disjoint starts in each late period the pulse scored 0.075 and 0.124 mg/L over 12 hours compared with 0.124 and 0.238 holding. Across 4,000 draws of nine occupied weeks the ranges in mean squared error change were −0.0234 to −0.0120 and −0.0548 to −0.0175 (mg/L)².

At 20 UTC the pulse lost to holding and the daily mean in late 2024. It also lost to the daily mean in the shifted summer trials. Earlier 2026 had substantial overlap with a loss under resampling.

## Physics

Only nine occupied blocks and very few independent events limit conclusions about a systematic transport effect.

## Prediction

The paired result is useful for another test. It cannot be assumed at arbitrary issue times or under upstream drift.

## Decision

Keep resampling, clock and shifted launch controls in the next independent trial.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-pulse-check-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-pulse-check-20261229.json)
