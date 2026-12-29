# Are new temperature and oxygen gains robust to sensor support?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-robustness-20261229.html) · River thermal pulses · 2026-12-29 · completed

The two late periods had full pairs on 62 of 64 starts apiece. An apparent gap and ordinary measurement shifts can outweigh the forecast gain.

## Question

Do paired observation gaps, unresolved point location, daily starts and apparent sensor offsets control the result?

## Method

Retain raw CDEC units, flags, equal runs and isolated changes. Repeat the fixed comparison on complete unflagged periods, a civil clock and a one-hour withholding. Quantify independent thermometer and oxygen perturbations and keep failures visible.

## Measured

On the unchanged launches compare with the held value, prior daily mean and daily repetition. For a short-lead result require lower RMSE and MAE over hours 1–6 and 7–12 at the downstream site than all three controls, with one-hour and clock safeguards on each available date group. For an operational recommendation also require lower daily and day 14 error, complete support and no extra missed or false exposure alerts. Keep both fresh periods outside selection. No comparator model without an issue-matched record.

## Results

The late WQ4 oxygen archive contained 1,942 eligible hourly readings in 2024 and 1,943 in 2026. Paired temperature reduced 2026 support to 1,911. No selected hour had a warning flag. The paired control also survived a shifted clock and removing the final input hour.

A uniform upstream offset cancels out of an oxygen change. Moving just the last upstream day by +0.3 mg/L raised the 12-hour errors from 0.100 and 0.116 to 0.220 and 0.225 mg/L. The shift is a sensitivity, not a manufacturer tolerance.

## Physics

Measurement support and stability are critical when the useful oxygen signal is small.

## Prediction

The improvement cannot be treated as robust to a change in zero or sensor behavior within the launch history.

## Decision

Retain the instrument tests and explicit completeness criteria.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-robustness-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-robustness-20261229.json)
