# Do better average forecasts predict the strongest temperature change at the right time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changepeaks-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The new weather placed the biggest changes closer on average, but the raw channels were better at predicting their size.

## Question

Does the weather adjustment improve the timing and size of the strongest observed daily warming or cooling in each forecast?

## Method

A forecast can get the average temperature right and still miss a rapid transition. A daily change signal may be noisy. Compute differences exactly one day apart at identical clocks, average by occupied hour, then average those hourly changes over each lead day. Timing is evaluated in forecast days, without shifting the predictions.

## Measured

Daily averaging requires 18 simultaneous hourly slots and at least seven eligible days per comparison. The earlier six contributed 39 comparisons, the ten contributed 40 including 35 at the five complete sites. Changes of at least 0.5°C left nine comparisons on four starts at six and 17 on seven starts at ten.

## Results

Registered before comparing these estimates.

At six fresh sites the average timing miss fell from 3.62 days for the pair to 3.02 days, and at ten it fell from 2.74 to 2.54 days. The shares within one day reached 42.4% and 57.1%. Seven-start central 95% differences versus the pair ranged from −1.86 to +0.29 days and −0.86 to +0.26 days.

The mixed-air peak magnitude errors were 0.2715°C at six and 0.3494°C at ten. Corresponding raw channel predictions missed by 0.2268 and 0.2896°C but had larger timing errors of 4.92 and 3.69 days.

For the 17 larger transitions at ten fresh sites the original physical estimate missed timing by 2.54 days versus 2.93 for the new approach. At four hours of delay the new result on all events here missed by 2.56 days, worse than the paired 2.51 and original 2.30 days.

## Physics

Large changes combine advected water, local heating and the instrument's position. A forecast can predict the largest departure reasonably well while placing it on a different day. The point correction prioritizes conditions near the sensor and can suppress extremes present in the bulk channel.

## Prediction

The error on the observed peak day fell from 0.3587 to 0.3458°C at six and 0.4952 to 0.4770°C at ten with fresh inputs. Peak timing was not consistently better than both previous methods.

## Decision

Keep the adjusted thermometer experimental. Test whether the simulated channel's stronger amplitudes can help without losing timing or overall coverage.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

Of all 94 station and launch combinations including the additional survey, 79 had a cooling event as their largest change. Correct sign alone can overstate success. The largest change can occur on a different day when observed effects are nearly tied.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changepeaks.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T19:13:32.903044+00:00.
- 2026-12-30 · Keep the adjusted thermometer experimental. Test whether the simulated channel's stronger amplitudes can help without losing timing or overall coverage. Recorded at 2026-12-30T19:17:22.756703+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changepeaks-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changepeaks-20261230.json)
