# Does an oxygen pulse deserve a separate forecast when temperature is unavailable?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-oxygen-gap-20261229.html) · River thermal pulses · 2026-12-29 · completed

Allowing unpaired oxygen starts produced negative predictions and long false low-oxygen alerts.

## Question

Can an oxygen-only rule preserve the complete record without silently promoting obviously uncertain measurements?

## Method

Compare an independent oxygen-only launch using raw observations, event-specific missing forecasts and a status-preserving alternative that withholds launch when recent paired support vanishes. Score verified hours against all raw and paired records. Report any missed persistent screen and false calls; never impute observed conditions through the gap.

## Measured

Require the original held, clock and alert safeguards without sacrificing observed launch or target coverage. Reject the method for a material loss of coverage or unsupported low-oxygen interpretation.

## Results

The 62 paired starts miss 27 of 27 low forecast-days if raw oxygen targets are kept. Two more launches through the suspicious interval bring the count to 28. The independent oxygen rule misses 27 and adds 27 false calls, with 45 negative concentrations.

Across all 64 launches the pulse scored 1.421 mg/L over 12 hours against 1.103 holding. Clipping to the measurement range gave 1.420, preserving the extra false calls. Withholding the two affected launches removes those false calls and loses coverage.

## Physics

A calculation extending identical oxygen zeros as a daily cycle can create an impossible state.

## Prediction

The raw oxygen method fails on alert reliability and physical plausibility even when its support is wider.

## Decision

Reject silent substitution of a raw oxygen forecast. Explicitly report the measurement gap and low readings.

## Limitations

Feather River water quality at Thermalito Diversion Pool. Use only earlier CDEC values at 08 UTC and score the next 336 hours against later readings. May–July 2024 for initial selection, previously studied May–July 2026 for transfer and fresh August to October 2024 and 2026 dated station files for independent challenges. Exclude 2025. The input is an archive with possible revisions. Results are reconstructed forecasts, with no operational change or assessment of biological impact.

Only one to five nonoverlapping two-week starts per window. Identical zero readings at both WQ4 instruments in October 2026 make the oxygen comparison sensitive to the eligibility rule. No matching issued alternative was available.

## Reproduction

Follow reproduce.md with the original pinned data and native extension. The computational replica matched the receipt. Run python -B verify_final.py public for the complete offline public record check.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-waves-oxygen-gap-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-waves-oxygen-gap-20261229.json)
