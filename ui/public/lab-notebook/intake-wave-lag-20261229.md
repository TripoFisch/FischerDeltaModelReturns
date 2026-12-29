# Do temperature disturbances pass the gates before reaching the hatchery?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-lag-20261229.html) · Diversion pool versus fish barrier temperatures · 2026-12-29 · completed

A one-day temperature difference gave a zero-hour peak between gate and hatchery in all four periods.

## Question

Do changes at WQ4 lead changes in ORF, and does a second signal reach Robinson Riffle later?

## Method

Test the physical timing hypothesis and estimate signed correlation against 1-, 6- and 24-hour changes at offsets from −24 to +36 hours. Compare WQ4 to ORF and FRA, WQ5 to WQ4 and ORF, and ORF to FRA. Select separate WQ4 travel candidates from 0–12 hours by 24-hour changes in spring 2024 only. Retain later maxima for diagnosis only.

## Measured

At least 120 pairs per reported lag. Use disjoint seven-day blocks to bracket the 24-hour change correlations at nominal lags and to count how often a positive peak occurs. Separate each period. No causal interpretation from correlation alone.

## Results

The strongest association led by seven to nine hours between WQ5 and WQ4. The ORF to FRA association peaked at 11, 15, 18 and 20 hours respectively.

At the nominal three hours from ORF to FRA, correlations of daily changes were 0.398, 0.358, 0.205 and 0.141. Weekly brackets crossed zero in every period.

## Physics

The longer apparent delay warrants testing an effective volume larger than the simple shallow reach. Peaks may reflect daily aliasing.

## Prediction

These estimates use entire measured periods and are timing diagnostics only.

## Decision

Test a frozen travel model before inferring a real storage volume.

## Limitations

Combine signed public inputs from prior diversion-pool and riffle studies only. The summer and autumn periods in 2024 and 2026 have already been studied. The new test is the transfer between instruments through the barrier and hatchery. No new external request, protected 2025 date, later water or model change. A shared signal can arise from common operations, instrumentation or weather, and logger depths remain unknown. Short-lead research only, no claim of an issued water forecast.

The pool loggers require paired temperature and oxygen. Apparent lags can reflect shared forcing or a reporting cycle. An association is insufficient to estimate actual travel time.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the paired pool measurements and offline trials.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-lag-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intake-wave-lag-20261229.json)
