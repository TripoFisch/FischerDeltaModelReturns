# Can a measured upstream pulse improve the first twelve hours?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-arrival-20261229.html) · River thermal pulses · 2026-12-29 · completed

The direct shear-pulse rule won its early selection and then failed to transfer the temperature signal reliably.

## Question

How much of the lower thermometer signal can be forecast by translating changes at the upstream bend?

## Method

Compare delay over the mapped length with straight-line, persistence, mean and daily repetition. Forecast temperature only at WQ4 using observations at WQ5 and WQ4 up to launch. Freeze the simple delay assumptions before development, test reverse direction and alternative clocks.

## Measured

On the unchanged launches compare with the held value, prior daily mean and daily repetition. For a short-lead result require lower RMSE and MAE over hours 1–6 and 7–12 at the downstream site than all three controls, with one-hour and clock safeguards on each available date group. For an operational recommendation also require lower daily and day 14 error, complete support and no extra missed or false exposure alerts. Keep both fresh periods outside selection. No comparator model without an issue-matched record.

## Results

During 14 May–July 2024 starts, temperature error over hours 1–12 was 0.421°C versus 0.704 holding, 0.772 using a daily mean and 0.797 repeating the daily cycle. A single seven-hour delay with a local anchor scored 0.768°C.

On 33 early 2026 starts the selected method scored 0.791°C versus 0.373 holding. On the two new periods it scored 0.813 and 0.715°C versus 0.623 and 0.494 holding.

## Physics

A local intercept can preserve the latest reading while applying an inappropriate incoming pulse later in the day.

## Prediction

The first six hours improved in both new periods. The next six made the full twelve worse than holding.

## Decision

Reject a fixed direct shear pulse as a general temperature forecast.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-arrival-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-arrival-20261229.json)
