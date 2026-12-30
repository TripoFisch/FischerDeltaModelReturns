# How uncertain is the change comparison when a thermometer is imperfect?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changebound-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Small time-varying errors could reverse the apparent daily-change difference. Reversing the gain in overall temperature would require larger shifts.

## Question

Could bounded, time-varying errors in otherwise accepted readings reverse a conclusion about daily changes?

## Method

A constant station bias cancels when two readings are differenced. Independent transients or drift across days do not. The same reading can contribute to the end of one daily change and the start of the next, so it must have the same perturbation in both uses.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

The extra mean squared error in changes at the added ten fresh thermometers was 0.000436°C². A worst-case pattern of individual reading errors of only 0.0063°C could neutralize that difference. A constant bias at any gauge cancels altogether when changes are measured.

For the full levels, reversing the advantage of the paired estimate over the original physical estimate required at least 0.138°C at the earlier six and 0.244°C at the ten under independent shifts. The corresponding thresholds with four-hour reporting delays were 0.1005 and 0.2400°C.

## Physics

The sign pattern follows an exact linear identity for the difference of squared errors with fixed predictions. Each accepted reading is perturbed once, even when it appears in consecutive 24-hour differences. This preserves cancellation across neighboring days.

## Prediction

These are worst-case bounds on a secondary squared metric. They neither estimate field errors nor imply that observation noise caused any particular miss. Separate effects on pre-issue assimilation are excluded.

## Decision

Retain the level and change comparisons together and flag the change difference as sensitive to small, varying measurement errors.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changebound.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:52:10.762159+00:00.
- 2026-12-30 · Retain the level and change comparisons together and flag the change difference as sensitive to small, varying measurement errors. Recorded at 2026-12-30T18:55:40.299764+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changebound-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changebound-20261230.json)
