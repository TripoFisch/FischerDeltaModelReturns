# What does a zero-oxygen measurement mean during a paired sensor outage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-zero-20261229.html) · River thermal pulses · 2026-12-29 · completed

A single unflagged 32-hour run contains every apparent oxygen measurement below 6 mg/L.

## Question

Did restricting the forecast to simultaneous water temperature and oxygen hide a genuine low-oxygen event at WQ4?

## Method

Audit the first unpaired observations from original date and flag fields, all sampled subhourly records and exact repeats across sites. Compare independent temperature support, gradients before and after and any counterpart at WQ5. Quantify the effect of including oxygen when temperature is absent and explicitly preserve the missing targets. Treat zeros as readings requiring corroboration.

## Measured

Do not reject a record solely for disagreeing with a forecast. Keep contradictory measurements and the raw-versus-paired score consequences visible, without concluding a fault or biological event without independent evidence.

## Results

From October 5 at 01:45 through October 6 at 09:30 in the 2026 source clock, WQ4 reported 128 consecutive quarter-hours at exactly 32°F and 0.0 mg/L. Adjacent readings were 53.3°F and 8.2 mg/L before, 55°F and 7.8 mg/L after. WQ5 recorded 7.6–8.0 throughout.

The original temperature screen omitted all 32 whole hours from paired support. Including them with the same 62 starts changed the 12-hour pulse error from 0.116 to 0.999 mg/L. The daily mean then scored 0.997.

## Physics

The paired zeros and adjacent changes warrant checking the instrument and telemetry. They cannot establish a local biological event or prove a fault.

## Prediction

The conclusion changes materially with the record policy. Neither interpretation is a verified measurement of what actually occurred at the dam.

## Decision

Preserve raw readings, disclose unresolved status and seek corroboration before assigning a biological interpretation.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-zero-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-zero-20261229.json)
