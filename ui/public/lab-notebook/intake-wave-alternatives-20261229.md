# Would the upstream bend or a slower crossing work better?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-alternatives-20261229.html) · Diversion pool versus fish barrier temperatures · 2026-12-29 · completed

The longer delay helped in autumn and lost in summer.

## Question

Is a single arrival time the wrong physical picture?

## Method

Compare WQ5 with seven additional hours, WQ4 with a three-point equally normalized spread over the nominal lag and neighbouring hours, a direct arrival at twice the delay and reversed sign. Compare adding the observed temperature difference to the latest reading rather than to the equivalent hour yesterday. Report how often each method changes a forecast.

## Measured

The primary pulse starts at WQ4 and arrives two hours later at ORF and five hours later at FRA. Repeat yesterday's temperature by hour and add only the already observed change upstream versus that same hour a day earlier. Limit additions to arrivals supported at issue. Require ≥80% of daily launches usable and lower mean squared error than the last instantaneous observation, previous daily mean and previous daily pattern on paired first-arrival, six-hour and twelve-hour leads in 2024 fall and both 2026 periods. Require no extra misses or false alarms on six-hour exposure and no greater than 0.05°C added error on either clock alternative. Report day one and day 14 separately. No deployment.

## Results

The first summer selected eleven hours to FRA. Over the first twelve forecast hours that lag gave 0.648°C error in autumn 2024, 0.674°C in summer 2026 and 1.013°C in autumn 2026.

In summer 2026 the slower crossing, spread and upstream bend alternatives gave 0.683, 0.598 and 0.928°C versus 0.545°C repeating yesterday's pattern.

## Physics

Changing distance and broadening the arrival distribution do not resolve variations in seasonal flow.

## Prediction

The fixed alternative did not improve every transfer.

## Decision

Test flow-dependent arrival instead of adopting an eleven-hour constant.

## Limitations

Combine signed public inputs from prior diversion-pool and riffle studies only. The summer and autumn periods in 2024 and 2026 have already been studied. The new test is the transfer between instruments through the barrier and hatchery. No new external request, protected 2025 date, later water or model change. A shared signal can arise from common operations, instrumentation or weather, and logger depths remain unknown. Short-lead research only, no claim of an issued water forecast.

The pool loggers require paired temperature and oxygen. Apparent lags can reflect shared forcing or a reporting cycle. An association is insufficient to estimate actual travel time.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the paired pool measurements and offline trials.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-alternatives-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intake-wave-alternatives-20261229.json)
