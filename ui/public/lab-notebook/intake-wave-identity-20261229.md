# Do the upstream loggers and hatchery thermometer agree?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-identity-20261229.html) · Diversion pool versus fish barrier temperatures · 2026-12-29 · completed

The gate and hatchery temperature series are closely related but numerically distinct.

## Question

Is one station merely repeating another, or could it provide an earlier signal?

## Method

Align the original hourly CDEC samples from WQ5, WQ4, ORF and FRA on the same standard clock. Keep the existing paired oxygen and temperature screen at WQ sites. Record valid hours, flags, missingness, quantization, exact agreement, simultaneous differences and repeated-value runs. Keep separate calendar support.

## Measured

At least 120 paired hours for a diagnostic. Identical rounded values cannot by themselves establish common equipment.

## Results

In summer 2024 only 701 gate hours survived the paired screen, against 1,909 hatchery hours. Of 690 matched readings just 40 were identical. Their root mean square difference was 0.291°C.

In autumn 2026 the sites shared 1,909 hours. Only 58 were identical. Their root mean square difference was 0.427°C. Both archives had 0.1°F spacing.

## Physics

A common water supply or data path is possible. The exact logger depths are unknown.

## Prediction

These observations support a test of relative timing.

## Decision

Keep gauges distinct and retain missing data.

## Limitations

Combine signed public inputs from prior diversion-pool and riffle studies only. The summer and autumn periods in 2024 and 2026 have already been studied. The new test is the transfer between instruments through the barrier and hatchery. No new external request, protected 2025 date, later water or model change. A shared signal can arise from common operations, instrumentation or weather, and logger depths remain unknown. Short-lead research only, no claim of an issued water forecast.

The pool loggers require paired temperature and oxygen. Apparent lags can reflect shared forcing or a reporting cycle. An association is insufficient to estimate actual travel time.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the paired pool measurements and offline trials.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-identity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intake-wave-identity-20261229.json)
