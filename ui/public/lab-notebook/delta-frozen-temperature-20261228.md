# Does the two-stage temperature correction transfer to an unopened season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-frozen-temperature-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The two-stage correction failed the unopened 2025 transfer.

## Question

The same-hour then residual correction passed both station groups in development seasons. Does it hold when weather and coverage differ?

## Method

Freeze the two-stage method called sequential as the only primary candidate before decoding 2025. The same-hour method called clock is a secondary check with unchanged rules. Hash all input and scoring scripts. Test training cutoffs and forecast arithmetic independently. Run 2025 once with no fitting against later dates. Report every arm for transparency, including failed alternatives. Re-evaluate week two, day fourteen, hourly, daily, site, issue month, nonoverlapping starts and temperature range mistakes.

## Measured

Require lower daily RMSE and MAE, and lower hourly RMSE overall, week two and day fourteen in both station groups, no increase on spaced full starts and no site or month loss above five percent. Compare with unchanged solar and repeat against the guard for interpretation. No promotion from an alternate method chosen after looking. Require separate evidence to update fish flags or operational forecasts.

## Results

The 2025 river error fell from 1.0429 to 1.0383°C. Interior error rose from 0.8527 to 0.8542°C. Day-14 interior error rose from 1.2195 to 1.2218°C.

At MRZ daily error increased by 5.54%. The same-hour secondary method also missed the joint requirements. Independent checks covered 111 supported station issues.

## Physics

Two favorable development seasons did not guarantee a stable phase correction across years.

## Prediction

The primary missed both a location threshold and the interior performance tests.

## Decision

Reject both corrections. Keep this transfer result fixed.

## Limitations

Dedicated historical test on the public CDEC series for 12 Bay-Delta stations, not the existing reserved experiments. Calibrate no parameters against 2025. Use 2024 for exploratory tests and 2025 once as temporal transfer. Only as-of measurement dates are supported. Receipt times are unavailable. For each of the two years use 142 starts at 08 UTC July 1 to November 19 and 336 hours of verification through December 3. Require exactly the same valid times and at least 18 paired hours per day. Keep raw gaps, warnings and station counts. Use no centered reading filter on forecast inputs. Public forecasts, production and protected reserves are unchanged.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both corrections. Keep this transfer result fixed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-frozen-temperature-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-frozen-temperature-20261228.json)
