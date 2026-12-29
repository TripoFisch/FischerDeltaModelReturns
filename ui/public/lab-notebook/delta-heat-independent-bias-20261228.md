# Can a repeated clock error be distinguished from real weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-independent-bias-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Correcting the clock and then the residual passed both development seasons.

## Question

The 2026 same-hour correction helped every interior station but the improvement was small. Is an apparent bias tied to a recurring time, or to slowly varying weather?

## Method

Compare the existing same-hour and day-one forecast-error corrections with three alternatives. Use the common signed part of the two biases, since distinct clocks may disagree. Separately subtract the robust day-one forecast error after removing the recurring same-hour correction that was available at its own issue. Third apply the same-hour correction only to the daily constituent, tapering its effect after one daily cycle. Apply the same causal flatline reconstruction on an alert in each arm. Compare against unaltered solar, guard alone and the original hold and tide baselines. Use 2026 development and 2024 exploration before locking a 2025 transfer evaluation.

## Measured

Require a reduction in both groups on full and second-week RMS, full MAE and day 14, no worse spaced full-window daily RMS and no 5% monthly or site losses. Report the lead curve and range-flag changes including the unchanged groups. Repeated performance must survive a later independent check. Never combine the one July gain with general skill.

## Results

The sequential method cut daily RMSE by 1.03% and 0.46% for the 2024 river and interior groups. In 2026 the raw-control reductions were 11.45% and 0.87%, including Freeport.

Against the guarded control, the 2026 river gain was just 0.94% (1.0972 to 1.0868°C). Day-14 errors fell in both groups and years.

## Physics

The recurring hour and the completed error can capture different effects. Weather persistence may mimic bias.

## Prediction

Both development checks passed but the errors are correlated across issue dates.

## Decision

Freeze the two-stage method as primary for the 2025 transfer test.

## Limitations

Dedicated historical test on the public CDEC series for 12 Bay-Delta stations, not the existing reserved experiments. Calibrate no parameters against 2025. Use 2024 for exploratory tests and 2025 once as temporal transfer. Only as-of measurement dates are supported. Receipt times are unavailable. For each of the two years use 142 starts at 08 UTC July 1 to November 19 and 336 hours of verification through December 3. Require exactly the same valid times and at least 18 paired hours per day. Keep raw gaps, warnings and station counts. Use no centered reading filter on forecast inputs. Public forecasts, production and protected reserves are unchanged.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Freeze the two-stage method as primary for the 2025 transfer test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-independent-bias-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-independent-bias-20261228.json)
