# Does a heat correction have the right sign for the changing season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-direction-20261229.html) · Feather reservoir seasonal transfer · 2026-12-29 · completed

At FTA, projected cooling and warming have very different error patterns.

## Question

Is the effect independent of an earlier weather-driven correction or already represented?

## Method

Apply the same two-minus-one difference to the forecast before weather pulse treatment, to the pulse estimate, and in reverse as a negative control. Split calendar months and warming and cooling stages of the forecast using only the issued air inputs. Compare error decomposition into the cross term with previous error and squared size of the correction. Keep a half correction as a fixed attenuation alternative.

## Measured

Require lower overall and day-14 temperature error at FTA and the three lower Feather stations in every year against the pulse forecast. No damage over 0.05°C at a station, aggregate regression, additional daily misses or new false alarms in the established indicator windows. Use timing, trajectory and block stress checks. Report sparse support. This historical replay cannot by itself justify production.

## Results

When the forecast final week air was cooler than its starting value, the mean squared temperature error fell by 0.0908, 0.0078 and 0.0479°C² in 2023, 2024 and 2026.

On launches expecting warmer air it rose by 0.0749 and 0.0501°C² and then fell by 0.0417°C². Halving or reversing the entire correction failed the annual temperature gate.

## Physics

Cooling can remove surface buoyancy and allow deeper mixing. These contrasts alone cannot establish that mechanism or distinguish it from operating schedules.

## Prediction

The split by projected weather suggests a separate candidate. The fixed two-pool correction still fails transfer.

## Decision

Test warming and cooling separately with all six seasonal comparisons retained.

## Limitations

Research-only extension from 39 spring and midsummer launches to the distinct August 1 through November 19 daily starts in 2023, 2024 and 2026. None of the earlier two-pool target dates overlap the new targets. Autumn water temperatures have been studied with other forecasters. Only the new branch measurements are fresh inputs. Use pre-existing weather and station archives, new bounded CDEC release data, no USGS or 2025 data. No forecast, public model or warning change.

These dates were studied on other thermal methods. Air forcing was issued historically. Exact availability at launch of all original field observations and subsequent revisions is unresolved. No operational or biological conclusion.

## Reproduction

Use python -B verify_final.py public and the exact archived inputs and data layout in reproduce.md for numerical reproduction.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-direction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-fall-direction-20261229.json)
