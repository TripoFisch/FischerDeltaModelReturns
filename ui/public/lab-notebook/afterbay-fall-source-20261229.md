# Does the upstream temperature explain the day-14 miss below the junction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-source-20261229.html) · Feather reservoir seasonal transfer · 2026-12-29 · completed

The projected release component increased FTA error in all three years.

## Question

Can a completely different heat memory benefit when the inlet is colder than release water?

## Method

Evaluate slower and stronger vertical heat exchange as physical high-risk alternatives. Decompose the two-pool correction into response to projected air change alone, forecast release alone and their interaction. Compare the original weather-only pulse estimate with each result. Hold unknown boundary schedules at their initial state for a sensitivity test and never use measured future flows.

## Measured

Require lower overall and day-14 temperature error at FTA and the three lower Feather stations in every year against the pulse forecast. No damage over 0.05°C at a station, aggregate regression, additional daily misses or new false alarms in the established indicator windows. Use timing, trajectory and block stress checks. Report sparse support. This historical replay cannot by itself justify production.

## Results

When only the projected release changed, mean squared temperature error rose by 0.00571, 0.00469 and 0.00488°C². When only air changed, it fell by 0.03073°C², rose by 0.00571°C² and fell by 0.04740°C².

Slower vertical transfer raised daily lower Feather errors to 1.204, 0.968 and 1.147°C. The original pulse errors were 1.033, 0.791 and 0.945°C.

## Physics

Changing discharge can alter heat retention, but forecast errors in a controlled release can direct the correction the wrong way.

## Prediction

The weak-exchange model and release-only change are unsuitable. Keeping flow fixed merits a separate test as part of a directional treatment.

## Decision

Reject the fixed flow correction and isolate weather effects in the next research comparison.

## Limitations

Research-only extension from 39 spring and midsummer launches to the distinct August 1 through November 19 daily starts in 2023, 2024 and 2026. None of the earlier two-pool target dates overlap the new targets. Autumn water temperatures have been studied with other forecasters. Only the new branch measurements are fresh inputs. Use pre-existing weather and station archives, new bounded CDEC release data, no USGS or 2025 data. No forecast, public model or warning change.

These dates were studied on other thermal methods. Air forcing was issued historically. Exact availability at launch of all original field observations and subsequent revisions is unresolved. No operational or biological conclusion.

## Reproduction

Use python -B verify_final.py public and the exact archived inputs and data layout in reproduce.md for numerical reproduction.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-fall-source-20261229.json)
