# Could a few launches or the meter clocks explain the result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-stress-20261229.html) · Feather reservoir seasonal transfer · 2026-12-29 · completed

Alternative clocks and strict release checks leave the annual direction unchanged.

## Question

Will the result withstand strict timing and support changes?

## Method

Check the same forecasts after removing all later inputs to the physical correction, including the latest hour withheld, alternate CDEC civil-clock interpretation at the autumn transition and stricter 50% release and 5% closure. Evaluate on complete unflagged targets, omitting consecutive two-week blocks and equally weighting unique verification dates. Keep the raw fixed standard clock primary. Report the 2023, 2024 and 2026 outcomes separately.

## Measured

Require lower overall and day-14 temperature error at FTA and the three lower Feather stations in every year against the pulse forecast. No damage over 0.05°C at a station, aggregate regression, additional daily misses or new false alarms in the established indicator windows. Use timing, trajectory and block stress checks. Report sparse support. This historical replay cannot by itself justify production.

## Results

With one additional hour withheld, FTA daily error fell by 0.0134°C in 2023, rose by 0.0058°C in 2024 and fell by 0.0228°C in 2026. The alternate civil interpretation gives changes of −0.0140, +0.0054 and −0.0230°C.

Giving each verification date equal weight preserves the annual direction. Omitting two-week launch blocks leaves improvements in all eight omissions in each of 2023 and 2026. Two of eight omissions turn 2024's loss into a gain.

## Physics

Uncertain clocks and nearby missing observations affect magnitude. The main difficulty appears during specific 2024 periods.

## Prediction

The correction still fails after guarding clock interpretation and repeated dates.

## Decision

Keep the timing audit and retain the raw comparison in full.

## Limitations

Research-only extension from 39 spring and midsummer launches to the distinct August 1 through November 19 daily starts in 2023, 2024 and 2026. None of the earlier two-pool target dates overlap the new targets. Autumn water temperatures have been studied with other forecasters. Only the new branch measurements are fresh inputs. Use pre-existing weather and station archives, new bounded CDEC release data, no USGS or 2025 data. No forecast, public model or warning change.

These dates were studied on other thermal methods. Air forcing was issued historically. Exact availability at launch of all original field observations and subsequent revisions is unresolved. No operational or biological conclusion.

## Reproduction

Use python -B verify_final.py public and the exact archived inputs and data layout in reproduce.md for numerical reproduction.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-stress-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-fall-stress-20261229.json)
