# Can the previous week restore the shape of a missing day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-restore-20261229.html) · Thermal sensor reporting gaps · 2026-12-29 · completed

Withholding the latest reading favoured using a recent daily pattern.

## Question

Will the median profile from recent complete days restore warm exposures without an added false alarm?

## Method

Apply the previous measured cycle unchanged when complete. Otherwise centre each of the six earlier complete days available in a seven-day history, take their hourly medians and centre again. Use the last complete day, retaining an incomplete day via interpolation, and a two-harmonic reconstruction as separate alternatives. Keep a flat forecast if no required history exists.

## Measured

The primary correction retains all complete days and, for incomplete supported days only, uses the median centred profile from the six preceding complete daily slots. Retain the earlier mean forecast, 18-hour input threshold and last reading within three hours. Require lower hourly and sixth-warmest-hour errors over all dates and day 14 under a final-hour embargo in both later years, no added misses or false alarms at six hours above 17.5°C, and no new damage above 0.05°C with natural or civil-clock gaps. At least ten naturally incomplete starts per year are required for a claim about field performance. Insufficient support retains this as a diagnostic.

## Results

For an unavailable last hour the 2024 hourly forecast error fell from 1.172 to 0.965°C and day-14 error from 1.084 to 0.897°C. In 2026 it fell from 1.514 to 1.413°C and from 1.711 to 1.664°C.

On the original 2026 reports, with just five incomplete launches, error rose from 1.454 to 1.470°C. Under the embargo the latest complete day gave 1.501°C and the two periodic waves gave 1.447°C.

## Physics

A stable daily cycle can inform the missing hours without claiming to know their values.

## Prediction

Natural support and false warnings remained inadequate.

## Decision

Retain for historical checking only.

## Limitations

Apply archived 2023, 2024 and 2026 weather and standard water data. Earlier studies reviewed these dates. Biological screens and observations stay at the original thermometer, no issued comparator, no 2025 or new requests, no forecast change. Known timing uncertainty makes the final reported hour an important operational issue. We never fill a verification value. Artificial gaps demonstrate sensitivity at known missing times and cannot establish how real missing data arise.

The last-hour test represents a delayed report. The remaining field cases are too few to establish performance when a sensor actually fails.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original records and missing-hour masks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-restore-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-gaps-restore-20261229.json)
