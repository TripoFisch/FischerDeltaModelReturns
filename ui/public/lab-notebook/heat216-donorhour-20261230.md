# Does native hourly temperature reporting permit a broader heat update?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-donorhour-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Hourly observations permit consistent updates at all launches. They move distant channel temperatures by too little to verify a scientific improvement.

## Question

Can an hourly donor screen give reliable downstream thermal gains while the earlier quarter-hour screen is largely unsupported?

## Method

The original donor design admitted no thermometer on the first six launches. Five mapped channels report hourly at issue and offer 24 to 25 distinct hourly observations over a tidal day. Applying a count intended for quarter-hour data excludes all of them. Screen observed hours rather than inventing values at missing quarters.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

Five mapped donor channels qualify on the first six starts and ten on 19 November. Each donor contributes measured temperature differences averaged over at least 20 occupied hours. The six verification channels are excluded from this direct update.

The channel result is 0.81534°C versus 0.81555°C before the update. Four stations and four launches improve. The western and inland gains are 0.00034 and 0.00016°C. The previous point error grows from 0.54180 to 0.54196°C and the 24-hour change criterion fails.

The full difference scored 0.81532°C in channels and nearby-cell initialization scored 0.81551°C. Neither gains at five launches nor improves both the point and event scores. All versions retain the second-week criterion.

## Physics

Using hours with observations recovers real measurements without creating samples by interpolation. Temperature corrections stay in their original water at initialization and then travel in the existing solver. Independent inventories close to tolerance.

## Prediction

The numerical change is tiny compared to uncertainty in instrument offset, channel representation and clock alignment.

## Decision

Retain the hourly support screen for diagnosis. Reject all three update rules for forecast use.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

These measurements were retrieved retrospectively. A release would need evidence of timely arrivals and independent seasonal performance.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_residence.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:45:33.276248+00:00.
- 2026-12-30 · Retain the hourly support screen for diagnosis. Reject all three update rules for forecast use. Recorded at 2026-12-30T16:55:50.323359+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-donorhour-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-donorhour-20261230.json)
