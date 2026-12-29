# Can an upstream sensor carry a forecast through a suspicious local signal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-recovery-20261229.html) · River thermal pulses · 2026-12-29 · completed

Two simple alternatives reduced the false alerts caused by initialization during the disputed interval. Both missed the remaining raw low day.

## Question

If raw oxygen gives an impossible forecast after a local gap, which launch-only strategies reduce false calls without concealing potential low oxygen?

## Method

Check each launch that has all 48 upstream and downstream oxygen hours but a missing paired temperature. Compare the unchanged forecast with a bounded version, holding the last paired local value, and shifting the recent upstream mean by the robust paired site offset. Use only observed history for the offset. Preserve the raw pre-issue oxygen as a separate status indicator, evaluate all raw and paired future readings, count missed and false alerts and label ambiguous conditions explicitly. All four periods are now development data.

## Measured

No operational inference unless the method preserves measured support and lowers raw and paired error without additional missed or false alerts on independent events. Never silently clear an observed low value.

## Results

On the extra October 6 and 7 launches, holding the last paired reading or a site-adjusted upstream mean reduced whole-horizon hourly error against all raw targets from 6.436 to 0.988 and 0.985 mg/L respectively. Holding the latest raw value scored 5.544.

Both alternatives avoided the pulse rule's 27 false low alarms on the two extra starts, but missed one apparent low day. At 12 hours holding the latest raw value still beat either alternative on raw targets. At 20 UTC starts there were three affected histories.

## Physics

A local measurement lapse is plausible, but a genuine local depletion cannot be dismissed with one nearby logger.

## Prediction

Only two extra launches and one disputed interval cannot verify that either fallback is reliable.

## Decision

Keep the warning unresolved and show the original measured state. Do not replace the sensor silently.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-recovery-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-recovery-20261229.json)
