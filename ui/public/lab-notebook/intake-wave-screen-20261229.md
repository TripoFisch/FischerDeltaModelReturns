# Can the new observations prevent incorrect six-hour warnings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-screen-20261229.html) · Diversion pool versus fish barrier temperatures · 2026-12-29 · completed

The five-hour pulse did not alter six-hour warning counts.

## Question

Are sustained temperatures easier to detect on the first day than two weeks later?

## Method

Compare first-day and final-day calls at Robinson Riffle on complete days with at least six hours above 17.5°C. Count distinct dates, missed and false calls. Repeat with observed readings shifted ±0.3°C. Require the propagated pulse to vanish after the time interval supported by incoming measurements.

## Measured

The primary pulse starts at WQ4 and arrives two hours later at ORF and five hours later at FRA. Repeat yesterday's temperature by hour and add only the already observed change upstream versus that same hour a day earlier. Limit additions to arrivals supported at issue. Require ≥80% of daily launches usable and lower mean squared error than the last instantaneous observation, previous daily mean and previous daily pattern on paired first-arrival, six-hour and twelve-hour leads in 2024 fall and both 2026 periods. Require no extra misses or false alarms on six-hour exposure and no greater than 0.05°C added error on either clock alternative. Report day one and day 14 separately. No deployment.

## Results

First-day misses and false calls were 2 and 1 in autumn 2024, 4 and 3 in summer 2026, and 7 and 6 in autumn 2026 for both the control and direct pulse.

The three transfer periods had 10, 21 and 18 complete first days above 17.5°C for six hours. In autumn 2026 the ±0.3°C stresses changed that count to 14 and 24.

## Physics

A pulse limited to a few hours cannot directly correct temperatures two weeks later.

## Prediction

Every day-14 direct forecast remained identical to its own control.

## Decision

Do not change the warm-day warning.

## Limitations

Combine signed public inputs from prior diversion-pool and riffle studies only. The summer and autumn periods in 2024 and 2026 have already been studied. The new test is the transfer between instruments through the barrier and hatchery. No new external request, protected 2025 date, later water or model change. A shared signal can arise from common operations, instrumentation or weather, and logger depths remain unknown. Short-lead research only, no claim of an issued water forecast.

The pool loggers require paired temperature and oxygen. Apparent lags can reflect shared forcing or a reporting cycle. An association is insufficient to estimate actual travel time.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the paired pool measurements and offline trials.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-screen-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intake-wave-screen-20261229.json)
