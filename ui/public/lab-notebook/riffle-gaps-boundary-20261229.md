# What happens when the latest hourly reading arrives late?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-boundary-20261229.html) · Thermal sensor reporting gaps · 2026-12-29 · completed

Withholding one hour removed the previous thermal pattern at every usable launch.

## Question

Does the earlier rule erase a full temperature cycle because one reading has not arrived?

## Method

Replay the previous launch, alternate civil and last-hour embargo controls for 96 starts per year. Reproduce their missed and false calls. Count supported incomplete launch days separately from complete dates under the raw archive. Identify all prior samples usable before each launch.

## Measured

Require prior counts and point errors to match. Keep all omitted records outside verification. No extrapolation beyond the last observed launch cutoff.

## Results

All earlier clock, exposure and hourly comparisons reproduced. The original calendar had 3, 2 and 5 incomplete but supported days across the 2023, 2024 and 2026 launch sets.

Removing the last hour made 94, 96 and 95 launches respectively depend on the flat estimate. The median of earlier complete days was available at all of them.

## Physics

The observed archive cannot show when an originally missing message would have arrived.

## Prediction

There were fewer than ten naturally incomplete starts in every year.

## Decision

Keep real and simulated reporting loss separate.

## Limitations

Apply archived 2023, 2024 and 2026 weather and standard water data. Earlier studies reviewed these dates. Biological screens and observations stay at the original thermometer, no issued comparator, no 2025 or new requests, no forecast change. Known timing uncertainty makes the final reported hour an important operational issue. We never fill a verification value. Artificial gaps demonstrate sensitivity at known missing times and cannot establish how real missing data arise.

The last-hour test represents a delayed report. The remaining field cases are too few to establish performance when a sensor actually fails.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original records and missing-hour masks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-boundary-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-gaps-boundary-20261229.json)
