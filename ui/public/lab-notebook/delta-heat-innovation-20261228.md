# Can yesterday's weather change improve tomorrow's temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-innovation-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Recent warming at adjacent stations did not provide a reliable next-day signal.

## Question

Does warming that appears at independent stations carry into a forecast after we remove the seasonal and tidal cycles?

## Method

Use the preceding 24-hour residual change of each interior station after subtracting its solar change. Require at least three peers other than the target. Predict an additional one-day tendency from the coefficient fitted to at most 56 consecutive prior daily changes, clipped to [0,1]. Apply it to the next 24 hours and compare persistence of that displacement, decay of the displacement over a single day, and a strictly local autoregressive tendency. Fall back to solar on poor coverage. Also use the existing flatline rule. Keep target and later readings away from training.

## Measured

As in delta-heat-independent-bias. Audit the last eligible training date and poison all later readings. Report the count and skill of each group excluding its largest contributing station.

## Results

In 2024 the regional tendency raised daily error 0.31% and 0.13% in the two groups. Local tendencies raised it 0.52% and 0.66%.

A transient signal improved those means 0.07% and 0.04%. It failed the broader comparison. In 2026 local tendency raised interior error 0.89%.

## Physics

A common change across thermometers can reflect yesterday's weather without predicting tomorrow.

## Prediction

The measured-temperature history alone did not provide robust weather information. The transfer audit reports counts and paired errors with the largest contributor removed.

## Decision

Reject these three tendencies.

## Limitations

Dedicated historical test on the public CDEC series for 12 Bay-Delta stations, not the existing reserved experiments. Calibrate no parameters against 2025. Use 2024 for exploratory tests and 2025 once as temporal transfer. Only as-of measurement dates are supported. Receipt times are unavailable. For each of the two years use 142 starts at 08 UTC July 1 to November 19 and 336 hours of verification through December 3. Require exactly the same valid times and at least 18 paired hours per day. Keep raw gaps, warnings and station counts. Use no centered reading filter on forecast inputs. Public forecasts, production and protected reserves are unchanged.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject these three tendencies.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-innovation-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-innovation-20261228.json)
