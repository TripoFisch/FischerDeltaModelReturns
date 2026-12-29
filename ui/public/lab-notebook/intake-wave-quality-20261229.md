# Does a missing hour change the inferred value of an upstream instrument?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-quality-20261229.html) · Diversion pool versus fish barrier temperatures · 2026-12-29 · completed

Clock shifts and completeness did not rescue the short arrival calculation.

## Question

Is apparent improvement robust to clock or station quality?

## Method

Test civil labels with the uncertain final hour withheld and a separate one-hour embargo. Compare complete unflagged targets, paired dates and non-overlapping starts. Preserve the suspected WQ outage and missing periods. Track physical support explicitly.

## Measured

The primary pulse starts at WQ4 and arrives two hours later at ORF and five hours later at FRA. Repeat yesterday's temperature by hour and add only the already observed change upstream versus that same hour a day earlier. Limit additions to arrivals supported at issue. Require ≥80% of daily launches usable and lower mean squared error than the last instantaneous observation, previous daily mean and previous daily pattern on paired first-arrival, six-hour and twelve-hour leads in 2024 fall and both 2026 periods. Require no extra misses or false alarms on six-hour exposure and no greater than 0.05°C added error on either clock alternative. Report day one and day 14 separately. No deployment.

## Results

After withholding the last hour the first twelve hours of the autumn 2024 riffle forecast gave 0.861°C versus the 0.712°C repeated-day control. A civil clock gave 0.852 versus 0.704°C.

The autumn 2026 complete unflagged comparison gave 1.068 versus 1.014°C. Only 15 of 39 first-summer launches had full arrival support at the riffle.

## Physics

Incomplete paired gate records limit what can be learned during the selection period.

## Prediction

The short delay lost even on well-supported hours.

## Decision

Keep clock and support checks for the next comparison.

## Limitations

Combine signed public inputs from prior diversion-pool and riffle studies only. The summer and autumn periods in 2024 and 2026 have already been studied. The new test is the transfer between instruments through the barrier and hatchery. No new external request, protected 2025 date, later water or model change. A shared signal can arise from common operations, instrumentation or weather, and logger depths remain unknown. Short-lead research only, no claim of an issued water forecast.

The pool loggers require paired temperature and oxygen. Apparent lags can reflect shared forcing or a reporting cycle. An association is insufficient to estimate actual travel time.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the paired pool measurements and offline trials.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intake-wave-quality-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intake-wave-quality-20261229.json)
