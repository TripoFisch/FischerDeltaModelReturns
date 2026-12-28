# Can we still reproduce the thermometer tests after removing two unused imports?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-reproduction-20261227.html) · Forecast verification · 2026-12-27 · completed

All six Columbia and New York calculations reproduced the same results after two unused imports were removed.

## Question

Do the archived temperatures, forecast errors and habitat checks remain identical after fixing the two lint errors?

## Method

Freeze both reader sources and repeat the recorded calculations, tests and consistency checks without changing any data.

## Measured

Source hashes, forecast and habitat results through day 14, publication integrity and the Python checks.

## Results

All six Columbia and New York calculations reproduced the same results after two unused imports were removed.

Raw station extracts, 14-day forecast errors, paired agency comparisons and temperature ratings matched the archived evidence. The Python lint check passed.

## Physics

The calculations, calibration and input data are unchanged.

## Prediction

The check establishes reproduction only.

## Decision

Retain the two import corrections and the original source copies. No change to forecasting or habitat advice.

## Limitations

Later archive retrievals can differ. No new water or biological outcomes were measured.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Replay from the archived measurements and file receipts. Later retrievals can differ.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the corrected executable results.
- 2026-12-27 · Results checked on 27 December UTC. Retain the two import corrections and the original source copies. No change to forecasting or habitat advice.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-reproduction-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-reproduction-20261227.json)
