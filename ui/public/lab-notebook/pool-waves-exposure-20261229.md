# Can the pool forecast anticipate hours of warm water and low oxygen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-exposure-20261229.html) · River thermal pulses · 2026-12-29 · completed

The short-range gain did not deliver a reliable warning of six hours at or above the 16°C temperature screen.

## Question

How often do the forecasts miss sustained changes at the diversion dam, and how often do they predict events that never happen?

## Method

Compare counts of daily exposure and sustained hours at the prior dissolved oxygen screens and temperature scenarios. Include combined signals, apparent sensor flats, missing periods and uncertainty near the screen. Record the number of independent events and the effect of common clock changes.

## Measured

Require observed positive and negative events, no loss in recall or false alarms against the controls and robust duration error before considering a change. Diagnostic screens alone cannot establish harm or biological safety.

## Results

Only three distinct warm days qualified in each late period. The selected temperature forecast missed 29 of 31 and 41 of 42 repeated forecast-day cases, with 12 and 27 false calls. Holding missed 29 and 42, with 26 and zero false calls.

No paired day reached the 6 mg/L oxygen screen. Counting independent oxygen instead added two apparent low days in 2026. The 9.5 mg/L scenario often had few or no negative examples.

## Physics

These screen values test duration, with no inference about species harm or regulatory compliance.

## Prediction

Neither the warm alert nor the low-oxygen comparison satisfied the original protection against extra misses and false calls.

## Decision

Do not use these trajectories for fish exposure warnings.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-exposure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-exposure-20261229.json)
