# Is one forecast weather cell responsible for the air improvement?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changecells-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Omitting any one of three weather cells retained the average air advantage, though only a few launch comparisons were decisive.

## Question

What happens if we omit the western or one of the two inland weather cells when computing the serial regional mean?

## Method

The two western station observations share a model cell. The three weather trajectories have equal weight in the standard method. Dropping a trajectory reveals whether the improvement relies on one geographic regime. It is not permission to report a missing forecast as complete.

## Measured

Seven existing runs, with water and weather forecasts overlapping 334 hours on six and 332 on the last. At 30-minute tolerance there are 753 Sacramento, 748 Stockton, 733 Travis and 334 Rush Ranch air temperature matches. At 15 minutes Sacramento has 752. The daily check uses 94 monitored days with at least four time slots and at least two air stations each.

## Results

Registered before comparing these estimates.

At 30-minute matching, air error was 3.7112°C for the earlier pair and 3.6208°C for the full persistent mixture. Leaving out the western, southern or northern cell gave 3.6560, 3.6704 and 3.6145°C respectively.

The same ordering relative to the earlier pair held at 15 minutes and in the second week. With the western cell removed the forecast improved full-period error on four starts. The southern and northern omissions improved it on four and five, respectively.

Both western measured stations remain in every test. Removing one forecast trajectory does not remove its paired measurement.

## Physics

Equal geographic weights limit the influence of any one trajectory. The two western stations still occupy a shared forecast cell, so three grid values cannot resolve local differences in cooling or marine air.

## Prediction

The average air result cleared the registered trigger for a separate water study. Performance over individual starts did not support a general reliability claim.

## Decision

Proceed to a controlled water sensitivity study under all three omissions. Keep the strict missing-cell refusal in the offline interface.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Travis and Rush Ranch have different observed temperatures and share a model forecast grid cell. These are air temperature errors at reporting sites. Actual late deliveries remain unknown. The same development dates have informed earlier tests.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changecells.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T19:02:35.689960+00:00.
- 2026-12-30 · Proceed to a controlled water sensitivity study under all three omissions. Keep the strict missing-cell refusal in the offline interface. Recorded at 2026-12-30T19:10:16.906729+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changecells-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changecells-20261230.json)
