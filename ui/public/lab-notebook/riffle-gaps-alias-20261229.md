# How much depends on the assumed station clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-alias-20261229.html) · Thermal sensor reporting gaps · 2026-12-29 · completed

The delayed-report benefit remained under the alternative station clock.

## Question

Does repairing the last unreported hour still help on the alternative civil clock?

## Method

Compare the original civil-label stress and the separate one-hour embargo. Give each distinct date equal weight as well as reporting all paired opportunities. Keep complete unflagged target days and final-day results visible separately.

## Measured

The primary correction retains all complete days and, for incomplete supported days only, uses the median centred profile from the six preceding complete daily slots. Retain the earlier mean forecast, 18-hour input threshold and last reading within three hours. Require lower hourly and sixth-warmest-hour errors over all dates and day 14 under a final-hour embargo in both later years, no added misses or false alarms at six hours above 17.5°C, and no new damage above 0.05°C with natural or civil-clock gaps. At least ten naturally incomplete starts per year are required for a claim about field performance. Insufficient support retains this as a diagnostic.

## Results

The civil-clock hourly error fell from 1.170 to 0.965°C in 2024 and from 1.515 to 1.418°C in 2026. At day 14 the same comparison gave 1.083 versus 0.898°C and 1.720 versus 1.673°C.

When each measured date had equal weight, the separate embargo showed 1.152 versus 0.938°C in 2024 and 1.464 versus 1.356°C in 2026.

## Physics

The primary cause in this sensitivity is removing the final report and losing the older cycle.

## Prediction

Both clock interpretations also increased false calls.

## Decision

Preserve the separate timing checks.

## Limitations

Apply archived 2023, 2024 and 2026 weather and standard water data. Earlier studies reviewed these dates. Biological screens and observations stay at the original thermometer, no issued comparator, no 2025 or new requests, no forecast change. Known timing uncertainty makes the final reported hour an important operational issue. We never fill a verification value. Artificial gaps demonstrate sensitivity at known missing times and cannot establish how real missing data arise.

The last-hour test represents a delayed report. The remaining field cases are too few to establish performance when a sensor actually fails.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original records and missing-hour masks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-alias-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-gaps-alias-20261229.json)
