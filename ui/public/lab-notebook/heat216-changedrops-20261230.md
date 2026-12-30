# Which heat terms account for the missed temperature changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changedrops-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

At the ten newer thermometers the paired weather estimate missed a little more of the daily change. The difference came chiefly from changes in the daily average rather than swings within a day.

## Question

Are the errors in daily changes caused by the arrival of heat from other channels, by local water exchange, or by the timing of the solar and tidal cycles?

## Method

A point estimate consists of the starting temperature, the local air-driven water response, heat carried from other channels and the response to sunlight and tide. Splitting a modeled change into these contributions can distinguish a regional daily bias from errors within a day.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

At ten sites with fresh reports, error in 24-hour changes rose from 0.35217 to 0.35313°C. The change at the earlier six went from 0.24729 to 0.24711°C. The corresponding differences at both groups could be positive or negative under whole-launch resampling.

At ten gauges with fresh reports, extra squared error averaged 0.000436°C². Changes in daily means contributed +0.000594°C² and within-day variations −0.000158°C². A second partition gave +0.000360°C² from the transferred trend, +0.000077°C² from light and tide and about −0.000001°C² from bulk water. The individual launches had much larger, opposing bulk-water effects.

For the newer gauges, squared change error fell 0.000701°C² in week one and rose 0.001416°C² later. Both day and night worsened. The same signs appeared with a four-hour delay and at the five gauges present on every launch.

## Physics

The additive calculation reconciles changes of the full fitted reading. The two partitions share the same errors and cannot be added to one another. Their magnitudes depend on the covariance of terms and provide no causal hydraulic attribution.

## Prediction

The paired weather still improved temperatures overall. A 0.001°C difference in daily changes cannot distinguish a sensor limitation from a model fault, let alone establish superiority.

## Decision

Investigate how donor temperatures enter the slower signal and how heat arrives through the different branches. Avoid calibrating a time shift to a gauge.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changedrops.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:34:28.647660+00:00.
- 2026-12-30 · Investigate how donor temperatures enter the slower signal and how heat arrives through the different branches. Avoid calibrating a time shift to a gauge. Recorded at 2026-12-30T18:37:46.458230+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changedrops-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changedrops-20261230.json)
