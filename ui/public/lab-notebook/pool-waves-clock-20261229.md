# Does upstream information add skill beyond a common daily cycle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-clock-20261229.html) · River thermal pulses · 2026-12-29 · completed

Oxygen changes appeared to move preferentially from the upstream bend to the gate, with strong sensitivity to launch time.

## Question

Can observed changes distinguish movement through a pool from two thermometers warming in the same weather?

## Method

Remove the prior daily cycle from both launch histories, isolate upstream innovations and compare their translated response against daily repetition, reverse direction, shared cycles and adaptive delay. Include a post-launch deletion check, shifted clocks, and perturb one thermometer at a time.

## Measured

On the unchanged launches compare with the held value, prior daily mean and daily repetition. For a short-lead result require lower RMSE and MAE over hours 1–6 and 7–12 at the downstream site than all three controls, with one-hour and clock safeguards on each available date group. For an operational recommendation also require lower daily and day 14 error, complete support and no extra missed or false exposure alerts. Keep both fresh periods outside selection. No comparator model without an issue-matched record.

## Results

Forward oxygen error on late 2024 and 2026 paired data was 0.100 and 0.116 mg/L over 12 hours. Reversing station roles scored 0.158 and 0.170. Shared daily cycles scored 0.159 and 0.186 in the forward direction.

With one hour withheld the forward errors became 0.105 and 0.121. Shifting the launch by 12 hours changed them to 0.148 and 0.109, versus 0.137 and 0.174 holding. Future observations were removed in an independent start-history check.

## Physics

A change signal is directionally plausible. Common forcing and local operations could still produce different apparent phases at the two loggers.

## Prediction

Withholding one hour preserved the paired late-season advantage. The half-day shift did not preserve both gains.

## Decision

Keep direction and alternate launch times as controls for new windows.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-clock-20261229.json)
