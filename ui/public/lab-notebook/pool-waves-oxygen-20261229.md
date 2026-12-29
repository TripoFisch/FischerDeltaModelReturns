# Does the same transport explain dissolved oxygen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-oxygen-20261229.html) · River thermal pulses · 2026-12-29 · completed

The forecast of arriving day-to-day oxygen changes beat the saturation and reaction alternatives on both new paired periods.

## Question

Does dissolved oxygen follow temperature with the same lag or does its varying saturation deficit carry additional information?

## Method

Test direct movement of oxygen, changes relative to freshwater saturation, and native-column equilibration sensitivities at several assumed depths. Compare temperature and oxygen against the three persistence controls independently. Check concentration biases and paired station coverage.

## Measured

On the unchanged launches compare with the held value, prior daily mean and daily repetition. For a short-lead result require lower RMSE and MAE over hours 1–6 and 7–12 at the downstream site than all three controls, with one-hour and clock safeguards on each available date group. For an operational recommendation also require lower daily and day 14 error, complete support and no extra missed or false exposure alerts. Keep both fresh periods outside selection. No comparator model without an issue-matched record.

## Results

The 12-hour oxygen errors were 0.100 and 0.116 mg/L in late 2024 and 2026. Transporting the departure from local saturation gave 0.101 and 0.117. The native reaction in the full-depth scenario gave 0.177 and 0.232.

The reduced hourly recurrence matched direct native calculations within 6 × 10⁻¹³ mg/L. Early 2026 still scored 0.094 against 0.071 holding. No oxygen advantage over the daily mean persisted through day 14.

## Physics

A pre-launch change can carry information briefly. The data do not identify a site-specific atmospheric or biological exchange rate.

## Prediction

The transient gain depends on launch period and usable sensor pairs.

## Decision

Keep the pulse as a research control and withhold any operational dissolved oxygen change.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-oxygen-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-oxygen-20261229.json)
