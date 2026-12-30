# Did a different mix of gauges drive the apparent improvement?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeevents-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The gain remained with the same five reporting sites in each group for all seven launches. Most of the improvement came from carrying earlier air departures into the next day.

## Question

How much of the gain comes from persistent weather versus combining air before the heat solve, and do the gains hold if we keep the gauges fixed?

## Method

The field network changes from one forecast date to another. In a nonlinear thermal model, combining two weather trajectories before solving can differ from averaging completed forecasts. Both mechanisms are present in the promising run.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

With fresh inputs the complete five at the earlier locations improved from 0.51295 to 0.49551°C. The complete five among the additions went from 0.69264 to 0.66997°C. If all gauges receive equal weight regardless of launch participation, the six improved by 0.01724°C and the ten by 0.01580°C.

Among all ten, the 0.02303°C reduction in temperature error divided into 0.01788°C from persistence and 0.00515°C from averaging air before solving. The corresponding split of the 0.00491°C change improvement was 0.00269°C and 0.00222°C. The average unadjusted channel water improved by 0.00421°C.

The newer gauges regressed on 18 September for the level and on 18 September and 18 October for daily changes. The earlier six regressed on four starts in changes, despite a smaller average. Keeping only the continuously reporting five left three of those losses.

## Physics

Averaging across both possible orders of intervention partitions the score change exactly. It does not isolate atmospheric causes from sensor geometry. More of the improvement was present at the thermometer than in the channel calculation alone.

## Prediction

The additional gauges improved on most launches. The original thermometers still showed limited launch consistency in 24-hour changes. Small daily gains depend strongly on the weather event.

## Decision

Report both groups and keep the method offline. Verify individual weather episodes before making a wider claim.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeevents.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:57:37.198138+00:00.
- 2026-12-30 · Report both groups and keep the method offline. Verify individual weather episodes before making a wider claim. Recorded at 2026-12-30T18:59:30.467042+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeevents-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeevents-20261230.json)
