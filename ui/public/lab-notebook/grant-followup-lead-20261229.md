# Can the same instruments give advance notice?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grant-followup-lead-20261229.html) · Grant Line Canal operations and flow direction · 2026-12-29 · completed

Short-lead flow magnitudes improved on five older periods. Timing remained unreliable.

## Question

How quickly does the near-intake advantage decay when every observation after the forecast cutoff is removed?

## Method

Use the same archive and monthly chronological split as the intake test. For a 15 or 60 minute lead, allow only reports timestamped at least 15 minutes before issue. Compare holding the last admissible Grant Line reading, a local linear autoregression on the last reading plus changes over 15, 60 minutes and three hours, adding the two nearby stations and Bacon Island, and the same extension with time-harmonic tides. Repeat without the 15-minute embargo and with an hour withheld. No recent target or adjacent sample after cutoff may enter the predictors.

## Measured

On each shared run require at least 80% training and verification coverage, lower root mean squared error than persistence and local autoregression, and no added false or missed turns at both leads in both 2026 months plus an earlier year. Score all supported calendar blocks. Use the earlier 90-minute matching rule and a stricter 15-minute check. These are historical short-lead estimates on potentially revised observations. They cannot establish an issued forecast or improve the full fortnight by themselves.

## Results

With 15 minutes allowed for delivery, average error at 15 minutes fell from 29.16 m³/s using the last admissible report to 18.76 with local history and 13.73 with the expanded network. At an hour these values were 63.97, 41.78 and 22.37 m³/s.

Adding fixed tidal periods gave 14.02 and 23.29 m³/s. The unaugmented expanded fit beat both baselines on error in five supported periods at each lead but passed the joint turn and error tests in only one period at each lead. Neither July nor November 2026 had enough paired records.

## Physics

A neighboring gauge can lead one component of the tide. The remaining local pulses can shift or reverse independently.

## Prediction

These short-lead reconstructions use only records before their issue cutoff but may include later agency corrections.

## Decision

Keep the candidate experimental and retain both turn tolerances.

## Limitations

The previous Grant Line Canal trial on channel 213 missed 210 of 515 observed reversals. Keep every original signed turn. No production changes, no 2025 or protected periods, no new gauge requests by this study. Use prior public agency documents and existing local archived discharge only. Public references are checked at study time for provenance. Historical dates of actual operations cannot drive a forecast unless the instruction was recorded before issue.

The source time may precede the original delivery time. Revisions and incomplete observations limit interpretation. Exact gate records were unavailable. These are archived diagnostics with no date-matched issued competitor.

## Reproduction

See reproduce.md and the source hashes. The numerical checks used preserved USGS responses. Run report.py on the saved tables for the monthly contrasts.

## Record history

- 2026-12-29 · Registered the question and criteria before inspecting the new results.
- 2026-12-29 · Recorded the historical evidence, comparisons and decision. No production setting changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grant-followup-lead-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grant-followup-lead-20261229.json)
