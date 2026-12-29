# Can temperatures improve when operations or heating change after dawn?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-temperature-gap-20261229.html) · River thermal pulses · 2026-12-29 · completed

A two-path forecast cut first-12-hour temperature error by 20–39% against holding in four known periods. It still missed warm episodes.

## Question

Can a delayed signal be used briefly without carrying a stale upstream temperature offset for two weeks?

## Method

Both fresh periods have been inspected. Treat them as development only for new rules. Test separate finite dawn pulse with daily storage decay, switch to a slower hydraulic prior at late hours, and a launch-only estimate of input coherence. Keep controls and weather-free scope. Compare errors by lead, time shift and exposure count on all available periods.

## Measured

On the unchanged launches compare with the held value, prior daily mean and daily repetition. For a short-lead result require lower RMSE and MAE over hours 1–6 and 7–12 at the downstream site than all three controls, with one-hour and clock safeguards on each available date group. For an operational recommendation also require lower daily and day 14 error, complete support and no extra missed or false exposure alerts. Keep both fresh periods outside selection. No comparator model without an issue-matched record.

## Results

The rule begins with a seven-hour arrival distribution, then shifts toward a half-capacity 15.8-hour path between hours three and eight. Errors fell from 0.704 to 0.427, 0.373 to 0.282, 0.623 to 0.428 and 0.494 to 0.394°C.

The early 2026 delay safeguards failed. Fading the pulse after twelve hours reduced late-period false alarms from 25 and 25 to 1 and 13, with missed warm periods rising from 29 and 41 to 30 and 42. Coherence weighting and an expiring dawn response did not pass every period.

## Physics

Faster and slower water pathways are plausible. The separate velocities and arrival weights are hypotheses selected with knowledge of the outcomes.

## Prediction

All four periods are now development data. Days of warm water and day 14 temperature remain poorly constrained.

## Decision

Pre-register exactly this two-path candidate on untouched dates. No operational change.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-temperature-gap-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-temperature-gap-20261229.json)
