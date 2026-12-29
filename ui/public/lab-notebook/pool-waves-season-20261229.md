# Can a fixed short-lead method survive a new season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-season-20261229.html) · River thermal pulses · 2026-12-29 · completed

A fixed oxygen method passed short-lead checks on paired late-season readings while temperature and the full 14-day requirements failed.

## Question

Which WQ4 gains survive later observations outside the initial study windows?

## Method

Keep all kernels, launch windows, controls and the 2024 summer selection fixed before opening late-season station files. Run CDEC 2024 and 2026 August to October replays against common measurements and report every failure, conditional support and disjoint starts.

## Measured

On the unchanged launches compare with the held value, prior daily mean and daily repetition. For a short-lead result require lower RMSE and MAE over hours 1–6 and 7–12 at the downstream site than all three controls, with one-hour and clock safeguards on each available date group. For an operational recommendation also require lower daily and day 14 error, complete support and no extra missed or false exposure alerts. Keep both fresh periods outside selection. No comparator model without an issue-matched record.

## Results

Selection used 14 early 2024 starts. The later comparison used 33 starts from the previously seen 2026 season and 62 of 64 planned launches in each new August–October period.

Late paired oxygen error fell from 0.165 to 0.100 and 0.219 to 0.116 mg/L relative to holding. Temperature first improved from 0.504 to 0.454 and 0.356 to 0.307°C at hours 1–6, then worsened from 0.722 to 1.056 and 0.601 to 0.963°C at hours 7–12.

## Physics

A contributing thermometer signal can arrive before the next cycle invalidates an assumed upstream history.

## Prediction

The fixed pulse does not support a broad temperature or oxygen claim. The oxygen result also changes when unpaired readings are counted.

## Decision

Require a separate test with explicit raw oxygen support before adoption.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-season-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-season-20261229.json)
